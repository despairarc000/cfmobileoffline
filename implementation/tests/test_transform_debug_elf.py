"""Independent structural/refusal fixtures. Fake ELF only; not a real game."""
import copy, hashlib, json, pathlib, struct, subprocess, sys, tempfile, unittest, zipfile
import transform_debug_elf as t

def imm12(x):
    for n in range(16):
        for y in range(256):
            if t.immrot((n<<8)|y)==x:return n<<8|y
    raise AssertionError("synthetic immediate out of range")
def pack_word(b,at,x):struct.pack_into("<I",b,at,x)
def make_fake():
    data=bytearray(0x5000);data[:16]=b"\x7fELF\x01\x01\x01"+bytes(9)
    elfh=(3,40,1,0,52,0x4000,0x5000200,52,32,8,40,3,2)
    struct.pack_into("<HHIIIIIHHHHHH",data,16,*elfh)
    dstr=b"\0liblog.so\0__android_log_print\0";data[0x400:0x400+len(dstr)]=dstr
    struct.pack_into("<IIIBBH",data,0x510,11,0,0,0x12,0,0)
    struct.pack_into("<2I",data,0x600,1,2)
    struct.pack_into("<4I",data,0x700,0x3400,22,0x3600,(1<<8)|22)
    # Synthetic entry and PLT semantics; these are authored generic A32 instructions.
    prologue=0xe92d4c70;pack_word(data,0x800,prologue)
    plt=0x1020
    pack_word(data,plt,0xe28fc000|imm12(0x2000))
    pack_word(data,plt+4,0xe28cc000|imm12(0x500))
    pack_word(data,plt+8,0xe5bcf000|0xd8)
    for i,(start,desc) in enumerate(((0x800,1),(0x900,1),(0x900,0x80000000),(0x1000,1))):
        addr=0x1800+8*i;struct.pack_into("<2I",data,addr,(start-addr)&0x7fffffff,desc)
    tags=[(1,1),(5,0x400),(10,len(dstr)),(6,0x500),(11,16),(4,0x600),(23,0x700),(2,16),(20,17),(19,8),(0,0)]
    for i,(k,v) in enumerate(tags):struct.pack_into("<2I",data,0x2100+i*8,k,v)
    ph=((6,52,52,52,256,256,4,4),
        (1,0,0,0,0x2000,0x2000,5,4096),
        (1,0x2000,0x3000,0x3000,0x1000,0x1800,6,4096),
        (2,0x2100,0x3100,0x3100,len(tags)*8,len(tags)*8,6,4),
        (4,0x300,0x300,0x300,16,16,4,4),
        (0x6474e551,0,0,0,0,0,6,16),
        (0x70000001,0x1800,0x1800,0x1800,32,32,4,4),
        (0x6474e552,0x2000,0x3000,0x3000,0x800,0x800,6,16))
    for i,p in enumerate(ph):struct.pack_into("<8I",data,52+i*32,*p)
    names=b"\0.plt\0.shstrtab\0";data[0x4100:0x4100+len(names)]=names
    struct.pack_into("<10I",data,0x4000+40,1,1,6,0x100c-12,0x100c-12,44,0,0,4,0)
    struct.pack_into("<10I",data,0x4000+80,6,3,0,0,0x4100,len(names),0,0,1,0)
    # Test-specific minimal structural payload only (not the working diagnostic).
    code=0x6200
    # The fixture must model exact traditional .plt start: plt+20+12*1=0x1020.
    payload=struct.pack("<3I",t.branch_word(code,plt,True),prologue,t.branch_word(code+8,0x804))
    raw=bytes(data)
    spec=dict(format="test-only",native_size=len(raw),native_sha256=t.sha(raw),apk_size=0,apk_sha256="",page=4096,entry=0x800,code=code,rx=0x6000,rw=0xa000,flag=0xa200,log_plt=plt,log_got=0x3600,log_symbol_index=1,log_reloc_index=1,plt_section=(0x1000,44),exidx_count=4,exidx_equal_starts=1,exidx_end=0x1000,expected_elf=(3,40,0x5000200,52,32,8,0x4000,40,3,2),expected_phdr=ph,wrapper_len=len(payload),wrapper_sha256=t.sha(payload),wrapper_hex=payload.hex(),tag="fixture",message="fixture")
    return raw,spec

class Guards(unittest.TestCase):
    def setUp(self):self.orig,self.spec=make_fake()
    def changed(self,at,new,repin=False):
        v=bytearray(self.orig);v[at:at+len(new)]=new;s=copy.deepcopy(self.spec)
        if repin:s["native_sha256"]=t.sha(v)
        return bytes(v),s
    def test_fake_elf_exact_transform(self):
        a=t._build(self.orig,self.spec);b=t._build(self.orig,self.spec)
        self.assertEqual(a,b);r=t._verify(self.orig,a,self.spec);self.assertTrue(r["old_BSS_RELRO_GOT_EXIDX_unchanged"])
        self.assertFalse(r["new_unwind_coverage"]);self.assertFalse(r["gameplay_verified"])
        self.assertEqual(len(a),0x7000);self.assertEqual(a[52:52+256],self.orig[52:52+256])
        self.assertEqual(a[0x1800:0x1820],self.orig[0x1800:0x1820])
        self.assertEqual(t.branch_target(t.u32(a,0x800),0x800),0x6200)
        self.assertEqual(a[0x5200:0x520c],bytes.fromhex(self.spec["wrapper_hex"]))
    def test_wrong_native_hash(self):
        d,s=self.changed(0x900,b"x")
        with self.assertRaises(t.Refusal):t._build(d,s)
    def test_wrong_native_size(self):
        with self.assertRaises(t.Refusal):t._build(self.orig[:-1],self.spec)
    def test_wrong_entry_even_if_repin(self):
        d,s=self.changed(0x800,b"\0"*4,True)
        with self.assertRaisesRegex(t.Refusal,"entry-frame"):t._build(d,s)
    def test_wrong_method_header_even_if_repin(self):
        d,s=self.changed(18,b"\x03\x00",True)
        with self.assertRaises(t.Refusal):t._build(d,s)
    def test_wrong_old_phdr_even_if_repin(self):
        d,s=self.changed(52+2*32+20,struct.pack("<I",0x1900),True)
        with self.assertRaisesRegex(t.Refusal,"layout mismatch"):t._build(d,s)
    def test_wrong_plt_got_even_if_repin(self):
        d,s=self.changed(0x1028,struct.pack("<I",0xe5bcf0d4),True)
        with self.assertRaisesRegex(t.Refusal,"PLC|PLT"):t._build(d,s)
    def test_wrong_log_relocation_even_if_repin(self):
        d,s=self.changed(0x70c,struct.pack("<I",0x100|21),True)
        with self.assertRaisesRegex(t.Refusal,"relocation"):t._build(d,s)
    def test_wrong_log_symbol_even_if_repin(self):
        d,s=self.changed(0x51c,b"\x11",True)
        with self.assertRaisesRegex(t.Refusal,"log symbol"):t._build(d,s)
    def test_exidx_preserves_duplicate_and_rejects_decrease(self):
        self.assertTrue(t._verify(self.orig,t._build(self.orig,self.spec),self.spec)["old_BSS_RELRO_GOT_EXIDX_unchanged"])
        d,s=self.changed(0x1810,struct.pack("<I",(0x880-0x1810)&0x7fffffff),True)
        with self.assertRaisesRegex(t.Refusal,"descending EXIDX"):t._build(d,s)
    def test_terminal_exidx_guard(self):
        d,s=self.changed(0x181c,b"\0"*4,True)
        with self.assertRaisesRegex(t.Refusal,"EXIDX boundary"):t._build(d,s)
    def test_malformed_manifest_payload_or_layout(self):
        for key,value in (("wrapper_sha256","0"*64),("rx",0x7000),("flag",0x6200),("page",16384),("code",0x40000000)):
            s=copy.deepcopy(self.spec);s[key]=value
            with self.subTest(key=key),self.assertRaises(t.Refusal):t._build(self.orig,s)
    def test_wrapper_unintended_external_branch(self):
        s=copy.deepcopy(self.spec);p=bytearray.fromhex(s["wrapper_hex"]);pack_word(p,0,t.branch_word(s["code"],0x900,True));s["wrapper_hex"]=p.hex();s["wrapper_sha256"]=t.sha(p)
        with self.assertRaisesRegex(t.Refusal,"control-flow"):t._build(self.orig,s)
    def test_candidate_malformed_original_and_append(self):
        c=t._build(self.orig,self.spec)
        # Entry, other original code, original metadata, old PHDR, new table WX,
        # new code, marker, unused padding, and file tail.
        for at in [0x800,0x902,0x181c,52+32+20,0x5000+8*32+24,0x5200,0x6200,0x5900,0x6fff]:
            v=bytearray(c);v[at]^=1
            with self.subTest(at=at),self.assertRaises(t.Refusal):t._verify(self.orig,bytes(v),self.spec)
        for v in [c[:-1],c+b"\0"]:
            with self.assertRaises(t.Refusal):t._verify(self.orig,v,self.spec)
    def test_a32_reach_limits(self):
        self.assertEqual(t.branch_target(t.branch_word(0x200000,0x200004),0x200000),0x200004)
        for target in [0x40000000,0x200002]:
            with self.assertRaises(t.Refusal):t.branch_word(0x200000,target)
    def test_ordinary_owner_file_read_only(self):
        with tempfile.TemporaryDirectory() as temp:
            p=pathlib.Path(temp)/"input.so";p.write_bytes(self.orig);out,d=t.source(p,self.spec)
            self.assertEqual(out,self.orig);self.assertEqual(d,t.sha(self.orig));self.assertEqual(p.read_bytes(),self.orig)
    def test_fake_zip_and_duplicate_native_entry(self):
        with tempfile.TemporaryDirectory() as temp:
            p=pathlib.Path(temp)/"fake.apk"
            with zipfile.ZipFile(p,"w") as z:z.writestr(t.NATIVE_MEMBER,self.orig)
            s=copy.deepcopy(self.spec);s["apk_size"]=p.stat().st_size;s["apk_sha256"]=t.sha(p.read_bytes())
            self.assertEqual(t.source(p,s)[0],self.orig)
            with zipfile.ZipFile(p,"a") as z:
                import warnings
                with warnings.catch_warnings():warnings.simplefilter("ignore");z.writestr(t.NATIVE_MEMBER,self.orig)
            s["apk_size"]=p.stat().st_size;s["apk_sha256"]=t.sha(p.read_bytes())
            with self.assertRaisesRegex(t.Refusal,"duplicate"):t.source(p,s)
    def test_public_cli_never_accepts_fake_and_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            p=pathlib.Path(temp)/"fake.so";p.write_bytes(self.orig)
            out=pathlib.Path(temp)/"new.so"
            cli=pathlib.Path(t.__file__)
            r=subprocess.run([sys.executable,"-B",str(cli),"build",str(p),str(out)],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists());self.assertEqual(p.read_bytes(),self.orig)
            out.write_bytes(b"existing")
            r=subprocess.run([sys.executable,"-B",str(cli),"build",str(p),str(out)],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertEqual(out.read_bytes(),b"existing")
    def test_map_geometry_fail_closed(self):
        orig=list(self.spec["expected_phdr"])
        for index,position,value in [(2,2,0x1000),(2,4,0x1900),(2,6,7),(2,7,0x4000),(2,1,0x2001)]:
            bad=orig.copy();p=list(bad[index]);p[position]=value;bad[index]=tuple(p)
            with self.subTest(position=position,value=value),self.assertRaises(t.Refusal):t.maps_ok(self.orig,bad,4096)
        with self.assertRaises(t.Refusal):t.maps_ok(self.orig,orig,16384)
    def test_manifest_pinned_against_altered_contents(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as temp:
            p=pathlib.Path(temp)/"manifest.json";p.write_bytes(t.MANIFEST_PATH.read_bytes()+b" ")
            with patch.object(t,"MANIFEST_PATH",p):
                with self.assertRaisesRegex(t.Refusal,"manifest hash"):t.manifest()
    def test_candidate_original_relro_and_header_tamper(self):
        c=t._build(self.orig,self.spec)
        for at in [0x5000+7*32+20,0x5000+1*32+8,44,28]:
            b=bytearray(c);b[at]^=1
            with self.subTest(at=at),self.assertRaises(t.Refusal):t._verify(self.orig,bytes(b),self.spec)
    def test_actual_authored_manifest_only(self):
        m=t.manifest();self.assertEqual(len(t.authored_wrapper(m)),141)
        self.assertEqual(m["wrapper_sha256"],"d0b04d83457de4783084275d5862a663c2c27f130aa8a1ee1801b3c2ffea9085")
        self.assertEqual(t.layout(b"",tuple(map(tuple,m["expected_phdr"])),m)[2],16785408)
if __name__=="__main__":unittest.main()
