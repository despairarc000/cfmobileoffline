#!/usr/bin/env python3
"""
elf_il2cpp_helper.py — Stdlib-only ELF32 ARM PHDR + IL2CPP global-metadata.dat v27 helper.

Works identically on Windows and Termux/Android (Python 3.8+, stdlib only).
Read-only against immutable binaries; never modifies target files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

PINNED_LIB_SHA256 = "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"
PINNED_METADATA_SHA256 = "CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36"

DEFAULT_WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_LIB_PATH = DEFAULT_WORKSPACE_ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so"
DEFAULT_METADATA_PATH = (
    DEFAULT_WORKSPACE_ROOT / "assets" / "bin" / "Data" / "Managed" / "Metadata" / "global-metadata.dat"
)
DEFAULT_REPO_PATH = DEFAULT_WORKSPACE_ROOT / "cfmobileoffline"

PT_NAMES = {
    0: "NULL",
    1: "LOAD",
    2: "DYNAMIC",
    3: "INTERP",
    4: "NOTE",
    5: "SHLIB",
    6: "PHDR",
    7: "TLS",
    0x6474E550: "GNU_EH_FRAME",
    0x6474E551: "GNU_STACK",
    0x6474E552: "GNU_RELRO",
    0x70000001: "ARM_EXIDX",
}

PF_X = 0x1
PF_W = 0x2
PF_R = 0x4

CHUNK_SIZE = 1024 * 1024

METADATA_SECTIONS = [
    "stringLiteral",
    "stringLiteralData",
    "string",
    "events",
    "properties",
    "methods",
    "parameterDefaultValues",
    "fieldDefaultValues",
    "fieldAndParameterDefaultValueData",
    "fieldMarshaledSizes",
    "parameters",
    "fields",
    "genericParameters",
    "genericParameterConstraints",
    "genericContainers",
    "nestedTypes",
    "interfaces",
    "vtableMethods",
    "interfaceOffsets",
    "typeDefinitions",
    "images",
    "assemblies",
    "fieldRefs",
    "referencedAssemblies",
    "attributesInfo",
    "attributeTypes",
    "unresolvedVirtualCallParameterTypes",
    "unresolvedVirtualCallParameterRanges",
    "windowsRuntimeTypeNames",
    "windowsRuntimeStrings",
    "exportedTypeDefinitions",
]


class ElfError(RuntimeError):
    """Raised on malformed ELF32 or out-of-bounds address mapping."""


class MetadataError(RuntimeError):
    """Raised on malformed global-metadata.dat v27."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            buf = f.read(CHUNK_SIZE)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest().upper()


def parse_hex_or_int(val: str) -> int:
    s = val.strip()
    return int(s, 16) if s.lower().startswith("0x") else int(s, 10)


def normalize_hex(val: str) -> bytes:
    cleaned = re.sub(r"\s+", "", val)
    if len(cleaned) % 2 != 0:
        raise ValueError(f"Odd-length hex string: {val!r}")
    return bytes.fromhex(cleaned)


@dataclass(frozen=True)
class ProgramHeader:
    index: int
    p_type: int
    kind: str
    p_offset: int
    p_vaddr: int
    p_paddr: int
    p_filesz: int
    p_memsz: int
    p_flags: int
    p_align: int

    @property
    def flags_str(self) -> str:
        return (
            ("R" if self.p_flags & PF_R else "-")
            + ("W" if self.p_flags & PF_W else "-")
            + ("X" if self.p_flags & PF_X else "-")
        )

    @property
    def is_load(self) -> bool:
        return self.p_type == 1

    @property
    def is_exec(self) -> bool:
        return bool(self.p_flags & PF_X)

    @property
    def file_end(self) -> int:
        return self.p_offset + self.p_filesz

    @property
    def mem_end(self) -> int:
        return self.p_vaddr + self.p_memsz


class Elf32ArmBinary:
    """Read-only ELF32 little-endian ARM program-header parser and mapper."""

    def __init__(self, data: bytes, path: Optional[Path] = None) -> None:
        self.data = data
        self.path = path
        self.sha256 = sha256_bytes(data)

        if len(data) < 52:
            raise ElfError(f"File too small for ELF32 header: {len(data)} bytes")
        if data[:4] != b"\x7fELF":
            raise ElfError("Invalid ELF magic")
        ei_class, ei_data, ei_version = data[4], data[5], data[6]
        if ei_class != 1:
            raise ElfError(f"Expected ELF32 (class=1), got {ei_class}")
        if ei_data != 1:
            raise ElfError(f"Expected little-endian ELF (data=1), got {ei_data}")
        if ei_version != 1:
            raise ElfError(f"Unexpected ELF ident version: {ei_version}")

        (
            self.e_type,
            self.e_machine,
            self.e_version,
            self.e_entry,
            self.e_phoff,
            self.e_shoff,
            self.e_flags,
            self.e_ehsize,
            self.e_phentsize,
            self.e_phnum,
            self.e_shentsize,
            self.e_shnum,
            self.e_shstrndx,
        ) = struct.unpack_from("<HHIIIIIHHHHHH", data, 16)

        if self.e_machine != 40:  # EM_ARM
            raise ElfError(f"Expected EM_ARM (40), got e_machine={self.e_machine}")
        if self.e_phentsize != 32:
            raise ElfError(f"Expected 32-byte ELF32 Phdr, got {self.e_phentsize}")
        ph_end = self.e_phoff + self.e_phnum * self.e_phentsize
        if ph_end > len(data):
            raise ElfError(f"Program header table exceeds file size ({ph_end} > {len(data)})")

        phdrs: List[ProgramHeader] = []
        for idx in range(self.e_phnum):
            off = self.e_phoff + idx * 32
            p_type, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_flags, p_align = struct.unpack_from(
                "<IIIIIIII", data, off
            )
            phdrs.append(
                ProgramHeader(
                    index=idx,
                    p_type=p_type,
                    kind=PT_NAMES.get(p_type, f"0x{p_type:X}"),
                    p_offset=p_offset,
                    p_vaddr=p_vaddr,
                    p_paddr=p_paddr,
                    p_filesz=p_filesz,
                    p_memsz=p_memsz,
                    p_flags=p_flags,
                    p_align=p_align,
                )
            )
        self.phdrs = phdrs
        self.loads = [p for p in phdrs if p.is_load]
        self.exec_loads = [p for p in self.loads if p.is_exec]

    @classmethod
    def from_bytes(cls, data: bytes, path: Optional[Path] = None) -> "Elf32ArmBinary":
        return cls(data, path=path)

    @classmethod
    def from_file(cls, path: Path) -> "Elf32ArmBinary":
        return cls(path.read_bytes(), path=path)

    def vaddr_to_offset(self, vaddr: int) -> int:
        for ph in self.loads:
            if ph.p_vaddr <= vaddr < ph.p_vaddr + ph.p_filesz:
                off = ph.p_offset + (vaddr - ph.p_vaddr)
                if off >= len(self.data):
                    raise ElfError(f"Mapped file offset 0x{off:X} exceeds file size")
                return off
        for ph in self.loads:
            if ph.p_vaddr <= vaddr < ph.p_vaddr + ph.p_memsz:
                raise ElfError(
                    f"vaddr 0x{vaddr:X} is in unbacked BSS/NOBITS region of LOAD[{ph.index}]"
                )
        raise ElfError(f"vaddr 0x{vaddr:X} is not mapped by any PT_LOAD segment")

    def offset_to_vaddr(self, offset: int) -> int:
        for ph in self.loads:
            if ph.p_offset <= offset < ph.p_offset + ph.p_filesz:
                return ph.p_vaddr + (offset - ph.p_offset)
        raise ElfError(f"file offset 0x{offset:X} is not mapped by any PT_LOAD segment")

    def is_range_executable(self, vaddr: int, size: int) -> bool:
        if size <= 0:
            return False
        end = vaddr + size
        for ph in self.exec_loads:
            if ph.p_vaddr <= vaddr and end <= ph.p_vaddr + ph.p_filesz:
                return True
        return False

    def read_offset(self, offset: int, size: int) -> bytes:
        if offset < 0 or size < 0 or offset + size > len(self.data):
            raise ElfError(
                f"Offset read [0x{offset:X}..0x{offset + size:X}) out of bounds (size=0x{len(self.data):X})"
            )
        return self.data[offset : offset + size]

    def read_vaddr(self, vaddr: int, size: int) -> bytes:
        off = self.vaddr_to_offset(vaddr)
        if not self._range_in_single_load(vaddr, size):
            raise ElfError(f"vaddr range [0x{vaddr:X}..0x{vaddr + size:X}) crosses PT_LOAD boundary")
        return self.read_offset(off, size)

    def _range_in_single_load(self, vaddr: int, size: int) -> bool:
        end = vaddr + size
        return any(ph.p_vaddr <= vaddr and end <= ph.p_vaddr + ph.p_filesz for ph in self.loads)

    def verify_bytes(
        self,
        expected_hex: str,
        *,
        file_offset: Optional[int] = None,
        vaddr: Optional[int] = None,
    ) -> Tuple[bool, int, Optional[int], bytes]:
        expected = normalize_hex(expected_hex)
        if file_offset is None and vaddr is None:
            raise ValueError("Provide at least one of file_offset or vaddr")
        mapped_off = self.vaddr_to_offset(vaddr) if vaddr is not None else None
        if file_offset is not None and mapped_off is not None and file_offset != mapped_off:
            raise ElfError(
                f"vaddr 0x{vaddr:X} maps to 0x{mapped_off:X}, expected 0x{file_offset:X}"
            )
        target_off = file_offset if file_offset is not None else mapped_off
        assert target_off is not None
        actual = self.read_offset(target_off, len(expected))
        resolved_vaddr = vaddr if vaddr is not None else self.offset_to_vaddr(target_off)
        return actual == expected, target_off, resolved_vaddr, actual

    def find_code_caves(
        self,
        min_size: int = 32,
        align: int = 4,
        fill_byte: int = 0x00,
        exec_only: bool = True,
    ) -> List[Dict[str, object]]:
        """
        Scan mapped PT_LOAD segments for contiguous runs of `fill_byte`
        (plus report inter-segment alignment gap info if any).
        """
        if align <= 0:
            raise ValueError("align must be > 0")
        caves: List[Dict[str, object]] = []
        segments = self.exec_loads if exec_only else self.loads
        for ph in segments:
            seg_start = ph.p_offset
            seg_end = min(ph.file_end, len(self.data))
            run_start: Optional[int] = None
            for pos in range(seg_start, seg_end):
                if self.data[pos] == fill_byte:
                    if run_start is None:
                        run_start = pos
                else:
                    if run_start is not None:
                        self._record_cave(caves, ph, run_start, pos, min_size, align, fill_byte)
                        run_start = None
            if run_start is not None:
                self._record_cave(caves, ph, run_start, seg_end, min_size, align, fill_byte)

        caves.sort(key=lambda c: (-int(c["usable_size"]), int(c["file_offset"])))
        return caves

    def _record_cave(
        self,
        out: List[Dict[str, object]],
        ph: ProgramHeader,
        raw_start: int,
        raw_end: int,
        min_size: int,
        align: int,
        fill_byte: int,
    ) -> None:
        aligned_start = (raw_start + align - 1) // align * align
        usable = raw_end - aligned_start
        if usable < min_size:
            return
        vaddr = ph.p_vaddr + (aligned_start - ph.p_offset)
        out.append(
            {
                "segment_index": ph.index,
                "flags": ph.flags_str,
                "file_offset": aligned_start,
                "vaddr": vaddr,
                "raw_size": raw_end - raw_start,
                "usable_size": usable,
                "align": align,
                "fill_byte": f"0x{fill_byte:02X}",
                "at_segment_tail": raw_end == ph.file_end,
            }
        )

    def segment_gaps(self) -> List[Dict[str, object]]:
        """Report file/page alignment gaps between PT_LOAD segments (not mapped unless PHDR changed)."""
        ordered = sorted(self.loads, key=lambda p: p.p_offset)
        gaps: List[Dict[str, object]] = []
        for i in range(len(ordered) - 1):
            a, b = ordered[i], ordered[i + 1]
            if b.p_offset > a.file_end:
                gap_bytes = self.data[a.file_end : b.p_offset]
                gaps.append(
                    {
                        "after_load": a.index,
                        "before_load": b.index,
                        "file_start": a.file_end,
                        "file_end": b.p_offset,
                        "size": b.p_offset - a.file_end,
                        "all_zero": all(x == 0 for x in gap_bytes),
                        "note": "Unmapped file gap between PT_LOAD segments (not mapped into memory as-is).",
                    }
                )
        return gaps

    def summary(self) -> Dict[str, object]:
        page = 4096
        last_load = max(self.loads, key=lambda p: p.mem_end)
        next_file_page = (len(self.data) + page - 1) // page * page
        next_vm_page = (last_load.mem_end + page - 1) // page * page
        return {
            "file_bytes": len(self.data),
            "sha256": self.sha256,
            "matches_pinned_sha256": self.sha256 == PINNED_LIB_SHA256,
            "e_type": "ET_DYN" if self.e_type == 3 else f"0x{self.e_type:X}",
            "e_machine": "EM_ARM" if self.e_machine == 40 else self.e_machine,
            "e_flags": f"0x{self.e_flags:X}",
            "phdr_count": self.e_phnum,
            "next_page_aligned_file_offset": next_file_page,
            "next_page_aligned_vm_address": next_vm_page,
            "program_headers": [
                {
                    "index": ph.index,
                    "kind": ph.kind,
                    "flags": ph.flags_str,
                    "offset": f"0x{ph.p_offset:X}",
                    "vaddr": f"0x{ph.p_vaddr:X}",
                    "filesz": ph.p_filesz,
                    "memsz": ph.p_memsz,
                    "align": ph.p_align,
                }
                for ph in self.phdrs
            ],
            "inter_load_gaps": self.segment_gaps(),
        }


@dataclass(frozen=True)
class StringLiteralRecord:
    index: int
    length: int
    data_offset: int  # relative to stringLiteralDataOffset
    file_offset: int  # absolute offset in global-metadata.dat
    text: str


@dataclass(frozen=True)
class ImageDef:
    index: int
    name: str
    assembly_index: int
    type_start: int
    type_count: int


@dataclass(frozen=True)
class TypeDef:
    index: int
    name: str
    namespace: str
    parent_index: int
    field_start: int
    field_count: int
    method_start: int
    method_count: int
    token: int

    @property
    def full_name(self) -> str:
        return f"{self.namespace}.{self.name}" if self.namespace else self.name


@dataclass(frozen=True)
class FieldDef:
    index: int
    name: str
    type_index: int
    token: int


@dataclass(frozen=True)
class MethodDef:
    index: int
    name: str
    declaring_type_index: int
    return_type_index: int
    parameter_start: int
    parameter_count: int
    token: int


class MetadataV27:
    """Read-only parser for IL2CPP global-metadata.dat version 27."""

    MAGIC = 0xFAB11BAF
    VERSION = 27

    def __init__(self, data: bytes, path: Optional[Path] = None) -> None:
        self.data = data
        self.path = path
        self.sha256 = sha256_bytes(data)

        if len(data) < 256:
            raise MetadataError(f"Metadata file too small: {len(data)} bytes")
        magic, version = struct.unpack_from("<II", data, 0)
        if magic != self.MAGIC:
            raise MetadataError(f"Invalid metadata magic: 0x{magic:08X}")
        if version != self.VERSION:
            raise MetadataError(f"Expected metadata version 27, got {version}")

        self.sections: Dict[str, Tuple[int, int]] = {}
        for i, name in enumerate(METADATA_SECTIONS):
            off, sz = struct.unpack_from("<II", data, 8 + i * 8)
            if off + sz > len(data):
                raise MetadataError(
                    f"Section '{name}' [0x{off:X}..0x{off + sz:X}) exceeds file size 0x{len(data):X}"
                )
            self.sections[name] = (off, sz)

        self._str_off, self._str_sz = self.sections["string"]
        self._str_table = data[self._str_off : self._str_off + self._str_sz]

    @classmethod
    def from_bytes(cls, data: bytes, path: Optional[Path] = None) -> "MetadataV27":
        return cls(data, path=path)

    @classmethod
    def from_file(cls, path: Path) -> "MetadataV27":
        return cls(path.read_bytes(), path=path)

    def get_string(self, index: int) -> str:
        if index < 0 or index >= self._str_sz:
            return f"<OOB:{index}>"
        end = self._str_table.find(b"\x00", index)
        if end < 0:
            end = self._str_sz
        return self._str_table[index:end].decode("utf-8", errors="replace")

    def string_literal_count(self) -> int:
        return self.sections["stringLiteral"][1] // 8

    def string_literals(self) -> List[StringLiteralRecord]:
        sl_off, sl_sz = self.sections["stringLiteral"]
        sld_off, sld_sz = self.sections["stringLiteralData"]
        count = sl_sz // 8
        out: List[StringLiteralRecord] = []
        for idx in range(count):
            length, data_offset = struct.unpack_from("<II", self.data, sl_off + idx * 8)
            if data_offset + length > sld_sz:
                raise MetadataError(
                    f"StringLiteral[{idx}] out of stringLiteralData bounds "
                    f"(off={data_offset}, len={length}, section_sz={sld_sz})"
                )
            abs_off = sld_off + data_offset
            raw = self.data[abs_off : abs_off + length]
            out.append(
                StringLiteralRecord(
                    index=idx,
                    length=length,
                    data_offset=data_offset,
                    file_offset=abs_off,
                    text=raw.decode("utf-8", errors="replace"),
                )
            )
        return out

    def images(self) -> List[ImageDef]:
        off, sz = self.sections["images"]
        count = sz // 40
        out: List[ImageDef] = []
        for i in range(count):
            vals = struct.unpack_from("<10i", self.data, off + i * 40)
            out.append(
                ImageDef(
                    index=i,
                    name=self.get_string(vals[0]),
                    assembly_index=vals[1],
                    type_start=vals[2],
                    type_count=vals[3],
                )
            )
        return out

    def type_count(self) -> int:
        return self.sections["typeDefinitions"][1] // 88

    def types(self) -> List[TypeDef]:
        off, sz = self.sections["typeDefinitions"]
        count = sz // 88
        out: List[TypeDef] = []
        for i in range(count):
            v = struct.unpack_from("<16i8HII", self.data, off + i * 88)
            out.append(
                TypeDef(
                    index=i,
                    name=self.get_string(v[0]),
                    namespace=self.get_string(v[1]),
                    parent_index=v[4],
                    field_start=v[8],
                    method_start=v[9],
                    method_count=v[16],
                    field_count=v[18],
                    token=v[25],
                )
            )
        return out

    def field_count(self) -> int:
        return self.sections["fields"][1] // 12

    def fields(self, type_def: Optional[TypeDef] = None) -> List[FieldDef]:
        off, sz = self.sections["fields"]
        total = sz // 12
        if type_def is None:
            start, count = 0, total
        else:
            if type_def.field_start < 0 or type_def.field_count == 0:
                return []
            start, count = type_def.field_start, type_def.field_count
        out: List[FieldDef] = []
        for i in range(start, start + count):
            name_idx, type_idx, token = struct.unpack_from("<iiI", self.data, off + i * 12)
            out.append(
                FieldDef(
                    index=i,
                    name=self.get_string(name_idx),
                    type_index=type_idx,
                    token=token,
                )
            )
        return out

    def method_count(self) -> int:
        return self.sections["methods"][1] // 32

    def methods(self, type_def: Optional[TypeDef] = None) -> List[MethodDef]:
        off, sz = self.sections["methods"]
        total = sz // 32
        if type_def is None:
            start, count = 0, total
        else:
            if type_def.method_start < 0 or type_def.method_count == 0:
                return []
            start, count = type_def.method_start, type_def.method_count
        out: List[MethodDef] = []
        for i in range(start, start + count):
            name_idx, decl_idx, ret_idx, param_start, _gen_idx, token, _flags, _iflags_slot_pcount = (
                struct.unpack_from("<iiiiiIHH", self.data, off + i * 32)
            )
            # In v27 32-byte Il2CppMethodDefinition: flags(u16), iflags(u16), slot(u16), parameterCount(u16)
            # wait: 6*4 = 24 + 4*2 = 32 bytes -> unpack '<iiiiiIHHHH' would be 36! Let's check exact tail bytes.
            # Actually 32 bytes = 8 * 4: (nameIndex, declaringType, returnType, parameterStart, genericContainerIndex, token, flags_iflags, slot_parameterCount)
            raw_tail = struct.unpack_from("<HHHH", self.data, off + i * 32 + 24)
            param_count = raw_tail[3]
            out.append(
                MethodDef(
                    index=i,
                    name=self.get_string(name_idx),
                    declaring_type_index=decl_idx,
                    return_type_index=ret_idx,
                    parameter_start=param_start,
                    parameter_count=param_count,
                    token=token,
                )
            )
        return out

    def summary(self) -> Dict[str, object]:
        return {
            "file_bytes": len(self.data),
            "sha256": self.sha256,
            "matches_pinned_sha256": self.sha256 == PINNED_METADATA_SHA256,
            "version": self.VERSION,
            "string_literals": self.string_literal_count(),
            "images": len(self.images()),
            "types": self.type_count(),
            "fields": self.field_count(),
            "methods": self.method_count(),
        }


class EvidenceLookup:
    """
    Optional read-only lookup for dump.cs and script.json from local files or
    `git -C cfmobileoffline show origin/version3/implementation3:source-evidence/raw/...`.
    """

    def __init__(
        self,
        repo_path: Path = DEFAULT_REPO_PATH,
        git_ref: str = "origin/version3/implementation3",
        dump_cs_path: Optional[Path] = None,
        script_json_path: Optional[Path] = None,
    ) -> None:
        self.repo_path = repo_path
        self.git_ref = git_ref
        self.dump_cs_path = dump_cs_path
        self.script_json_path = script_json_path
        self._dump_text: Optional[str] = None
        self._script_data: Optional[Dict[str, object]] = None

    def _git_show_bytes(self, rel_path: str) -> Optional[bytes]:
        if not self.repo_path.exists():
            return None
        proc = subprocess.run(
            ["git", "-C", str(self.repo_path), "show", f"{self.git_ref}:{rel_path}"],
            capture_output=True,
            check=False,
        )
        if proc.returncode != 0:
            return None
        return proc.stdout

    def has_git_evidence(self) -> Dict[str, Optional[int]]:
        result: Dict[str, Optional[int]] = {}
        for name in ("source-evidence/raw/dump.cs", "source-evidence/raw/script.json"):
            if not self.repo_path.exists():
                result[name] = None
                continue
            proc = subprocess.run(
                ["git", "-C", str(self.repo_path), "cat-file", "-s", f"{self.git_ref}:{name}"],
                capture_output=True,
                text=True,
                check=False,
            )
            result[name] = int(proc.stdout.strip()) if proc.returncode == 0 and proc.stdout.strip().isdigit() else None
        return result

    def load_dump_cs(self) -> Optional[str]:
        if self._dump_text is not None:
            return self._dump_text
        if self.dump_cs_path and self.dump_cs_path.is_file():
            self._dump_text = self.dump_cs_path.read_text(encoding="utf-8", errors="replace")
            return self._dump_text
        raw = self._git_show_bytes("source-evidence/raw/dump.cs")
        if raw is not None:
            self._dump_text = raw.decode("utf-8", errors="replace")
        return self._dump_text

    def load_script_json(self) -> Optional[Dict[str, object]]:
        if self._script_data is not None:
            return self._script_data
        if self.script_json_path and self.script_json_path.is_file():
            self._script_data = json.loads(self.script_json_path.read_text(encoding="utf-8"))
            return self._script_data
        raw = self._git_show_bytes("source-evidence/raw/script.json")
        if raw is not None:
            self._script_data = json.loads(raw.decode("utf-8"))
        return self._script_data

    def search_methods(self, pattern: str, limit: int = 25) -> List[Dict[str, object]]:
        sj = self.load_script_json()
        if not sj or "ScriptMethod" not in sj:
            return []
        rx = re.compile(pattern, re.IGNORECASE)
        hits: List[Dict[str, object]] = []
        for entry in sj["ScriptMethod"]:  # type: ignore[index]
            name = entry.get("Name", "")
            if rx.search(name):
                hits.append(entry)
                if len(hits) >= limit:
                    break
        return hits

    def search_dump(self, pattern: str, limit: int = 25) -> List[Tuple[int, str]]:
        txt = self.load_dump_cs()
        if txt is None:
            return []
        rx = re.compile(pattern, re.IGNORECASE)
        hits: List[Tuple[int, str]] = []
        for lineno, line in enumerate(txt.splitlines(), start=1):
            if rx.search(line):
                hits.append((lineno, line))
                if len(hits) >= limit:
                    break
        return hits


def run_self_test(lib_path: Path, metadata_path: Path, repo_path: Path) -> int:
    print("=== elf_il2cpp_helper.py READ-ONLY SELF-TEST ===")
    elf = Elf32ArmBinary.from_file(lib_path)
    meta = MetadataV27.from_file(metadata_path)
    ev = EvidenceLookup(repo_path=repo_path)

    esum = elf.summary()
    msum = meta.summary()
    print(f"libil2cpp.so: {len(elf.data):,} bytes | SHA-256={elf.sha256} | pinned_ok={esum['matches_pinned_sha256']}")
    if not esum["matches_pinned_sha256"]:
        print("ERROR: libil2cpp.so SHA-256 mismatch!", file=sys.stderr)
        return 1
    for ph in elf.phdrs:
        print(
            f"  PHDR[{ph.index}] {ph.kind:10s} {ph.flags_str} "
            f"off=0x{ph.p_offset:07X} va=0x{ph.p_vaddr:07X} "
            f"filesz={ph.p_filesz:8d} memsz={ph.p_memsz:8d} align={ph.p_align}"
        )

    # Check round-trip vaddr <-> offset across both LOAD segments.
    for test_va in (0x0, 0x34, 0x1000, 0xD12D74, 0xF64890):
        off = elf.vaddr_to_offset(test_va)
        va2 = elf.offset_to_vaddr(off)
        assert va2 == test_va, f"Roundtrip failed for 0x{test_va:X}"
    # RW LOAD has 0x1000 delta between p_vaddr (0xF61AD0) and p_offset (0xF60AD0).
    rw = elf.loads[1]
    rw_off = elf.vaddr_to_offset(rw.p_vaddr)
    assert rw_off == rw.p_offset and elf.offset_to_vaddr(rw_off) == rw.p_vaddr
    print(
        f"  Verified vaddr<->offset roundtrip: RX delta=0x{elf.loads[0].p_vaddr - elf.loads[0].p_offset:X}, "
        f"RW delta=0x{rw.p_vaddr - rw.p_offset:X}"
    )

    caves = elf.find_code_caves(min_size=32, align=4, fill_byte=0x00, exec_only=True)
    print(f"  Executable zero-run code caves (>=32B, 4B aligned): {len(caves)}")
    for c in caves[:5]:
        print(
            f"    off=0x{c['file_offset']:07X} va=0x{c['vaddr']:07X} "
            f"usable={c['usable_size']}B tail={c['at_segment_tail']}"
        )

    print(
        f"global-metadata.dat: {len(meta.data):,} bytes | SHA-256={meta.sha256} | "
        f"pinned_ok={msum['matches_pinned_sha256']}"
    )
    if not msum["matches_pinned_sha256"]:
        print("ERROR: global-metadata.dat SHA-256 mismatch!", file=sys.stderr)
        return 1
    lits = meta.string_literals()
    types = meta.types()
    aihp = next((t for t in types if t.name == "AIHP"), None)
    assert len(lits) == msum["string_literals"]
    assert aihp is not None
    aihp_fields = [f.name for f in meta.fields(aihp)]
    aihp_methods = [m.name for m in meta.methods(aihp)]
    print(
        f"  Literals={len(lits)} | Images={msum['images']} | Types={len(types)} | "
        f"Fields={msum['fields']} | Methods={msum['methods']}"
    )
    print(f"  Sample Type 'AIHP': fields={aihp_fields[:6]}... methods={aihp_methods}")

    git_ev = ev.has_git_evidence()
    print(f"  Git evidence (origin/version3/implementation3): {git_ev}")
    print("[SELF-TEST PASSED]")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="ELF32 ARM + global-metadata.dat v27 read-only inspector.")
    p.add_argument("--lib", type=Path, default=DEFAULT_LIB_PATH, help="Path to libil2cpp.so.")
    p.add_argument("--metadata", type=Path, default=DEFAULT_METADATA_PATH, help="Path to global-metadata.dat.")
    p.add_argument("--repo", type=Path, default=DEFAULT_REPO_PATH, help="Path to cfmobileoffline git repo.")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("self-test", help="Run read-only verification against pinned workspace binaries.")
    sub.add_parser("elf-summary", help="Print ELF32 PHDR summary as JSON.")
    sub.add_parser("meta-summary", help="Print global-metadata.dat v27 summary as JSON.")

    p_va = sub.add_parser("vaddr-to-offset", help="Convert ELF vaddr to file offset.")
    p_va.add_argument("vaddr", help="Virtual address (hex or decimal).")

    p_off = sub.add_parser("offset-to-vaddr", help="Convert ELF file offset to vaddr.")
    p_off.add_argument("offset", help="File offset (hex or decimal).")

    p_read = sub.add_parser("read", help="Read bytes from ELF at vaddr or file offset.")
    p_read.add_argument("--vaddr", help="Virtual address (hex or dec).")
    p_read.add_argument("--offset", help="File offset (hex or dec).")
    p_read.add_argument("--size", type=int, default=16, help="Byte count to read.")
    p_read.add_argument("--expect", help="Optional expected hex bytes to verify.")

    p_caves = sub.add_parser("caves", help="Scan executable PT_LOAD segments for zero/padding caves.")
    p_caves.add_argument("--min-size", type=int, default=32)
    p_caves.add_argument("--align", type=int, default=4)
    p_caves.add_argument("--fill", default="0x00")
    p_caves.add_argument("--limit", type=int, default=20)

    p_lit = sub.add_parser("find-literal", help="Search global-metadata.dat string literals.")
    p_lit.add_argument("pattern")
    p_lit.add_argument("--limit", type=int, default=30)

    p_type = sub.add_parser("inspect-type", help="Inspect type fields and methods from global-metadata.dat.")
    p_type.add_argument("name")

    p_ev = sub.add_parser("evidence", help="Lookup symbol/regex in origin/version3/implementation3 dump.cs/script.json.")
    p_ev.add_argument("pattern")
    p_ev.add_argument("--dump-cs", type=Path, default=None)
    p_ev.add_argument("--script-json", type=Path, default=None)
    p_ev.add_argument("--limit", type=int, default=20)

    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "self-test":
        return run_self_test(args.lib, args.metadata, args.repo)
    if args.cmd == "elf-summary":
        print(json.dumps(Elf32ArmBinary.from_file(args.lib).summary(), indent=2))
        return 0
    if args.cmd == "meta-summary":
        print(json.dumps(MetadataV27.from_file(args.metadata).summary(), indent=2))
        return 0
    if args.cmd == "vaddr-to-offset":
        elf = Elf32ArmBinary.from_file(args.lib)
        va = parse_hex_or_int(args.vaddr)
        off = elf.vaddr_to_offset(va)
        print(f"vaddr=0x{va:X} -> file_offset=0x{off:X} ({off})")
        return 0
    if args.cmd == "offset-to-vaddr":
        elf = Elf32ArmBinary.from_file(args.lib)
        off = parse_hex_or_int(args.offset)
        va = elf.offset_to_vaddr(off)
        print(f"file_offset=0x{off:X} -> vaddr=0x{va:X} ({va})")
        return 0
    if args.cmd == "read":
        elf = Elf32ArmBinary.from_file(args.lib)
        off = parse_hex_or_int(args.offset) if args.offset else None
        va = parse_hex_or_int(args.vaddr) if args.vaddr else None
        if args.expect:
            ok, roff, rva, raw = elf.verify_bytes(args.expect, file_offset=off, vaddr=va)
            print(f"match={ok} file_offset=0x{roff:X} vaddr=0x{rva:X} bytes={raw.hex().upper()}")
            return 0 if ok else 2
        if va is not None:
            raw = elf.read_vaddr(va, args.size)
            roff = elf.vaddr_to_offset(va)
            rva = va
        elif off is not None:
            raw = elf.read_offset(off, args.size)
            roff = off
            rva = elf.offset_to_vaddr(off)
        else:
            print("ERROR: specify --vaddr or --offset", file=sys.stderr)
            return 1
        print(f"file_offset=0x{roff:X} vaddr=0x{rva:X} bytes={raw.hex().upper()}")
        return 0
    if args.cmd == "caves":
        elf = Elf32ArmBinary.from_file(args.lib)
        fill = parse_hex_or_int(args.fill) & 0xFF
        caves = elf.find_code_caves(min_size=args.min_size, align=args.align, fill_byte=fill)
        for c in caves[: args.limit]:
            print(
                f"off=0x{c['file_offset']:07X} va=0x{c['vaddr']:07X} "
                f"usable={c['usable_size']}B raw={c['raw_size']}B seg={c['segment_index']} tail={c['at_segment_tail']}"
            )
        return 0
    if args.cmd == "find-literal":
        meta = MetadataV27.from_file(args.metadata)
        rx = re.compile(args.pattern)
        shown = 0
        for rec in meta.string_literals():
            if rx.search(rec.text):
                print(f"[{rec.index}] off=0x{rec.file_offset:X} len={rec.length} {rec.text!r}")
                shown += 1
                if shown >= args.limit:
                    break
        return 0
    if args.cmd == "inspect-type":
        meta = MetadataV27.from_file(args.metadata)
        hits = [t for t in meta.types() if t.name == args.name or t.full_name == args.name]
        if not hits:
            hits = [t for t in meta.types() if args.name.lower() in t.full_name.lower()][:10]
        for t in hits:
            print(f"Type[{t.index}] {t.full_name} token=0x{t.token:08X}")
            for f in meta.fields(t):
                print(f"  field  [{f.index}] {f.name} (typeIdx={f.type_index}, token=0x{f.token:08X})")
            for m in meta.methods(t):
                print(f"  method [{m.index}] {m.name} (params={m.parameter_count}, token=0x{m.token:08X})")
        return 0
    if args.cmd == "evidence":
        ev = EvidenceLookup(
            repo_path=args.repo,
            dump_cs_path=args.dump_cs,
            script_json_path=args.script_json,
        )
        print("Git availability:", ev.has_git_evidence())
        print("ScriptMethod hits:")
        for m in ev.search_methods(args.pattern, limit=args.limit):
            print(f"  0x{m['Address']:X} {m['Name']} :: {m['Signature']}")
        print("dump.cs hits:")
        for ln, txt in ev.search_dump(args.pattern, limit=args.limit):
            print(f"  L{ln}: {txt}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
