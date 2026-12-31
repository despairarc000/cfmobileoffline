#!/usr/bin/env python3
"""Bounded local SerializedFile metadata only; no bodies, exports or map edits.

Reuses collect_map_metadata.py from the prior verified tool branch.
"""
import argparse
import collections
import hashlib
import json
import os
import struct
import sys
import zipfile

import collect_map_metadata as base

MENU_SHA = "59e47ed58186404030408b73cc3212e09b78acdc156afd3180c84289198e7845"
MENU_SIZE = 782304
NODES = ("level0", "globalgamemanagers", "globalgamemanagers.assets")
MAX_NODE = 16 * base.MIB
MAX_METADATA = 8 * base.MIB
MAX_TOTAL_DECODE = 48 * base.MIB
MAX_TYPES = 4096
MAX_OBJECTS = 100000
MAX_EXTERNALS = 1024
MAX_TREE_NODES = 50000
MAX_TREE_STRINGS = 2 * base.MIB
MAX_GROUP_OUTPUT = 96
MAX_SAMPLE = 4
MAX_EXTERNAL_OUTPUT = 32
MAX_REPORT = 128 * 1024

# These native class IDs are structural observations, not object field schemas.
NATIVE_LABELS = {1:"GameObject", 4:"Transform", 23:"MeshRenderer", 33:"MeshFilter",
                 43:"Mesh", 54:"Rigidbody", 55:"PhysicsManager", 56:"Collider",
                 64:"MeshCollider", 65:"BoxCollider", 78:"TagManager",
                 104:"RenderSettings", 114:"MonoBehaviour", 115:"MonoScript",
                 135:"SphereCollider", 136:"CapsuleCollider", 137:"SkinnedMeshRenderer",
                 141:"BuildSettings", 143:"CharacterController", 154:"TerrainCollider",
                 156:"TerrainData", 157:"LightmapSettings", 195:"NavMeshAgent",
                 205:"LODGroup", 218:"Terrain", 224:"RectTransform", 238:"NavMeshData"}

class MetadataError(ValueError):
    pass

def need(ok, reason):
    if not ok:
        raise MetadataError(reason)

class Cursor:
    def __init__(self, raw, pos, end):
        self.raw = raw
        self.pos = pos
        self.end = end

    def get(self, form):
        n = struct.calcsize("<"+form)
        need(self.pos+n <= self.end, "metadata_truncated")
        row = struct.unpack_from("<"+form, self.raw, self.pos)
        self.pos += n
        return row[0] if len(row) == 1 else row

    def take(self, n):
        need(0 <= n <= self.end-self.pos, "metadata_truncated")
        out = self.raw[self.pos:self.pos+n]
        self.pos += n
        return out

    def align(self):
        self.take((-self.pos) % 4)

    def flag(self):
        value = self.get("B")
        need(value in (0,1), "invalid_boolean")
        return bool(value)

    def count(self, limit, reason):
        n = self.get("i")
        need(0 <= n <= limit, reason)
        return n

    def text(self, limit=1024):
        stop = self.raw.find(b"\0", self.pos, min(self.end,self.pos+limit+1))
        need(stop >= self.pos, "metadata_string_bound")
        try:
            value = self.raw[self.pos:stop].decode("utf-8", "strict")
        except UnicodeError as exc:
            raise MetadataError("metadata_string_encoding") from exc
        self.pos = stop+1
        return value

def tree_extent(c):
    """Validate V22 blob boundaries, depth and local string indices, not fields."""
    n = c.count(MAX_TREE_NODES, "type_tree_count")
    size = c.count(MAX_TREE_STRINGS, "type_tree_string_bound")
    need(n > 0, "unsupported_empty_embedded_tree")
    # V22 adds the 64-bit referenced-type hash to the 24-byte base record.
    fmt = struct.Struct("<hBBIIiiiQ")
    packed = c.take(n*fmt.size)
    strings = c.take(size)
    prev = -1
    for i, row in enumerate(fmt.iter_unpack(packed)):
        depth = row[1]
        need((depth == 0 if i == 0 else 0 < depth <= prev+1), "type_tree_depth")
        prev = depth
        for offset in row[3:5]:
            if not (offset & 0x80000000):  # local strings; common IDs not resolved
                need(offset < size and strings.find(b"\0",offset) >= offset,
                     "type_tree_string_index")
    return n

def type_record(c, has_trees, is_reference=False):
    cid = c.get("i")
    stripped = c.flag()
    index = c.get("h")
    need(index >= -1, "script_index_value")
    if cid in (-1,114) or index >= 0:
        c.take(16)  # script hash; don't export
    c.take(16)      # old type hash
    nodes = 0
    if has_trees:
        nodes = tree_extent(c)
        if is_reference:
            for _ in range(3):
                c.text()
        else:
            deps = c.count(MAX_TYPES, "type_dependencies_count")
            c.take(deps*4)
    return (cid, stripped, index, nodes)

def parse_serialized(raw):
    """Return internal validated table metadata, never object payload bytes."""
    need(len(raw) >= 48, "serialized_header_truncated")
    _, _, version, _ = struct.unpack_from(">IIII",raw)
    need(version == 22, "unsupported_serialized_version")
    # Unity's own v22+ detector specifies 64-bit metadata size at byte 16,
    # and metadata endian at 40. For small little-endian files, older parser
    # descriptions (u32 at byte 20) give the same size; check reserved/endian.
    need(raw[40] == 0, "unsupported_serialized_endian")
    need(raw[41:48] == b"\0"*7, "unsupported_serialized_reserved")
    meta, total, offset = struct.unpack_from(">QQQ",raw,16)
    need(total == len(raw), "serialized_file_size")
    need(0 < meta <= MAX_METADATA and 48+meta <= offset <= total,
         "serialized_metadata_data_extent")
    c = Cursor(raw,48,48+meta)
    unity = c.text(64)
    need(unity in ("2020.3.12f1","2020.3.12f1c1","0.0.0"), "unsupported_serialized_unity")
    platform = c.get("i")
    trees = c.flag()
    types = [type_record(c,trees) for _ in range(c.count(MAX_TYPES,"type_count"))]
    count = c.count(MAX_OBJECTS,"object_count")
    objects = {}
    extents = []
    for _ in range(count):
        c.align()
        path_id, relative, size, type_index = c.get("qqIi")
        need(path_id and path_id not in objects, "object_path_null_or_duplicate")
        need(0 <= type_index < len(types), "object_type_index")
        need(0 <= relative <= total-offset and size <= total-offset-relative,
             "object_data_extent")
        objects[path_id] = (type_index,size)
        if size:
            extents.append((relative,relative+size))
    extents.sort()
    need(all(left[1] <= right[0] for left,right in zip(extents,extents[1:])),
         "object_data_overlap")
    scripts = []
    for _ in range(c.count(MAX_TYPES,"script_reference_count")):
        file_index = c.get("i")
        c.align()
        scripts.append((file_index,c.get("q")))
    externals = []
    for _ in range(c.count(MAX_EXTERNALS,"external_count")):
        c.text()      # historical empty field; don't export
        c.take(16)    # GUID; don't export
        kind = c.get("i")
        path = c.text()
        need(bool(path) and all(ch.isprintable() for ch in path),
             "external_path")
        externals.append((kind,path))
    ref_count = c.count(MAX_TYPES,"reference_type_count")
    refs = [type_record(c,trees,True) for _ in range(ref_count)]
    c.text(4096)  # user information deliberately not exported
    padding = c.take(c.end-c.pos)
    need(len(padding) <= 15 and not any(padding), "serialized_metadata_trailing")
    return {"unity":unity,"platform":platform,"type_trees":trees,
            "metadata_bytes":meta,"data_offset":offset,"types":types,
            "objects":objects,"scripts":scripts,"externals":externals,
            "ref_types":len(refs)}

def read_node(stream, blocks, node, decode, budget):
    name, start, length = node
    need(0 < length <= MAX_NODE, "node_size_bound")
    end = start+length
    selected = [(i,b) for i,b in enumerate(blocks) if b[0] < end and b[1] > start]
    work = sum(b[1]-b[0] for _,b in selected)
    if work > budget:
        return None,0,{"status":"scan_budget","file":name,"bytes":length}
    data = bytearray()
    for i,(left,right,pos,packed,codec) in selected:
        try:
            encoded=base.read_at(stream,pos,packed,pos+packed)
            raw=base.decompress(encoded,right-left,codec,decode)
        except base.BadSource as exc:
            return None,work,{"status":"unreadable","file":name,"bytes":length,
                              "block_index":i,"reason":str(exc)}
        data += raw[max(0,start-left):min(right,end)-left]
    need(len(data)==length,"node_coverage")
    return data,work,{"status":"fully_decoded","file":name,"bytes":length,
                      "sha256":hashlib.sha256(data).hexdigest()}

def resolve_script(owner, tindex, all_parsed):
    scene = all_parsed[owner]
    index = scene["types"][tindex][2]
    row = {"serialized_script_index":index}
    if index == -1:
        return {**row,"status":"no_script_index"}
    if index >= len(scene["scripts"]):
        return {**row,"status":"script_index_unresolved"}
    fid,pid = scene["scripts"][index]
    row.update(file_index=fid,path_id=pid)
    if pid == 0:
        return {**row,"status":"null_path_id"}
    if fid < 0 or fid > len(scene["externals"]):
        return {**row,"status":"file_index_unresolved"}
    if fid == 0:
        target = owner
        row["target_selection"] = "local_file"
    else:
        _,name = scene["externals"][fid-1]
        row["external_path"] = name
        if name not in all_parsed:
            options = [x for x in all_parsed if x.rsplit("/",1)[-1] == name.rsplit("/",1)[-1]]
            return {**row,"status":"external_not_resolved",
                    "basename_candidates":options[:MAX_SAMPLE]}
        target = name
        row["target_selection"] = "exact_parsed_external_name"
    row["target_file"] = target
    other=all_parsed[target]
    value = other["objects"].get(pid)
    if value is None:
        return {**row,"status":"target_path_missing"}
    cid=other["types"][value[0]][0]
    return {**row,"status":"target_monoscript_metadata" if cid == 115 else "target_not_monoscript",
            "target_native_class_id":cid,
            "script_class_name":"not_decoded"}

def summarize(owner, all_parsed):
    table=all_parsed[owner]
    by_class=collections.Counter()
    by_type=collections.Counter()
    samples=collections.defaultdict(list)
    mono_groups=collections.defaultdict(list)
    for pid,(index,_size) in table["objects"].items():
        cid=table["types"][index][0]
        by_class[cid]+=1
        by_type[index]+=1
        if cid in (78,115,141) and len(samples[cid])<MAX_SAMPLE:
            samples[cid].append(pid)
        if cid == 114 and len(mono_groups[index])<MAX_SAMPLE:
            mono_groups[index].append(pid)
    is_menu = owner.rsplit("/",1)[-1]=="level0"
    groups=[]
    if is_menu:
        for index,path_sample in sorted(mono_groups.items())[:MAX_GROUP_OUTPUT]:
            cid,stripped,_,tree_nodes=table["types"][index]
            groups.append({"serialized_type_index":index,"native_class_id":cid,
                           "stripped_flag":stripped,"embedded_tree_nodes":tree_nodes,
                           "object_count":by_type[index],"path_id_sample":path_sample,
                           "script_reference":resolve_script(owner,index,all_parsed)})
    return {"serialized_version":22,"metadata_endian":"little","unity_version":table["unity"],
            "platform_id":table["platform"],"type_tree_enabled":table["type_trees"],
            "unity_version_stripped":table["unity"]=="0.0.0",
            "metadata_bytes":table["metadata_bytes"],"data_offset":table["data_offset"],
            "type_count":len(table["types"]),"object_count":len(table["objects"]),
            "script_reference_count":len(table["scripts"]),"external_count":len(table["externals"]),
            "reference_type_count":table["ref_types"],
            "native_class_census":[{"id":i,"label":NATIVE_LABELS.get(i),"count":n}
                                  for i,n in sorted(by_class.items())],
            "selected_native_path_samples":[{"class_id":i,"path_ids":ids,
                                              "total":by_class[i]}
                                             for i,ids in sorted(samples.items())],
            "external_path_sample":[{"file_index":i+1,"kind":kind,"path":p}
                                    for i,(kind,p) in enumerate(table["externals"][:MAX_EXTERNAL_OUTPUT])],
            "mono_behaviour_group_count":len(mono_groups),
            "mono_behaviour_group_sample":groups,
            "object_field_decoding":"not_attempted","build_settings_paths":"not_decoded"}

def scan(stream, identity, decoder_name, decode, menu_sha=MENU_SHA, menu_size=MENU_SIZE):
    stream.seek(0,os.SEEK_END)
    base.require(stream.tell()==identity.apk_size,"apk_size_identity")
    base.require(base.fingerprint(stream)==identity.apk_sha,"apk_sha_identity")
    origin=base.bundle_origin(stream,identity)
    blocks,nodes,layout=base.directory(stream,origin,identity,decode)
    remaining=MAX_TOTAL_DECODE
    parsed={}
    receipt=[]
    for wanted in NODES:
        options=[x for x in nodes if x[0].rsplit("/",1)[-1]==wanted]
        item={"target":wanted}
        if len(options)!=1:
            receipt.append({**item,"status":"missing" if not options else "ambiguous"})
            continue
        node=options[0]
        try:
            data,spent,row=read_node(stream,blocks,node,decode,remaining)
            remaining-=spent
            item.update(row)
            if data is None:
                receipt.append(item)
                continue
            if wanted=="level0":
                base.require(item["bytes"]==menu_size and item["sha256"]==menu_sha,
                             "menu_node_identity")
            try:
                parsed[item["file"]]=parse_serialized(data)
                item["metadata_status"]="validated"
            except MetadataError as exc:
                item.update(metadata_status="refused",metadata_reason=str(exc))
            finally:
                del data
        except MetadataError as exc:
            item.update(status=str(exc))
        receipt.append(item)
    for item in receipt:
        if item.get("metadata_status")=="validated":
            item["metadata"]=summarize(item["file"],parsed)
    base.require(base.fingerprint(stream)==identity.apk_sha,"source_changed")
    base.require(stream.seek(0,os.SEEK_END)==identity.apk_size,"source_size_changed")
    result={"schema":"cf-owner-menu-serialized-metadata-v1","apk_sha256":identity.apk_sha,
            "bundle_sha256":identity.bundle_sha,"source_sha_rechecked":True,
            "decoder":decoder_name,"unityfs":layout,"targets":receipt,
            "decode_budget_charged":MAX_TOTAL_DECODE-remaining,
            "raw_content_exported":False,"runtime_tested":False,
            "limits":{"max_group_sample":MAX_GROUP_OUTPUT,"max_path_sample":MAX_SAMPLE,
                      "max_external_sample":MAX_EXTERNAL_OUTPUT},
            "unverified":["MapItem class names and fields","BuildSettings scene paths",
                          "object references beyond reported structural script entries",
                          "scene routing, geometry, navigation and runtime"]}
    base.require(len(json.dumps(result,ensure_ascii=True))<=MAX_REPORT,"receipt_size_bound")
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original_apk")
    ap.add_argument("--menu",action="store_true",required=True,
                    help="opt in to bounded menu/manager metadata scan")
    opts=ap.parse_args()
    try:
        backend,decode=base.get_decoder()
        with open(opts.original_apk,"rb") as stream:
            before=os.fstat(stream.fileno())
            out=scan(stream,base.ORIGINAL,backend,decode)
            after=os.fstat(stream.fileno())
            linked=os.stat(opts.original_apk)
            key=lambda v:(v.st_dev,v.st_ino,v.st_size,v.st_mtime_ns,v.st_ctime_ns)
            base.require(key(before)==key(after)==key(linked),"source_path_or_stat_changed")
        print(json.dumps(out,ensure_ascii=True,separators=(",",":")))
        return 0
    except (base.BadSource,MetadataError,OSError,zipfile.BadZipFile,ImportError,struct.error) as exc:
        reason=str(exc) if isinstance(exc,(base.BadSource,MetadataError)) else type(exc).__name__
        print(json.dumps({"status":"collection_refused","reason":reason,
                          "no_metadata_receipt":True}),file=sys.stderr)
        return 2

if __name__=="__main__":
    sys.exit(main())
