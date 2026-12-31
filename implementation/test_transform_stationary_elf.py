"""Independent structural/refusal fixtures. Fake ELF only; not a real game."""
import copy, hashlib, json, pathlib, struct, subprocess, sys, tempfile, unittest, zipfile
import transform_stationary_elf as t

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


def fixture():
    raw,spec=make_fake()
    data=bytearray(raw)
    # Two additional fabricated entry instructions (not the game's original words).
    pack_word(data,0x900,0xe1a00000);pack_word(data,0xa00,0xe1a01001);pack_word(data,0xb00,t.branch_word(0xb00,0x1200,True))
    raw=bytes(data);spec["native_sha256"]=t.sha(raw)
    def component(name,entry,offset,payload,edges,instruction_bytes=None,link=False):
        slot=spec["rx"]+offset
        return dict(name=name,entry=entry,slot_offset=offset,slot_rva=slot,capacity=1024 if link else 512,entry_link=link,payload_len=len(payload),payload_sha256=t.sha(payload),payload_hex=payload.hex(),instruction_bytes=len(payload) if instruction_bytes is None else instruction_bytes,entry_original_sha256=t.sha(raw[entry:entry+4]),entry_branch_sha256=t.sha(t.word(t.branch_word(entry,slot,link))),external_branches=edges)
    observer=bytes.fromhex(spec.pop("wrapper_hex"))
    obs=component("observer",0x800,0x200,observer,[[14,True,0x1020],[14,False,0x804]])
    def guard(name,entry,offset):
        slot=spec["rx"]+offset
        # Deliberately simple synthetic conditional and unconditional edges.
        conditional=t.branch_word(slot,entry+8)&0x0fffffff
        payload=struct.pack("<2I",conditional,t.branch_word(slot+4,entry+4))
        return component(name,entry,offset,payload,[[0,False,entry+8],[14,False,entry+4]])
    stationary_slot=spec["rx"]+0x800
    stationary=component("stationary_guard",0xb00,0x800,t.word(t.branch_word(stationary_slot,0x1200)),[[14,False,0x1200]],link=True)
    spec["patches"]=[obs,guard("death_gate",0x900,0x400),guard("stale_guard",0xa00,0x600),stationary]
    return raw,spec

class CombinedGuards(unittest.TestCase):
    def setUp(self):self.raw,self.spec=fixture();self.out=t._build(self.raw,self.spec)
    def repin(self,offset,word):
        d=bytearray(self.raw);d[offset:offset+len(word)]=word;s=copy.deepcopy(self.spec);s["native_sha256"]=t.sha(d);return bytes(d),s
    def test_deterministic_four_component_exact_diff(self):
        self.assertEqual(self.out,t._build(self.raw,self.spec))
        r=t._verify(self.raw,self.out,self.spec);self.assertEqual(r["schema"],"phase2-stationary-diagnostic-elf-v1")
        self.assertEqual(r["approved_prefix_spans"],[{"offset":28,"length":4},{"offset":44,"length":2},{"offset":0x800,"length":4},{"offset":0x900,"length":4},{"offset":0xa00,"length":4},{"offset":0xb00,"length":4}])
        self.assertEqual([p["name"] for p in r["components"]],["observer","death_gate","stale_guard","stationary_guard"])
        self.assertEqual(len(self.out),0x7000)
        self.assertTrue(r["old_BSS_RELRO_GOT_EXIDX_unchanged"]);self.assertFalse(r["gameplay_verified"])
        self.assertTrue(r["experimental_behavior_guards"]);self.assertTrue(r["temporary_stationary_diagnostic"]);self.assertFalse(r["new_unwind_coverage"])
        # Independently check raw old prefix byte differences, full three new slots, and zero outside.
        allowed=set(range(28,32))|set(range(44,46))|set(range(0x800,0x804))|set(range(0x900,0x904))|set(range(0xa00,0xa04))|set(range(0xb00,0xb04))
        self.assertTrue(all(i in allowed for i,(a,b) in enumerate(zip(self.raw,self.out)) if a!=b))
        for patch in self.spec["patches"]:
            self.assertEqual(t.branch_target(t.u32(self.out,patch["entry"]),patch["entry"]),patch["slot_rva"])
            p=bytes.fromhex(patch["payload_hex"]);off=0x5000+patch["slot_offset"]
            self.assertEqual(self.out[off:off+len(p)],p)
            self.assertEqual(self.out[off+len(p):off+patch["capacity"]],bytes(patch["capacity"]-len(p)))
        self.assertEqual(self.out[0x6000:0x7000],bytes(4096))
    def test_all_four_original_sites_hash_guarded_even_if_repin(self):
        for off in (0x800,0x900,0xa00,0xb00):
            d,s=self.repin(off,b"\0"*4)
            with self.subTest(off=off),self.assertRaisesRegex(t.Refusal,"entry hash"):t._build(d,s)
    def test_wrong_native_whole_hash(self):
        d=bytearray(self.raw);d[0x1100]^=1
        with self.assertRaisesRegex(t.Refusal,"SHA"):t._build(d,self.spec)
    def test_each_guard_slot_must_be_disjoint_and_fixed(self):
        for i,change in [(1,{"slot_offset":0x200}),(2,{"slot_rva":0x6400}),(1,{"capacity":513}),(2,{"entry":0x900}),(3,{"capacity":512}),(3,{"slot_offset":0x600})]:
            s=copy.deepcopy(self.spec);s["patches"][i].update(change)
            with self.subTest(i=i,change=change),self.assertRaises(t.Refusal):t._build(self.raw,s)
    def test_no_partial_recipe_allowed(self):
        for i in range(4):
            s=copy.deepcopy(self.spec);s["patches"].pop(i)
            with self.subTest(i=i),self.assertRaisesRegex(t.Refusal,"components missing"):t._build(self.raw,s)
    def test_new_guard_recipe_entry_hash_refusal(self):
        for i in (1,2,3):
            s=copy.deepcopy(self.spec);s["patches"][i]["entry_branch_sha256"]="0"*64
            with self.assertRaisesRegex(t.Refusal,"branch recipe"):t._build(self.raw,s)
    def test_each_guard_payload_mutation_even_if_hash_recomputed(self):
        for i in (1,2,3):
            s=copy.deepcopy(self.spec);p=s["patches"][i];v=bytearray.fromhex(p["payload_hex"])
            pack_word(v,0,t.branch_word(p["slot_rva"],0x1100));p["payload_hex"]=v.hex();p["payload_sha256"]=t.sha(v)
            with self.assertRaisesRegex(t.Refusal,"external control|BLX immediate"):t._build(self.raw,s)
    def test_guard_external_condition_and_link_semantics(self):
        for i in (1,2,3):
            for mask in (0x10000000,0x01000000):
                s=copy.deepcopy(self.spec);p=s["patches"][i];v=bytearray.fromhex(p["payload_hex"])
                pack_word(v,0,t.u32(v,0)^mask);p["payload_hex"]=v.hex();p["payload_sha256"]=t.sha(v)
                with self.subTest(i=i,mask=mask),self.assertRaisesRegex(t.Refusal,"external control|BLX immediate"):t._build(self.raw,s)
    def test_unexpected_indirect_control_transfer(self):
        s=copy.deepcopy(self.spec);p=s["patches"][1];v=bytearray.fromhex(p["payload_hex"])
        pack_word(v,0,0xe12fff1e);p["payload_hex"]=v.hex();p["payload_sha256"]=t.sha(v)
        with self.assertRaisesRegex(t.Refusal,"indirect branch"):t._build(self.raw,s)
    def test_guard_instruction_extent_and_payload_size(self):
        for key,val in (("instruction_bytes",3),("instruction_bytes",1024),("payload_len",0),("payload_sha256","0"*64)):
            s=copy.deepcopy(self.spec);s["patches"][2][key]=val
            with self.subTest(key=key),self.assertRaises(t.Refusal):t._build(self.raw,s)
        s=copy.deepcopy(self.spec);p=s["patches"][1];v=bytes.fromhex(p["payload_hex"])+bytes(512)
        p.update(payload_len=len(v),payload_hex=v.hex(),payload_sha256=t.sha(v))
        with self.assertRaisesRegex(t.Refusal,"hash/size"):t._build(self.raw,s)
    def test_candidate_every_approved_span_and_payload_tamper(self):
        for off in (28,44,0x800,0x900,0xa00,0xb00,0x5200,0x5400,0x5600,0x5800,0x5390,0x5500,0x5f00,0x6200,0x181c,0x5000+8*32+24):
            v=bytearray(self.out);v[off]^=1
            with self.subTest(off=off),self.assertRaises(t.Refusal):t._verify(self.raw,bytes(v),self.spec)
    def test_owner_metadata_and_exidx_unchanged(self):
        self.assertEqual(self.out[0x1800:0x1820],self.raw[0x1800:0x1820])
        self.assertEqual(self.out[0x2000:0x3000],self.raw[0x2000:0x3000])
        d,s=self.repin(0x1810,struct.pack("<I",(0x880-0x1810)&0x7fffffff))
        with self.assertRaisesRegex(t.Refusal,"descending EXIDX"):t._build(d,s)
    def test_import_unchanged_and_refuses_wrong_got(self):
        d,s=self.repin(0x708,struct.pack("<I",0x3604))
        with self.assertRaisesRegex(t.Refusal,"relocation"):t._build(d,s)
    def test_combined_candidate_size_mismatch(self):
        for v in (self.out[:-1],self.out+b"\0"):
            with self.assertRaises(t.Refusal):t._verify(self.raw,v,self.spec)
    def test_fourth_transfer_must_link(self):
        spec=copy.deepcopy(self.spec);q=spec["patches"][3];q["entry_link"]=False
        q["entry_branch_sha256"]=t.sha(t.word(t.branch_word(q["entry"],q["slot_rva"])))
        with self.assertRaisesRegex(t.Refusal,"link policy"):t._build(self.raw,spec)
        v=bytearray(self.out);pack_word(v,0xb00,t.branch_word(0xb00,0x6800,False))
        with self.assertRaisesRegex(t.Refusal,"entry transfer"):t._verify(self.raw,v,self.spec)
    def test_self_contained_manifest_hash(self):
        # Production manifest is only loaded once all real guard recipes are available.
        if t.MANIFEST_SHA256.startswith("UNSET"):self.skipTest("pending all verified author recipes")
        m=t.manifest();p=t.authored_payloads(m)
        self.assertEqual(len(p),4);self.assertEqual([x[0]["name"] for x in p],["observer","death_gate","stale_guard","stationary_guard"])
        self.assertEqual(t.layout(b"",tuple(map(tuple,m["expected_phdr"])),m)[2],16785408)
    def test_public_cli_rejects_synthetic_without_output(self):
        if t.MANIFEST_SHA256.startswith("UNSET"):self.skipTest("pending all verified author recipes")
        with tempfile.TemporaryDirectory() as temp:
            p=pathlib.Path(temp)/"fake.so";p.write_bytes(self.raw);out=pathlib.Path(temp)/"new.so"
            r=subprocess.run([sys.executable,"-B",str(pathlib.Path(t.__file__)),"build",str(p),str(out)],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists());self.assertEqual(p.read_bytes(),self.raw)
if __name__=="__main__":unittest.main()
