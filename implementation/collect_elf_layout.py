#!/usr/bin/env python3
"""Read-only, exact-owner-APK ELF receipt. No extraction or modification."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import zipfile

APK_BYTES = 1062994494
APK_SHA = "96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209"
NATIVE = "lib/armeabi-v7a/libil2cpp.so"
NATIVE_BYTES = 16776768
NATIVE_SHA = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
MAX_APK = APK_BYTES + 32 * 1024**2
MAX_OUTPUT = 32768
LIMIT = 2**32
LOGGER = b"__android_log_print"
LOAD, DYNAMIC, PHDR, EXIDX = 1, 2, 6, 0x70000001
PH_NAMES = {0:"NULL", 1:"LOAD", 2:"DYNAMIC", 3:"INTERP", 4:"NOTE", 6:"PHDR",
            0x70000001:"ARM_EXIDX", 0x6474e551:"GNU_STACK", 0x6474e552:"GNU_RELRO"}
FIELDS = ("type","offset","vaddr","paddr","filesz","memsz","flags","align")


class Refusal(ValueError):
    """Fixed, non-private diagnostic label."""


def req(condition, message):
    if not condition:
        raise Refusal(message)


def sha_file(f):
    f.seek(0)
    h = hashlib.sha256()
    while True:
        b = f.read(1024 * 1024)
        if not b:
            break
        h.update(b)
    return h.hexdigest()


def identity(f):
    s = os.fstat(f.fileno())
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def up(x, a):
    return (x + a - 1) // a * a


def down(x, a):
    return x // a * a


def span(start, size, limit, label):
    req(0 <= start <= limit and 0 <= size <= limit-start, label)


def one(rows, tag, why):
    out = [r for r in rows if r["type"] == tag]
    req(len(out) == 1, why)
    return out[0]


def mapped(loads, vaddr, size, flag=4):
    span(vaddr, size, LIMIT, "virtual_range")
    choices = [r for r in loads if r["flags"] & flag == flag
               and r["vaddr"] <= vaddr
               and vaddr + size <= r["vaddr"] + r["filesz"]]
    req(len(choices) == 1, "ambiguous_or_unmapped_file_range")
    r = choices[0]
    return r["offset"] + vaddr - r["vaddr"]


def in_mem(loads, vaddr, size, required, forbidden=0):
    return sum(r["vaddr"] <= vaddr and vaddr + size <= r["vaddr"] + r["memsz"]
               and r["flags"] & required == required and not (r["flags"] & forbidden)
               for r in loads) == 1


def elf_layout(data, page):
    req(page in (4096,16384,65536), "unsupported_page_argument")
    req(len(data) >= 52, "short_elf_header")
    h = struct.unpack_from("<16sHHIIIIIHHHHHH",data)
    ident, etype, machine, version, entry, phoff, shoff, flags, ehsize, entsize, count, _, _, _ = h
    req(ident[:7] == b"\x7fELF\x01\x01\x01" and etype == 3 and machine == 40
        and version == 1 and ehsize == 52 and entsize == 32, "unsupported_elf_format")
    req(1 <= count <= 32 and phoff >= ehsize and phoff % 4 == 0, "invalid_program_header_table")
    span(phoff, count*entsize, len(data), "program_header_extent")
    rows = [dict(zip(FIELDS,struct.unpack_from("<8I",data,phoff+i*entsize)))
            for i in range(count)]
    loads = [r for r in rows if r["type"] == LOAD]
    req(len(loads) >= 2, "missing_loads")
    for r in rows:
        if r["type"] != 0:
            span(r["offset"],r["filesz"],len(data),"segment_file_extent")
            span(r["vaddr"],r["memsz"],LIMIT,"segment_virtual_extent")
    prior_end = -1
    all_page_aligned = True
    for r in loads:
        o,v,f,m,a,p = (r[k] for k in ("offset","vaddr","filesz","memsz","align","flags"))
        req(0 < m and f <= m and p in (4,5,6) and a >= 4096 and a & (a-1) == 0
            and o % a == v % a, "unsupported_load_geometry_or_permissions")
        all_page_aligned &= a >= page and o % page == v % page
        req(down(v,4096) >= prior_end,"overlapping_or_unsorted_load_vm_pages")
        prior_end = up(v+m,4096)
    req(loads[0]["offset"] == 0 and loads[0]["vaddr"] == 0 and
        loads[0]["filesz"] >= ehsize and loads[0]["flags"] & 4, "unmapped_elf_header")
    page_ranges = [(down(r["vaddr"],page),up(r["vaddr"]+r["memsz"],page)) for r in loads]
    no_page_overlap = all(page_ranges[i-1][1] <= x[0] for i,x in enumerate(page_ranges) if i)
    ph = one(rows,PHDR,"missing_or_ambiguous_pt_phdr")
    req(rows.index(ph) < rows.index(loads[0]) and ph["offset"] == phoff
        and ph["filesz"] == ph["memsz"] == count*entsize
        and ph["flags"] & 4 and mapped(loads,ph["vaddr"],ph["filesz"]) == phoff,
        "pt_phdr_not_mapped_to_table")
    for kind in (DYNAMIC, EXIDX, 0x6474e552):
        r = one(rows,kind,"required_original_metadata_header_missing")
        req(r["filesz"] > 0 and r["filesz"] <= r["memsz"] and
            mapped(loads,r["vaddr"],r["filesz"]) == r["offset"],"metadata_header_not_mapped")
    return rows, loads, {
        "elf_class":"ELF32", "endianness":"little", "machine":"ARM",
        "elf_type":"ET_DYN","elf_flags":flags,"program_headers_offset":phoff,
        "program_header_entry_bytes":entsize,"program_header_count":count,
        "program_headers":[{"index":i,**r,"kind":PH_NAMES.get(r["type"],"other")} for i,r in enumerate(rows)],
        "phdr_mapped_readable":True,
        "no_wx_loads":True,
        "load_page_ranges":[{"start":a,"end_exclusive":b} for a,b in page_ranges],
        "reported_page_load_congruence":bool(all_page_aligned),
        "reported_page_vm_ranges_disjoint":no_page_overlap,
        "next_page_aligned_file_offset":up(len(data),page),
        "next_page_aligned_vm_address":up(max(r["vaddr"]+r["memsz"] for r in loads),page)
    }


def prel31(word, place):
    req(word & 0x80000000 == 0,"invalid_prel31_top_bit")
    value = word & 0x7fffffff
    if value & 0x40000000:
        value -= 0x80000000
    result = place + value
    span(result,1,LIMIT,"prel31_out_of_address_range")
    return result


def exidx_info(data, rows, loads):
    x = one(rows,EXIDX,"missing_exidx")
    size,va,off = (x[k] for k in ("filesz","vaddr","offset"))
    req(8 <= size <= 2 * 1024**2 and size % 8 == 0 and va % 4 == 0 and off % 4 == 0
        and size == x["memsz"] and x["flags"] == 4
        and mapped(loads,va,size) == off, "invalid_exidx_extent")
    terminal = []
    previous = -1
    for i in range(size//8):
        first, second = struct.unpack_from("<II",data,off+i*8)
        start = prel31(first,va+i*8)
        address = start & ~1
        req(address > previous,"exidx_unsorted_or_duplicate_start")
        # A final sentinel with CANTUNWIND may mark the exclusive end of RX.
        sentinel = i+1 == size//8 and second == 1 and any(
            r["flags"] & 1 and address == r["vaddr"]+r["filesz"] for r in loads)
        req(sentinel or in_mem(loads,address,1,5,2),"exidx_start_outside_exec")
        if second == 1:
            kind = "cantunwind"
        elif second & 0x80000000:
            kind = "compact_encoding"
        else:
            extab = prel31(second,va+i*8+4)
            req(extab % 4 == 0,"unaligned_extab_reference")
            mapped(loads,extab,4)
            kind = "external_encoding_reference_mapped"
        terminal.append({"start_rva":start,"encoding_kind":kind,
                         "is_rx_end_sentinel":bool(sentinel),"next_start_rva":None})
        if len(terminal) > 1:
            terminal[-2]["next_start_rva"] = start
        if len(terminal) > 4:
            terminal.pop(0)
        previous = address
    return {"status":"extent_and_start_index_validated", "rva":va,
            "file_offset":off,"bytes":size,"entries":size//8,
            "terminal_entries":terminal,"last_range_end_known":False,
            "actual_unwind_semantics_verified":False,"new_wrapper_unwind_verified":False}


def dyn_info(data, rows, loads):
    d = one(rows,DYNAMIC,"missing_dynamic")
    req(8 <= d["filesz"] <= 65536 and d["filesz"] % 8 == 0,"unsupported_dynamic_extent")
    tags = {}
    terminated = False
    wanted = {1,5,6,10,11,20,2,23,19}
    for i in range(0,d["filesz"],8):
        tag,n = struct.unpack_from("<II",data,d["offset"]+i)
        if tag == 0:
            terminated = True
            break
        if tag in wanted:
            req(tag == 1 or tag not in tags,"duplicate_dynamic_tag")
            tags.setdefault(tag,[]).append(n)
    req(terminated,"unterminated_dynamic")
    req(all(k in tags for k in (1,5,6,10,11,20,2,23)),"missing_dynamic_identity_tags")
    get = lambda k: tags[k][0]
    ss, st, sy, rel, rb = get(10),get(5),get(6),get(23),get(2)
    req(0 < ss <= 4 * 1024**2 and get(11) == 16 and get(20) == 17
        and (19 not in tags or get(19) == 8), "unsupported_dynamic_entry_formats")
    req(0 < rb <= 2*1024**2 and rb % 8 == 0,"unsupported_plt_relocation_extent")
    so = mapped(loads,st,ss)
    ro = mapped(loads,rel,rb)
    req(len(tags[1]) <= 128,"too_many_needed_entries")
    def string(idx):
        req(idx < ss,"dynamic_name_index")
        end = data.find(b"\0",so+idx,so+min(ss,idx+513))
        req(end >= 0,"invalid_dynamic_string")
        return data[so+idx:end]
    liblog = b"liblog.so" in [string(idx) for idx in tags[1]]
    matches = []
    for i in range(0,rb,8):
        target,info = struct.unpack_from("<II",data,ro+i)
        sym,typ = info>>8,info&255
        symoff = mapped(loads,sy+sym*16,16)
        nm,val,size,st_info,other,shndx = struct.unpack_from("<IIIBBH",data,symoff)
        if string(nm) == LOGGER:
            req(len(matches)<4,"too_many_logger_relocations")
            matches.append({"symbol":"__android_log_print","symbol_index":sym,
                            "relocation_index":i//8,"relocation_type":typ,
                            "relocation_rva":rel+i,"target_rva":target,
                            "target_writable_nonexec":target%4 == 0 and in_mem(loads,target,4,6,1),
                            "undefined_import":shndx == 0 and val == 0,
                            "symbol_binding":st_info>>4,"symbol_type":st_info&15})
    good = liblog and len(matches)==1
    if good:
        m=matches[0]
        good = m["relocation_type"]==22 and m["target_writable_nonexec"] and m["undefined_import"] and m["symbol_binding"] in (1,2) and m["symbol_type"] in (0,2)
    return {"status":"verified_import_relocation" if good else "unresolved",
            "needed_liblog_so":liblog,"plt_rel_count":rb//8,"logger_relocations":matches,
            "resolved_executable_stub_verified":False,"actual_logger_abi_verified":False}


def inspect_elf(data,page):
    rows,loads,out = elf_layout(data,page)
    for name,fn in (("arm_exidx",exidx_info),("liblog_import",dyn_info)):
        try:
            out[name]=fn(data,rows,loads)
        except Refusal as e:
            out[name]={"status":"unresolved","reason":str(e)}
    return out


def native_inventory(z,page):
    infos = z.infolist()
    req(0 < len(infos) <= 2048,"archive_entry_count")
    names = [x.filename for x in infos]
    req(len(names)==len(set(names)),"duplicate_zip_names")
    ordered=sorted(infos,key=lambda x:x.header_offset)
    offsets=[x.header_offset for x in ordered]
    req(len(offsets)==len(set(offsets)) and all(0 <= x < z.start_dir for x in offsets),
        "duplicate_or_invalid_zip_offsets")
    rows=[]
    for idx,i in enumerate(ordered):
        name=i.filename
        if not name.startswith("lib/") or not name.endswith(".so"):
            continue
        parts=name.split("/")
        req(len(rows)<64 and len(parts)==3 and len(name)<160 and name.isascii()
            and all(part and all(c.isalnum() or c in "._-" for c in part) for part in parts)
            and all(part not in (".","..") for part in parts),"unsupported_native_name_or_count")
        req(i.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) and not (i.flag_bits&1),
            "unsupported_native_zip_method")
        z.fp.seek(i.header_offset)
        h=z.fp.read(30)
        req(len(h)==30 and h[:4]==b"PK\x03\x04","native_local_header")
        flags,method=struct.unpack_from("<HH",h,6)
        crc,cs,us,nl,el=struct.unpack_from("<IIIHH",h,14)
        req(flags==i.flag_bits and method==i.compress_type and nl==len(name)
            and z.fp.read(nl)==name.encode("ascii"),"native_local_metadata_mismatch")
        req(flags&8 or (crc,cs,us)==(i.CRC,i.compress_size,i.file_size),"native_local_sizes_mismatch")
        req(not (flags&8) or all(x in (0,y) for x,y in zip((crc,cs,us),(i.CRC,i.compress_size,i.file_size))),
            "native_descriptor_header_mismatch")
        data_offset=i.header_offset+30+nl+el
        bound=offsets[idx+1] if idx+1<len(offsets) else z.start_dir
        span(data_offset,i.compress_size,bound,"native_zip_payload_extent")
        stored=method==zipfile.ZIP_STORED
        req(not stored or i.compress_size==i.file_size,"stored_native_size_mismatch")
        rows.append({"entry":name,"stored":stored,"bytes":i.file_size,
                     "data_offset":data_offset,"offset_mod_reported_page":data_offset%page,
                     "stored_page_aligned":data_offset%page==0 if stored else None})
    req(any(x["entry"]==NATIVE for x in rows),"missing_exact_native_member")
    return sorted(rows,key=lambda x:x["entry"])


def inspect_archive(path,page,original):
    with path.open("rb") as f:
        initial=identity(f)
        req(0<initial[2]<=MAX_APK and (not original or initial[2]==APK_BYTES),"unsupported_archive_size")
        sha=sha_file(f)
        req(not original or sha==APK_SHA,"unsupported_original_apk_sha")
        with zipfile.ZipFile(f,"r") as z:
            rows=native_inventory(z,page)
            n=z.getinfo(NATIVE)
            req(n.file_size==NATIVE_BYTES,"unsupported_native_size")
            data=z.read(n)
            req(len(data)==NATIVE_BYTES and hashlib.sha256(data).hexdigest()==NATIVE_SHA,"unsupported_native_sha")
            layout=inspect_elf(data,page) if original else None
            if original:
                req(layout["program_header_count"] == 8
                    and sum(r["type"]==LOAD for r in layout["program_headers"])==2,
                    "unexpected_original_program_header_inventory")
        req(sha_file(f)==sha and identity(f)==initial,"source_changed_during_receipt")
        s=path.stat()
        req((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==initial,"source_path_changed")
    stored=sum(x["stored"] for x in rows)
    report={"apk_bytes":initial[2],"apk_sha256":sha,"native_sha256":NATIVE_SHA,
            "native_bytes":NATIVE_BYTES,"source_sha_rechecked":True,"native_entries":rows,
            "stored_native_count":stored,
            "stored_native_entries_all_page_aligned":bool(stored) and all(x["stored_page_aligned"] for x in rows if x["stored"]),
            "all_native_entries_direct_map_geometry":bool(rows) and all(x["stored"] and x["stored_page_aligned"] for x in rows),
            "android_extract_native_libs_setting_verified":False,"android_signature_verified":False}
    if original:
        report["elf"]=layout
    return report


def receipt(original,control,page,source):
    base=inspect_archive(original,page,True)
    elf=base["elf"]
    result={"schema":"cf-owner-elf-layout-receipt-v1","evidence":"owner_local_static_metadata",
            "page_bytes":page,"page_source":source,"device_page_independently_measured":False,
            "original":base,"original_payload_written":False,"raw_native_bytes_exported":False,
            "elf_reported_page_geometry_pass":elf["reported_page_load_congruence"]
            and elf["reported_page_vm_ranges_disjoint"],
            "original_static_prerequisites":{
                "program_headers_and_reported_page_geometry":
                    elf["reported_page_load_congruence"] and elf["reported_page_vm_ranges_disjoint"],
                "exception_index_extent_and_start_encoding":
                    elf["arm_exidx"]["status"]=="extent_and_start_index_validated",
                "existing_liblog_import_relocation":
                    elf["liblog_import"]["status"]=="verified_import_relocation",
                "new_wrapper_unwind_verified":False,
                "resolved_logger_stub_verified":False},
            "diagnostic_native_integration_authorized_by_receipt":False,
            "actual_android_load_verified":False,
            "limitations":["Final exception-index range and unwind instructions are not classified as wrapper coverage.",
                           "Dynamic import relocation is not resolved executable PLT stub or logger ABI.",
                           "ZIP offsets are not Android extraction settings, cryptographic signature or loader proof."]}
    if control is not None:
        req(not os.path.samefile(original,control),"control_must_be_distinct")
        result["existing_control"]=inspect_archive(control,page,False)
        result["existing_control"]["full_payload_equivalence_verified"]=False
        result["existing_control"]["native_inventory_matches_names_and_sizes"]=(
            [(x["entry"],x["bytes"]) for x in base["native_entries"]]==
            [(x["entry"],x["bytes"]) for x in result["existing_control"]["native_entries"]])
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("--control",type=Path,help="Optional previously generated separately named control APK")
    p.add_argument("--reported-page-size",type=int,choices=(4096,16384,65536))
    a=p.parse_args()
    try:
        result=receipt(a.original,a.control,a.reported_page_size or 4096,
                       "owner_argument" if a.reported_page_size else "project_default_assumption")
        output=json.dumps(result,indent=2)
        req(len(output.encode("utf8"))<=MAX_OUTPUT,"receipt_limit")
        print(output)
    except Refusal as e:
        print(json.dumps({"status":"refused","reason":str(e),"native_bytes_exported":False}))
        return 1
    except (OSError,ValueError,zipfile.BadZipFile,struct.error,KeyError):
        print(json.dumps({"status":"refused","reason":"file_or_unsupported_format","native_bytes_exported":False}))
        return 1
    return 0


if __name__=="__main__":
    sys.exit(main())
