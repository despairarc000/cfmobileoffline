#!/usr/bin/env python3
"""Authenticate one archived scene registry, enumerate its model slots, trace one visual sample.

Reads only the owner's existing APK. No asset bodies, rendering, builds, writes or network.
"""
import argparse
import json
import os
import struct
import sys
import zipfile
import probe_visual_sample as v
import collect_map_metadata as bundle
from collect_map_object_metadata import MetadataError

# Pinned archive mapping, not a live selection or list of every possible model.
SCENES = {
  "level9": [
    132494,
    19824912,
    "790d0e029d4376669b7c61ea79982511c50d373669b88e81757ad0f8f7006c1b"
  ],
  "level28": [
    132512,
    19615120,
    "3039c8d6a2ff4ed5db0fdb1ee176d54046235706cb52b857d82fffd79c2b762c"
  ],
  "level30": [
    132674,
    22424536,
    "9613fdc95f070f6a829b21df64c664c162129a6871423f937d1f78291e29e8f9"
  ],
  "level23": [
    133307,
    27987584,
    "04b45fa0e7e7fd9ae041f39b41eea2dbbf5012544beba19098f5628fedd9bc1c"
  ]
}
BANKS = {
  "nanwen1": [
    [
      2,
      26751,
      "ak12 (1)"
    ],
    [
      2,
      26403,
      "ak12 (2)"
    ],
    [
      2,
      11366,
      "ak12"
    ],
    [
      2,
      25880,
      "aks (1)"
    ],
    [
      2,
      25161,
      "aks (2)"
    ],
    [
      2,
      26439,
      "aks (3)"
    ],
    [
      2,
      9861,
      "aks (4)"
    ],
    [
      2,
      10516,
      "aks"
    ],
    [
      2,
      20485,
      "火麒麟"
    ],
    [
      2,
      22776,
      "火麒麟2 (1)"
    ],
    [
      2,
      21146,
      "火麒麟2 1"
    ],
    [
      2,
      19457,
      "火麒麟2"
    ],
    [
      2,
      23981,
      "3P_QBZ03_HeiQiShi-2.dec-12185893970201396245"
    ],
    [
      2,
      18037,
      "AK47-埃及神"
    ],
    [
      2,
      23966,
      "AK47-樱"
    ],
    [
      2,
      10754,
      "AK47-苍龙"
    ],
    [
      2,
      11199,
      "AK47-蓝龙"
    ],
    [
      2,
      10048,
      "AK47-黄金"
    ],
    [
      2,
      24282,
      "AN94-剑齿虎"
    ],
    [
      2,
      22886,
      "死神"
    ]
  ],
  "nanwen2": [
    [
      2,
      27688,
      "加特林炼狱"
    ],
    [
      2,
      11214,
      "加特林熔岩"
    ],
    [
      2,
      27439,
      "王者加特林炼狱"
    ],
    [
      2,
      22686,
      "秘银加特林"
    ]
  ],
  "nanwen3": [
    [
      2,
      23813,
      "m82j (1)"
    ],
    [
      2,
      25467,
      "m82j (2)"
    ],
    [
      2,
      21271,
      "m82j"
    ],
    [
      2,
      19663,
      "毁灭秘银 1 (1)"
    ],
    [
      2,
      11133,
      "毁灭秘银 1 (2)"
    ],
    [
      2,
      25006,
      "毁灭秘银 1 1"
    ],
    [
      2,
      18537,
      "毁灭秘银 1"
    ],
    [
      2,
      9633,
      "毁灭秘银"
    ]
  ]
}

FIELDS = ("audios","nananim","nvanim","nanwen1","nanwen2","nanwen3",
          "tdanm","tdavm","fx","audio","qzyxwe","wav")

class RegistrySource(v.Source):
    def table(self,name):
        t=super().table(name)
        if name in SCENES:
            _,size,digest=SCENES[name]
            v.must(t.node.size==size and t.node.digest==digest,"scene_node_identity")
        return t

def archived_rows():
    return {bank:[{"slot":i,"source_file_id":f,"model_path_id":str(p),"archived_label":n}
                  for i,(f,p,n) in enumerate(rows)] for bank,rows in BANKS.items()}

def summarize_ptr(src,t,ptr):
    row={"source_file_id":ptr[0],"source_path_id":str(ptr[1]),"resolution":"unknown"}
    if ptr==(0,0):
        row["resolution"]="explicit_null";return row
    if ptr[1]==0 or not 0<=ptr[0]<=len(t.externals):
        row["resolution"]="invalid";return row
    if ptr[0]==0:
        row["resolution"]="local_reference";return row
    name=t.externals[ptr[0]-1]
    row["archive_style"]=name.startswith("archive:/")
    if name in src.entries:
        row["resolution"]="exact_directory_entry"
        row["directory_entry"]=name
    else:
        basename=name.rsplit("/",1)[-1]
        choices=[x for x in src.entries if x.rsplit("/",1)[-1]==basename]
        row["resolution"]="unresolved_external"
        # Only existing bundle directory candidates, not a guessed path or mapping.
        row["basename_candidates_only"]=choices[:4]
        row["basename_candidate_count"]=len(choices)
    return row

def decode_registry(src,scene,progress=None):
    component=(scene,SCENES[scene][0])
    t=src.table(scene)
    c=v.fields(src.payload(component,114))
    if progress is None: progress={}
    progress["component"]=v.label(src,component)
    progress["native_class"]="MonoBehaviour"
    owner_ptr=c.pointer()
    progress["owner_reference"]=summarize_ptr(src,t,owner_ptr)
    owner=t.resolve(owner_ptr)
    v.must(owner is not None,"registry_owner_null")
    _,comp,_,_=v.object_fields(src,owner)
    v.must(component in comp,"registry_owner_backlink")
    progress["reciprocal_owner"]=v.label(src,owner)
    enabled=c.flag(); c.align()
    script_ptr=c.pointer();c.string()
    progress["script_reference"]=summarize_ptr(src,t,script_ptr)
    script=t.resolve(script_ptr)
    v.must(script is not None,"missing_registry_script")
    cls,namespace,assembly=v.script_identity(src,script)
    v.must(cls=="gose" and not namespace and assembly in ("Assembly-CSharp","Assembly-CSharp.dll"),
           "registry_script_identity")
    progress["script_class_verified"]="gose"
    banks={}
    for field in FIELDS:
        n=c.count(2048,"registry_array_bound")
        refs=[c.pointer() for _ in range(n)]
        if field in BANKS: banks[field]=refs
        # Not needed here: other field references are not interpreted/exported.
    c.done()
    result={"registry":v.label(src,component),"registry_owner":v.label(src,owner),
            "registry_script":v.label(src,script),"enabled_serialized":enabled,"banks":{}}
    for bank,refs in banks.items():
        arch=BANKS[bank]
        rows=[]
        for slot,ptr in enumerate(refs):
            if slot>=len(arch):
                rows.append({"slot":slot,"status":"unexpected_slot"});continue
            f,p,name=arch[slot]
            row={"slot":slot,"archive_label":name,"expected_path_id":str(p),
                 "source_file_id":ptr[0],"source_path_id":str(ptr[1]),
                 "archive_tuple_matches":tuple(ptr)==(f,p),"target_status":"unresolved"}
            row["reference_diagnostic"]=summarize_ptr(src,t,ptr)
            if ptr==(0,0):
                row["target_status"]="explicit_null"
            else:
                try:
                    resolved=t.resolve(ptr)
                    if resolved is None: row["target_status"]="explicit_null"
                    elif resolved==(v.ROOT_FILE,p) and tuple(ptr)==(f,p):
                        row["target_status"]="direct_qualified_ref"
                    else:
                        row["target_status"]="different_or_unresolved_ref"
                except v.Refused:
                    row["target_status"]="unresolved"
            rows.append(row)
        result["banks"][bank]={"archived_length":len(arch),"serialized_length":len(refs),
                               "matches_archived_tuples":len(arch)==len(refs) and
                                  all(r.get("archive_tuple_matches",False) for r in rows),
                               "slots":rows}
    return result

def check_scene(src,scene,bank,slot):
    v.must(scene in SCENES and bank in BANKS and 0<=slot<len(BANKS[bank]),"selection_bound")
    result={"scene":scene,"selected_bank":bank,"selected_slot":slot,
            "selection_scope":"archived serialized model slot, never actual runtime choice",
            "selection_status":"unresolved","registry_status":"unresolved","registry":None,
            "registry_identity_progress":{},"visual":None,"actual_live_model":None,"actual_visible_effect":None}
    # First authenticate scene; if it is wrong never issue a partial receipt.
    src.table(scene)
    try:
        reg=decode_registry(src,scene,result["registry_identity_progress"])
        result.update(registry_status="decoded_static",registry=reg)
        bankinfo=reg["banks"][bank]
        v.must(slot<len(bankinfo["slots"]),"missing_selected_slot")
        chosen=bankinfo["slots"][slot]
        v.must(chosen["target_status"]=="direct_qualified_ref","selected_registry_reference_unresolved_or_mismatch")
        f,p,name=BANKS[bank][slot]
        # This checks the authenticated node, exact path, class, complete root body and second name.
        result["visual"]=v.diagnose(src,p,name)
        result["selection_status"]="verified_static_registry_to_model"
    except (v.Refused,MetadataError,bundle.BadSource) as e:
        result["reason"]=v.problem(e)
    return result

def inspect(stream,identity,decode,scene,bank,slot):
    v.must(stream.seek(0,os.SEEK_END)==identity.apk_size,"apk_size")
    v.must(bundle.fingerprint(stream)==identity.apk_sha,"apk_hash")
    origin=bundle.bundle_origin(stream,identity)
    blocks,entries,layout=bundle.directory(stream,origin,identity,decode)
    v.must(layout["revision"] in ("2020.3.12f1","2020.3.12f1c1"),"bundle_revision")
    src=RegistrySource(stream,blocks,entries,decode)
    result=check_scene(src,scene,bank,slot)
    v.must(bundle.fingerprint(stream)==identity.apk_sha,"source_changed")
    result.update(schema="cf-visual-registry-join-v1",apk_sha256=identity.apk_sha,
                  bundle_sha256=identity.bundle_sha,source_sha_rechecked=True,
                  charged_decoded_bytes=v.MAX_DECODE-src.budget,objects_visited=len(src.visited),
                  serialized_files=len(src.tables),raw_content_exported=False)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_apk",nargs="?")
    parser.add_argument("--scene",choices=SCENES,default="level9")
    parser.add_argument("--bank",choices=BANKS,default="nanwen1")
    parser.add_argument("--slot",type=int,default=0,help="archived zero-based model slot")
    parser.add_argument("--list",action="store_true",help="list only archived sample labels and scene IDs, no APK read")
    args=parser.parse_args()
    if args.list:
        print(json.dumps({"evidence":"archived_index_not_new_collection","scenes":list(SCENES),
                          "slots":archived_rows(),"actual_live_selection":None},ensure_ascii=True))
        return 0
    if not args.original_apk:
        parser.error("original APK argument required without --list")
    if not 0<=args.slot<len(BANKS[args.bank]):
        parser.error("slot outside archived bank")
    try:
        with open(args.original_apk,"rb") as f:
            stat=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
            before=stat(os.fstat(f.fileno()))
            v.must(before[2]==bundle.ORIGINAL.apk_size,"apk_size")
            backend,decoder=bundle.get_decoder()
            result=inspect(f,bundle.ORIGINAL,decoder,args.scene,args.bank,args.slot)
            v.must(stat(os.fstat(f.fileno()))==before==stat(os.stat(args.original_apk)),"source_replaced")
            result["decoder"]=backend
        print(json.dumps(result,separators=(",",":"),ensure_ascii=True,allow_nan=False))
        return 0
    except (v.Refused,MetadataError,bundle.BadSource,OSError,struct.error,zipfile.BadZipFile) as e:
        print(json.dumps({"status":"no_verified_receipt","reason":v.problem(e)}),file=sys.stderr)
        return 2

if __name__=="__main__":
    sys.exit(main())
