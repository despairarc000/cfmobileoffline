#!/usr/bin/env python3
"""Owner-local, read-only HUD candidate inventory. No runtime claim or game output."""
import argparse
import bisect
from collections import Counter
import hashlib
import json
import os
import struct
import sys
import zipfile

import collect_map_metadata as bundle
from collect_map_object_metadata import MetadataError
from probe_visual_sample import Node, Table, fields, script_identity, object_fields, Refused, must, problem

SCENES = {
    "level0": (782304,"59e47ed58186404030408b73cc3212e09b78acdc156afd3180c84289198e7845"),
    "level9": (19824912,"790d0e029d4376669b7c61ea79982511c50d373669b88e81757ad0f8f7006c1b"),
    "level28": (19615120,"3039c8d6a2ff4ed5db0fdb1ee176d54046235706cb52b857d82fffd79c2b762c"),
    "level30": (22424536,"9613fdc95f070f6a829b21df64c664c162129a6871423f937d1f78291e29e8f9"),
    "level23": (27987584,"04b45fa0e7e7fd9ae041f39b41eea2dbbf5012544beba19098f5628fedd9bc1c"),
}
MAX_FILES = 4
MAX_FILE = 32 << 20
MAX_RESIDENT = 64 << 20
MAX_DECODE = 96 << 20
MAX_BEHAVIOURS = 12000
MAX_ROWS = 80
MAX_REPORT = 65536
MAX_BODY = 64 << 10
UI = {"TouchInputModule", "StandaloneInputModule", "EventSystem", "EventTrigger"}
GAME = {"FP_Input", "FP_Joystick", "FP_Lookpad", "FP_Button"}
CATCH = (Refused, MetadataError, bundle.BadSource)

class MemoryNode:
    """One bounded node already verified against the pinned archive identity."""
    def __init__(self,name,raw):
        self.name,self.raw,self.size=name,raw,len(raw)
        self.digest=hashlib.sha256(raw).hexdigest()
    def read(self,pos,n):
        must(0<=pos<=self.size and 0<=n<=self.size-pos,"node_range")
        return self.raw[pos:pos+n]

class HudSource:
    # Reuse the tested Node (block-range, decode budget) and Table (v22 extent,
    # nonoverlap, exact external path) logic. Retain up to 64 MiB of node data
    # to avoid per-MonoBehaviour re-decompression and keep phone cost bounded.
    def __init__(self,stream,blocks,entries,decode,scene):
        self.stream,self.blocks,self.decode=stream,blocks,decode
        self.entries={r[0]:r for r in entries}
        must(len(self.entries)==len(entries),"duplicate_node")
        self.ends=[r[1] for r in blocks]
        self.scene,self.budget,self.tables,self.failed=scene,MAX_DECODE,{},{}
        self.resident=0
    def table(self,name):
        if name in self.failed:
            raise Refused(self.failed[name])
        if name not in self.tables:
            try:
                must(name in self.entries,"external_not_exact")
                must(len(self.tables)+len(self.failed)<MAX_FILES,"file_budget")
                node=Node(self,name)
                must(0<node.size<=MAX_FILE,"node_size_bound")
                must(self.resident+node.size<=MAX_RESIDENT,"resident_node_bound")
                mem=MemoryNode(name,node.read(0,node.size))
                if name==self.scene:
                    must((mem.size,mem.digest)==SCENES[name],"scene_node_identity")
                self.tables[name]=Table(mem)
                self.resident+=mem.size
            except CATCH as e:
                # bound failed-name cache and never retry a known failed expensive decode
                if len(self.failed)<MAX_FILES:self.failed[name]=problem(e)
                raise
        return self.tables[name]
    def object(self,key,required=None):
        t=self.table(key[0])
        must(key[1] in t.objects,"missing_path_id")
        cid,off,n=t.objects[key[1]]
        must(required is None or cid==required,"wrong_native_class")
        return t,cid,off,n
    def payload(self,key,required=None,prefix=None):
        t,cid,off,n=self.object(key,required)
        if prefix is not None:must(0<=prefix<=n,"short_prefix");n=prefix
        must(n<=MAX_BODY,"body_budget")
        return t.node.read(off,n)

def selected_kind(identity):
    cls,ns,assembly=identity
    if assembly.endswith(".dll"):assembly=assembly[:-4]
    if ns=="UnityEngine.EventSystems" and assembly=="UnityEngine.UI" and cls in UI:
        return cls
    if ns=="UnityEngine.UI" and assembly=="UnityEngine.UI" and cls=="GraphicRaycaster":
        return cls
    if ns=="" and assembly=="Assembly-CSharp" and cls in GAME:
        return cls
    return None

def locator(src,key):
    return {"node":key[0],"path_id":str(key[1]),"node_sha256":src.table(key[0]).node.digest}

def mono_prefix(src,key):
    t=src.table(key[0])
    c=fields(src.payload(key,114,28))
    owner_ptr=c.pointer();enabled=c.flag();c.align()
    script_ptr=c.pointer();c.done()
    script=t.resolve(script_ptr)
    must(script is not None,"null_script")
    return owner_ptr,enabled,script

def classify(rows,complete):
    # Compare the *file-qualified* owner identities. Local ID alone is not
    # an identity; static active-self and enabled fields do not establish active hierarchy.
    def owner(r):return (r["owner"]["node"],r["owner"]["path_id"])
    def enabled(r):return r["enabled_serialized"] and r["owner_active_self"]
    systems={owner(r) for r in rows if r["kind"]=="EventSystem" and enabled(r)}
    paths=Counter(r["kind"] for r in rows
                  if r["kind"] in ("TouchInputModule","StandaloneInputModule")
                  and enabled(r) and owner(r) in systems)
    found=list(sorted(paths))
    if len(found)==2 or sum(paths.values())>1:category="multiple_enabled_serialized_candidates"
    elif found:category=("legacy_candidate" if found[0]=="TouchInputModule" else "standalone_candidate")
    else:category="none_confirmed_in_scanned_scene"
    return {"classification":category,"scan_coverage":"scene_MonoBehaviour_records_examined" if complete else "partial",
            "enabled_candidate_counts":dict(paths),"runtime_route":"unknown"}
def census(src,scene):
    t=src.table(scene)
    candidates=[pid for pid,(cid,_,_) in t.objects.items() if cid==114]
    must(len(candidates)<=MAX_BEHAVIOURS,"scene_behaviour_budget")
    rows=[];missing=Counter();scripts={};seen_selected=Counter();resolved=0;truncated=0
    for pid in sorted(candidates):
        key=(scene,pid)
        try:
            owner_ptr,enabled,script=mono_prefix(src,key)
            result=scripts.get(script)
            if result is None:
                try:result=("ok",selected_kind(script_identity(src,script)))
                except CATCH as e:result=("unknown",problem(e))
                scripts[script]=result
            if result[0]!="ok":
                missing[result[1]]+=1;continue
            resolved+=1
            kind=result[1]
            if kind is None:continue
            seen_selected[kind]+=1
            owner=t.resolve(owner_ptr)
            must(owner is not None,"null_owner")
            _name,components,_layer,active=object_fields(src,owner)
            must(key in components,"owner_backlink_missing")
            if len(rows)>=MAX_ROWS:
                truncated+=1;continue
            rows.append({"kind":kind,"component":locator(src,key),"owner":locator(src,owner),
                         "script":locator(src,script),"enabled_serialized":enabled,"owner_active_self":active})
        except CATCH as e:missing[problem(e)]+=1
    complete=not missing and not truncated
    model=classify(rows,complete)
    return {"scene_node":scene,"scene_sha256":t.node.digest,"scene_behaviours":len(candidates),
            "script_identities_resolved":resolved,"selected_count_before_owner_check":dict(seen_selected),
            "owner_backlinks_verified_rows":rows,"unresolved_record_reasons":dict(missing),
            "truncated_rows":truncated,"input_module_summary":model,
            "read_limitations":["selected scene only, not referenced prefab instances or runtime-created objects",
                                "exact external paths only; unresolved script or component remains unknown",
                                "serialized enabled and active-self are not current hierarchy state",
                                "no EventTrigger listener entry decoding or current input provider/touchSupported",
                                "no physical contact, camera movement, or runtime dispatch tested"]}
def inspect(stream,identity,decode,scene):
    must(scene in SCENES,"scene_not_allowlisted")
    must(stream.seek(0,os.SEEK_END)==identity.apk_size,"apk_size")
    must(bundle.fingerprint(stream)==identity.apk_sha,"apk_hash")
    origin=bundle.bundle_origin(stream,identity)
    blocks,entries,layout=bundle.directory(stream,origin,identity,decode)
    must(layout["revision"] in ("2020.3.12f1","2020.3.12f1c1"),"bundle_revision")
    src=HudSource(stream,blocks,entries,decode,scene)
    result=census(src,scene)
    must(bundle.fingerprint(stream)==identity.apk_sha,"source_changed")
    result.update(schema="cf-owner-hud-static-v1",apk_sha256=identity.apk_sha,
                  bundle_sha256=identity.bundle_sha,source_sha_rechecked=True,
                  raw_content_exported=False,actual_android_tested=False,
                  charged_decoded_bytes=MAX_DECODE-src.budget,
                  resident_node_bytes=src.resident,validated_nodes=len(src.tables))
    must(len(json.dumps(result,ensure_ascii=True))<=MAX_REPORT,"receipt_size_bound")
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original_apk")
    p.add_argument("--scene",required=True,choices=tuple(SCENES))
    a=p.parse_args()
    try:
        stat=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        with open(a.original_apk,"rb") as f:
            before=stat(os.fstat(f.fileno()))
            must(before[2]==bundle.ORIGINAL.apk_size,"apk_size")
            backend,decoder=bundle.get_decoder()
            result=inspect(f,bundle.ORIGINAL,decoder,a.scene)
            must(stat(os.fstat(f.fileno()))==before==stat(os.stat(a.original_apk)),"source_replaced")
            result["decoder"]=backend
        print(json.dumps(result,separators=(",",":"),ensure_ascii=True,allow_nan=False))
        return 0
    except (CATCH + (OSError,ImportError,struct.error,zipfile.BadZipFile)) as e:
        print(json.dumps({"status":"no_verified_receipt","reason":problem(e)}),file=sys.stderr)
        return 2
if __name__=="__main__":
    sys.exit(main())
