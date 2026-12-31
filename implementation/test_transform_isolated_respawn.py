"""Synthetic layout and tamper tests for isolated-respawn host adapter.
The small ELF-shaped fixture and dummy authored bodies are not game instructions.
"""
import copy,json,struct
import transform_isolated_respawn as a
def fixture():
    raw=bytearray(0x2800);raw[:7]=b"\x7fELF\x01\x01\x01"
    struct.pack_into("<HHIIIIIHHHHHH",raw,16,3,40,1,0,52,0,0,52,32,3,40,0,0)
    ph=((6,52,52,52,96,96,4,4),(1,0,0,0,0x1000,0x1000,5,4096),(1,0x1000,0x2000,0x2000,0x1000,0x1000,6,4096))
    for i,p in enumerate(ph):struct.pack_into("<8I",raw,52+i*32,*p)
    rx=0x4000
    pairs=((0x200,0x400,0xa40,0x20),(0x204,0x500,0xa60,0x1a0))
    rows=[]
    for i,(site,target,o,cap) in enumerate(pairs):
        op=a.branch(site,target,True);raw[site:site+4]=op
        new=a.branch(site,rx+o,True)
        if i==0:
            b=a.word(0xe320f000)*2+a.branch(rx+o+8,rx+0xa60+8,False)
            edges=[[14,False,rx+0xa60+8]]
        else:
            b=a.word(0xe320f000)*2+a.word(0xe12fff1e)+a.branch(rx+o+12,0x400,False)+a.branch(rx+o+16,0x500,False)
            edges=[[14,False,0x400],[14,False,0x500]]
        rows.append(dict(name=("respawn_gr","respawn_bl")[i],entry=site,entry_link=True,slot_offset=o,slot_rva=rx+o,capacity=cap,
            entry_original_sha256=a.sha(op),entry_branch_sha256=a.sha(new),payload_hex=b.hex(),payload_len=len(b),payload_sha256=a.sha(b),
            instruction_bytes=len(b),external_branches=edges))
    return bytes(raw),rx,pairs,rows
def change(raw,addr,buf):
    b=bytearray(raw);b[addr:addr+len(buf)]=buf;return bytes(b)
def run():
    raw,rx,pairs,rows=fixture();h,ph=a.headers(raw)
    def check_rows(rr,base=raw,ps=pairs):return a.rows_checked(base,ph,rr,rx,ps)
    selected=check_rows(rows)
    c=a.build_image(raw,h,ph,selected,rx)
    receipt=a.verify_image(raw,c,h,ph,selected,rx)
    if receipt["linked_entry_count"]!=2 or receipt["new_loads"]!=1 or receipt["new_writable_map_added"]:raise AssertionError("layout")
    if c!=a.build_image(raw,h,ph,selected,rx):raise AssertionError("nondeterminism")
    checks=[]
    def rejected(name,fn):
        try:fn()
        except a.Refusal as ex:checks.append({"test":name,"reason":str(ex)})
        else:raise AssertionError("malformation accepted: "+name)
    def mutate(i,field,value):
        r=copy.deepcopy(rows);r[i][field]=value;return r
    rejected("half guard",lambda:check_rows(rows[:1]))
    rejected("diagnostic stacking",lambda:check_rows(rows+[rows[0]]))
    rejected("wrong entry link",lambda:check_rows(mutate(0,"entry_link",False)))
    rejected("wrong original word",lambda:check_rows(rows,change(raw,0x200,a.branch(0x200,0x400,False))))
    rejected("wrong transfer digest",lambda:check_rows(mutate(0,"entry_branch_sha256","0"*64)))
    rejected("declared capacity differs",lambda:check_rows(mutate(0,"capacity",0x100)))
    rejected("new payload digest",lambda:check_rows(mutate(1,"payload_sha256","0"*64)))
    rejected("wrong external list",lambda:check_rows(mutate(1,"external_branches",[])))
    r=copy.deepcopy(rows);b=bytes.fromhex(r[1]["payload_hex"]);b=change(b,8,a.word(0xe320f000));r[1]["payload_hex"]=b.hex();r[1]["payload_sha256"]=a.sha(b)
    rejected("missing BX LR even with matching recomputed digest",lambda:check_rows(r))
    r=copy.deepcopy(rows);b=bytes.fromhex(r[0]["payload_hex"]);b=change(b,8,a.branch(rx+0xa48,rx+0xa60+0x100,False));r[0]["payload_hex"]=b.hex();r[0]["payload_sha256"]=a.sha(b);r[0]["external_branches"]=[[14,False,rx+0xa60+0x100]]
    rejected("cross transfer into unreviewed slot offset",lambda:check_rows(r))
    rejected("wrong new RX location",lambda:a.layout(raw,h,ph,rx+4096))
    badph=ph[:2]+((1,0x1000,0,0,0x1000,0x1000,6,4096),)
    rejected("old load overlap",lambda:a.layout(raw,h,badph,rx))
    rejected("PHDR table location mismatch",lambda:a.layout(raw,h[:3]+(56,)+h[4:],ph,rx))
    def verify(b):return a.verify_image(raw,b,h,ph,selected,rx)
    fo=receipt["new_rx_offset"]
    for name,addr,data in [
        ("unexpected original byte",0x700,b"\1"),
        ("old program-header table mutation",56,a.word(4)),
        ("header PHDR offset",28,a.word(fo+4)),
        ("header PHDR count",44,b"\3\0"),
        ("new load permission",fo+3*32+24,a.word(7)),
        ("linked entry changed to nonlinked",0x200,a.branch(0x200,rx+0xa40,False)),
        ("alignment padding",len(raw),b"\1"),
        ("new page prelude padding",fo+0x200,b"\1"),
        ("payload mutation",fo+0xa40,b"\xff"),
        ("between slots padding",fo+0xa40+12,b"\1"),
        ("new page trailing padding",len(c)-1,b"\1"),
    ]:
        rejected(name,lambda addr=addr,data=data:verify(change(c,addr,data)))
    rejected("extra candidate byte",lambda:verify(c+b"\0"))
    rejected("truncated candidate",lambda:verify(c[:-1]))
    rejected("synthetic input cannot enter public exact constructor",lambda:a.host_candidate_image(raw,b"{}",b"{}"))
    return {"positive_fixture_image_count":1,"deterministic_rebuild":True,"negative_fixture_controls":len(checks),
            "negative_cases":checks,"actual_game_execution":False,"deployment_admitted":False}
if __name__=="__main__":print(json.dumps(run(),indent=2,sort_keys=True))
