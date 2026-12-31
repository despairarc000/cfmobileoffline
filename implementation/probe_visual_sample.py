#!/usr/bin/env python3
"""Read the archived 26751 sample's direct visual binding, never write game data."""
import argparse
import bisect
import hashlib
import json
import os
import struct
import sys
import zipfile

import collect_map_metadata as bundle
from collect_map_object_metadata import Cursor, MetadataError, type_record

ROOT_FILE = "sharedassets3.assets"
ROOT_PATH = 26751
ROOT_BYTES = 171716668
ROOT_SHA = "7cebb06bec5f8d34c2eae4912cd3c578749a4901a452b28c8180c9265c08f4bc"
ROOT_NAME = "ak12 (1)"
MAX_COMPONENTS = 96
MAX_META = 16 << 20
MAX_DECODE = 320 << 20
MAX_EXTERNAL = 64 << 20
MAX_BODY = 64 << 10
MAX_FILES = 4
MAX_RECORDS = 96
RENDER = {23:"MeshRenderer",96:"TrailRenderer",120:"LineRenderer",137:"SkinnedMeshRenderer",
          198:"ParticleSystem",199:"ParticleSystemRenderer"}

class Refused(Exception):
    pass

def must(ok, code):
    if not ok:
        raise Refused(code)

class Node:
    """Verified node within the known bundle; ranges charged by decompressed block."""
    def __init__(self, src, name):
        self.src = src
        self.name, self.start, self.size = src.entries[name]
        self.digest = None

    def chunks(self, pos, n):
        must(0 <= pos <= self.size and 0 <= n <= self.size-pos, "node_range")
        a = self.start + pos
        stop = a+n
        i = bisect.bisect_right(self.src.ends, a)
        while a < stop:
            must(i < len(self.src.blocks), "missing_block")
            lo, hi, p, plen, codec = self.src.blocks[i]
            must(lo <= a < hi, "block_extent")
            self.src.budget -= hi-lo
            must(self.src.budget >= 0, "decode_budget")
            data = bundle.decompress(bundle.read_at(self.src.stream,p,plen,p+plen),
                                     hi-lo, codec, self.src.decode)
            end = min(hi, stop)
            yield data[a-lo:end-lo]
            a, i = end, i+1

    def read(self, pos, n):
        return b"".join(self.chunks(pos,n))

    def hash(self):
        h = hashlib.sha256()
        for chunk in self.chunks(0,self.size):
            h.update(chunk)
        self.digest = h.hexdigest()
        return self.digest

class Source:
    def __init__(self, stream, blocks, entries, decode):
        self.stream, self.blocks, self.decode = stream, blocks, decode
        self.entries = {x[0]:x for x in entries}
        self.ends = [x[1] for x in blocks]
        self.budget, self.tables, self.visited = MAX_DECODE, {}, set()

    def table(self, name):
        if name not in self.tables:
            must(len(self.tables) < MAX_FILES, "file_budget")
            must(name in self.entries, "unresolved_external")
            node = Node(self,name)
            if name == ROOT_FILE:
                must(node.size == ROOT_BYTES and node.hash()==ROOT_SHA,"root_node_identity")
            else:
                must(0 < node.size <= MAX_EXTERNAL,"external_budget")
                node.hash()
            self.tables[name] = Table(node)
        return self.tables[name]

    def object(self, key, required=None):
        name,pid = key
        must(key in self.visited or len(self.visited) < MAX_RECORDS,"object_budget")
        self.visited.add(key)
        t = self.table(name)
        must(pid in t.objects, "missing_referenced_object")
        cid,off,n = t.objects[pid]
        must(required is None or cid==required, "wrong_native_class")
        return t,cid,off,n

    def payload(self,key,required=None,prefix=None):
        t,cid,off,n = self.object(key,required)
        if prefix is None:
            must(n <= MAX_BODY,"object_body_budget")
        else:
            must(n>=prefix,"short_prefix")
            n=prefix
        return t.node.read(off,n)

class Table:
    def __init__(self,node):
        self.node=node
        h=node.read(0,48)
        must(struct.unpack_from(">I",h,8)[0]==22, "unsupported_version")
        # Common supported layout of the detector and UnityPy: zero order/reserved
        # bytes at 16..19 AND zero trailer at 40..47. Do not guess variants.
        must(h[16:20] == bytes(4) and h[40:48] == bytes(8), "unsupported_header_flags")
        meta,total,base = struct.unpack_from(">IQQ",h,20)
        must(total==node.size and 0<meta<=MAX_META and 48+meta<=base<=total,"metadata_extent")
        raw=node.read(48,meta)
        c=Cursor(raw,0,len(raw))
        ver=c.text(64)
        must(ver in ("2020.3.12f1","2020.3.12f1c1","0.0.0"),"unsupported_unity")
        self.platform=c.get("i")
        must(self.platform==13,"not_android_asset")
        trees=c.flag()
        types=[type_record(c,trees) for _ in range(c.count(4096,"type_count"))]
        self.objects={}
        spans=[]
        for _ in range(c.count(150000,"object_count")):
            c.align()
            pid,rel,n,ti=c.get("qqIi")
            must(pid!=0 and pid not in self.objects and 0<=ti<len(types),"object_identity")
            must(0<=rel<=total-base and n<=total-base-rel,"object_extent")
            self.objects[pid]=(types[ti][0],base+rel,n)
            if n: spans.append((rel,rel+n))
        spans.sort()
        must(all(x[1]<=y[0] for x,y in zip(spans,spans[1:])),"overlapping_objects")
        for _ in range(c.count(4096,"script_count")):
            c.get("i"); c.align(); c.get("q")
        self.externals=[]
        for _ in range(c.count(1024,"external_count")):
            c.text(); c.take(16); c.get("i"); self.externals.append(c.text())
        for _ in range(c.count(4096,"reference_type_count")):
            type_record(c,trees,True)
        c.text(4096)
        rest=c.take(c.end-c.pos)
        must(len(rest)<=15 and not any(rest),"metadata_tail")
        self.version=ver

    def resolve(self,ptr):
        fid,pid=ptr
        if ptr==(0,0): return None
        must(pid!=0 and 0<=fid<=len(self.externals),"invalid_pptr")
        # Full exact path, never compare basenames or fall back to another file.
        name=self.node.name if fid==0 else self.externals[fid-1]
        if fid:
            must(name and not name.startswith("/") and "\\" not in name and
                 all(x not in ("",".","..") for x in name.split("/")),"unresolved_external")
        return name,pid

class Fields(Cursor):
    def string(self):
        n=self.count(2048,"string_bound")
        b=self.take(n); self.align()
        try: return b.decode("utf-8","strict")
        except UnicodeError as e: raise Refused("field_encoding") from e

    def done(self):
        must(self.pos==self.end,"unexpected_object_layout")

    def pointer(self):
        return self.get("iq")

def fields(data):
    return Fields(data,0,len(data))

def object_fields(src,key):
    t=src.table(key[0])
    c=fields(src.payload(key,1))
    comp=[t.resolve(c.pointer()) for _ in range(c.count(MAX_COMPONENTS,"component_budget"))]
    must(None not in comp and len(set(comp))==len(comp),"invalid_component_list")
    layer=c.get("I"); name=c.string(); c.get("H"); active=c.flag(); c.done()
    must(layer<32,"invalid_layer")
    return name,comp,layer,active

def script_identity(src,key):
    c=fields(src.payload(key,115))
    c.string(); c.take(20)
    cls,ns,assembly=c.string(),c.string(),c.string()
    c.done()
    return cls,ns,assembly

def label(src,key):
    return {"node":key[0],"node_sha256":src.table(key[0]).node.digest,"path_id":str(key[1])}

def problem(e):
    return str(e) if isinstance(e,(Refused,MetadataError,bundle.BadSource)) else type(e).__name__

def transform_fields(src,key):
    t=src.table(key[0])
    c=fields(src.payload(key,4))
    owner=t.resolve(c.pointer())
    c.take(40)  # Skip rotation/position/scale; never report them.
    children=[t.resolve(c.pointer()) for _ in range(c.count(MAX_COMPONENTS,"child_budget"))]
    must(None not in children and len(set(children))==len(children),"invalid_child_list")
    parent=t.resolve(c.pointer());c.done()
    return owner,children,parent

def renderer_walk(src,effect,first):
    """Follow only reciprocal Transform relations, at most 12 levels."""
    out=[]; misses=[]; pending=[(effect,first,None,0)]; seen=set(); deepest=0
    while pending:
        owner,comps,known_transform,depth=pending.pop()
        if owner in seen: misses.append("repeated_or_cyclic_owner"); continue
        seen.add(owner);deepest=max(deepest,depth)
        transform=[]
        for obj in comps:
            try:
                t,kind,_,_=src.object(obj)
                if kind in (4,224):
                    transform.append((kind,obj))
                if kind not in RENDER: continue
                ref=t.resolve(fields(src.payload(obj,kind,12)).pointer())
                must(ref==owner,"renderer_owner_mismatch")
                out.append({"class":RENDER[kind],"id":label(src,obj),"owner":label(src,owner),"depth":depth})
            except (Refused,MetadataError,bundle.BadSource) as e:
                misses.append(problem(e))
                if problem(e) in ("object_budget","file_budget","decode_budget"):
                    return out,misses,deepest
        if len(transform)!=1 or transform[0][0]!=4:
            misses.append("no_single_supported_transform"); continue
        tr=transform[0][1]
        try:
            must(known_transform is None or tr==known_transform,"child_transform_rebind")
            tr_owner,kids,_=transform_fields(src,tr)
            must(tr_owner==owner,"transform_owner_mismatch")
            if kids: must(depth<12,"depth_budget")
            for child in kids:
                child_go,_,parent=transform_fields(src,child)
                must(parent==tr and child_go is not None,"child_backlink_mismatch")
                _,child_comps,_,_=object_fields(src,child_go)
                must(child in child_comps,"child_component_backlink")
                pending.append((child_go,child_comps,child,depth+1))
        except (Refused,MetadataError,bundle.BadSource) as e:
            misses.append(problem(e))
            if problem(e) in ("object_budget","file_budget","decode_budget"): break
    return out,misses,deepest

def diagnose(src,root_path=None,root_name=None):
    root=(ROOT_FILE,ROOT_PATH if root_path is None else root_path)
    root_name=ROOT_NAME if root_name is None else root_name
    name,comp,layer,active=object_fields(src,root)
    must(name==root_name,"root_name_does_not_match_registry")
    result={"sample":label(src,root),"sample_class":"GameObject",
            "root_active_self":active,"root_layer":layer,"root_components_listed":len(comp),
            "subjects":[],"incomplete":[],"binding_status":"inconclusive",
            "renderer_scope":"verified effect Transform subtree only; excludes separate producers and runtime effects",
            "actual_selected_model":None,"runtime_activation":None,"visible_streak":None}
    owners=[]
    for k in comp:
        try:
            t,cid,off,n=src.object(k)
            if cid!=114: continue
            c=fields(src.payload(k,114))
            must(t.resolve(c.pointer())==root,"owner_backlink_mismatch")
            enabled=c.flag();c.align()
            script=t.resolve(c.pointer());c.string()
            must(script is not None,"missing_script")
            cls,ns,assembly=script_identity(src,script)
            if (cls,ns,assembly) not in (("iteme","","Assembly-CSharp"),("iteme","","Assembly-CSharp.dll")):
                continue
            # Exact candidate class field sequence, NOT managed memory offsets.
            c.get("f")
            effect=t.resolve(c.pointer())
            t.resolve(c.pointer());t.resolve(c.pointer());c.get("if");c.done()
            row={"component":label(src,k),"owner":label(src,root),"script":label(src,script),
                 "class":"iteme","enabled_serialized":enabled,"direct_effect":None,
                 "declared_reference":"iteme.火花","binding":"inconclusive","renderer_components":[]}
            result["subjects"].append(row)
            if effect is None:
                row["binding"]="explicit_null"
                owners.append("explicit_null")
                continue
            _,children,flayer,factive=object_fields(src,effect)
            row.update(binding="resolved_static",direct_effect=label(src,effect),
                       effect_layer=flayer,effect_active_self=factive,
                       direct_component_slots=len(children))
            owners.append("resolved_static")
            rr,unknown,depth=renderer_walk(src,effect,children)
            row.update(renderer_components=rr,deepest_verified_depth=depth,
                       hierarchy_coverage="incomplete" if unknown else "listed_effect_subtree")
            if unknown: row["renderer_unknown"]=sorted(set(unknown))

        except (Refused,MetadataError,bundle.BadSource) as e:
            result["incomplete"].append(problem(e))
    # Do not infer unique iteme when an unidentified candidate remains.
    if len(owners)==1 and not result["incomplete"]:
        result["binding_status"]=owners[0]
    elif len(owners)>1:
        result["binding_status"]="ambiguous_multiple_items"
    return result

def inspect(stream,identity,decode):
    must(stream.seek(0,os.SEEK_END)==identity.apk_size,"apk_size")
    must(bundle.fingerprint(stream)==identity.apk_sha,"apk_hash")
    origin=bundle.bundle_origin(stream,identity)
    blocks,entries,layout=bundle.directory(stream,origin,identity,decode)
    must(layout["revision"] in ("2020.3.12f1","2020.3.12f1c1"),"bundle_revision")
    src=Source(stream,blocks,entries,decode)
    result=diagnose(src)
    must(bundle.fingerprint(stream)==identity.apk_sha,"source_changed")
    result.update(schema="cf-one-visual-sample-static-v1",apk_sha256=identity.apk_sha,
                  bundle_sha256=identity.bundle_sha,source_sha_rechecked=True,
                  charged_decoded_bytes=MAX_DECODE-src.budget,objects_visited=len(src.visited),
                  serialized_files=len(src.tables),raw_content_exported=False)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original_apk")
    args=p.parse_args()
    try:
        # Reject cheap mismatches before requesting a decoder or reading large input.
        with open(args.original_apk,"rb") as f:
            stat=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
            before=stat(os.fstat(f.fileno()))
            must(before[2]==bundle.ORIGINAL.apk_size,"apk_size")
            backend,decoder=bundle.get_decoder()
            result=inspect(f,bundle.ORIGINAL,decoder)
            must(stat(os.fstat(f.fileno()))==before==stat(os.stat(args.original_apk)),"source_replaced")
            result["decoder"]=backend
        print(json.dumps(result,separators=(",",":"),ensure_ascii=True,allow_nan=False))
        return 0
    except (Refused,MetadataError,bundle.BadSource,OSError,struct.error,zipfile.BadZipFile) as e:
        print(json.dumps({"status":"no_verified_receipt","reason":problem(e)}),file=sys.stderr)
        return 2

if __name__=="__main__":
    sys.exit(main())
