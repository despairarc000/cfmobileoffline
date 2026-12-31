#!/usr/bin/env python3
"""Generate only the authored branch-only A32 debug gameplay guard (no APK/ELF writes).
Exact placement is a contract with the separately verified debug extension transformer.
Never load or execute native game code here.
"""
import hashlib
import struct
import json

BASE, SITE, STOCK, RELOAD = 0x1081600,0xd19130,0xd19134,0xd19038
EXPECTED_PAYLOAD = 'ca58dafba70a4011753997a49b5efc805612026e7bae45639f2a36d9dc797593'
EXPECTED_OLD_WORD_HASH = '6c5dfa9033baa3c0bff862233b209d46c490162ecc23c49ace94076a1ed31ba1'
EXPECTED_NEW_WORD_HASH = 'ce569fdad0cb5100b843458eea7ca19fc5b5592554db8c2994063b7f5b3b5094'
# Complete authored sequence: preserve caller registers/flags; then validate stored
# sight, state 1, health-owner pairing and both initialized manager singleton
# chains. Branch only to the original reload or original selector continuation.
# No BL, no new data allocations or writes to game fields. The sole writes are
# balanced stack pushes/pops below the original SP.
PROGRAM = [
    ["push",[16431]],
    ["mrs",[3]],
    ["push",[4104]],
    ["ldr",[5,4,76]],
    ["cmpi",[5,0]],
    ["b",[0,"stock"]],
    ["ldrh",[0,5,28]],
    ["cmpi",[0,0]],
    ["b",[1,"stock"]],
    ["ldr",[0,4,44]],
    ["cmpi",[0,1]],
    ["b",[1,"stock"]],
    ["ldr",[0,4,80]],
    ["cmpi",[0,0]],
    ["b",[0,"stock"]],
    ["ldr",[1,0,12]],
    ["cmpi",[1,1]],
    ["b",[11,"stock"]],
    ["ldrb",[1,0,16]],
    ["cmpi",[1,0]],
    ["b",[1,"stock"]],
    ["ldr",[1,0,48]],
    ["cmpr",[1,5]],
    ["b",[1,"stock"]],
    ["ldr",[0,0,32]],
    ["cmpi",[0,0]],
    ["b",[0,"stock"]],
    ["literal-load",[1,"td_init"]],
    ["label",["td_init_add"]],
    ["addpc",[1]],
    ["ldrb",[1,1,0]],
    ["cmpi",[1,1]],
    ["b",[1,"stock"]],
    ["literal-load",[1,"td_singleton"]],
    ["label",["td_singleton_add"]],
    ["addpc",[1]],
    ["ldr",[1,1,0]],
    ["cmpi",[1,0]],
    ["b",[0,"stock"]],
    ["ldr",[1,1,0]],
    ["cmpi",[1,0]],
    ["b",[0,"stock"]],
    ["ldr",[1,1,92]],
    ["cmpi",[1,0]],
    ["b",[0,"stock"]],
    ["ldr",[1,1,0]],
    ["cmpi",[1,0]],
    ["b",[0,"stock"]],
    ["cmpr",[0,1]],
    ["b",[1,"stock"]],
    ["ldrb",[1,0,164]],
    ["cmpi",[1,0]],
    ["b",[1,"stock"]],
    ["ldrb",[1,0,187]],
    ["cmpi",[1,0]],
    ["b",[1,"stock"]],
    ["ldrb",[1,0,185]],
    ["cmpi",[1,0]],
    ["b",[1,"stock"]],
    ["literal-load",[1,"stt_init"]],
    ["label",["stt_init_add"]],
    ["addpc",[1]],
    ["ldrb",[1,1,0]],
    ["cmpi",[1,1]],
    ["b",[1,"stock"]],
    ["literal-load",[1,"stt_singleton"]],
    ["label",["stt_singleton_add"]],
    ["addpc",[1]],
    ["ldr",[1,1,0]],
    ["cmpi",[1,0]],
    ["b",[0,"stock"]],
    ["ldr",[1,1,0]],
    ["cmpi",[1,0]],
    ["b",[0,"stock"]],
    ["ldr",[1,1,92]],
    ["cmpi",[1,0]],
    ["b",[0,"stock"]],
    ["ldr",[1,1,0]],
    ["cmpi",[1,0]],
    ["b",[0,"stock"]],
    ["ldrb",[0,1,12]],
    ["cmpi",[0,0]],
    ["b",[1,"stock"]],
    ["ldr",[0,1,16]],
    ["cmpi",[0,1]],
    ["b",[1,"stock"]],
    ["label",["suppress"]],
    ["pop",[4104]],
    ["msr",[3]],
    ["pop",[16431]],
    ["b",[14,13733944]],
    ["label",["stock"]],
    ["pop",[4104]],
    ["msr",[3]],
    ["pop",[16431]],
    ["ldr",[5,4,76]],
    ["b",[14,13734196]],
    ["label",["td_init"]],
    ["word",["td_init",16782592]],
    ["label",["td_singleton"]],
    ["word",["td_singleton",16714236]],
    ["label",["stt_init"]],
    ["word",["stt_init",16784946]],
    ["label",["stt_singleton"]],
    ["word",["stt_singleton",16719976]],
]


def branch_word(cond,pc,target):
    delta=target-pc-8
    if delta%4 or not -0x800000<=delta//4<=0x7fffff:
        raise ValueError('out of range ARM branch')
    return (cond<<28)|0x0a000000|((delta//4)&0xffffff)


def generate():
    labels={}
    pc=BASE
    for mnemonic,args in PROGRAM:
        if mnemonic=='label':
            if args[0] in labels: raise ValueError('duplicate label')
            labels[args[0]]=pc
        else: pc+=4
    pc=BASE
    words=[]
    for mnemonic,args in PROGRAM:
        if mnemonic=='label': continue
        elif mnemonic=='push': w=0xe92d0000|args[0]
        elif mnemonic=='pop': w=0xe8bd0000|args[0]
        elif mnemonic=='mrs': w=0xe10f0000|(args[0]<<12)
        elif mnemonic=='msr': w=0xe128f000|args[0]
        elif mnemonic in ('ldr','ldrb','ldrh'):
            d,n,off=args
            if mnemonic=='ldrh':
                if not 0<=off<=255: raise ValueError('halfword offset')
                w=0xe1d000b0|(n<<16)|(d<<12)|((off&0xf0)<<4)|(off&15)
            else:
                if not 0<=off<=4095: raise ValueError('load offset')
                w=(0xe5900000 if mnemonic=='ldr' else 0xe5d00000)|(n<<16)|(d<<12)|off
        elif mnemonic=='cmpi':
            r,n=args
            if not 0<=n<=255: raise ValueError('cmp immediate')
            w=0xe3500000|(r<<16)|n
        elif mnemonic=='cmpr':
            r,n=args;w=0xe1500000|(r<<16)|n
        elif mnemonic=='b':
            cond,target=args
            w=branch_word(cond,pc,labels[target] if isinstance(target,str) else target)
        elif mnemonic=='literal-load':
            r,label=args
            off=labels[label]-pc-8
            if not 0<=off<=4095: raise ValueError('literal offset')
            w=0xe59f0000|(r<<12)|off
        elif mnemonic=='addpc':
            r=args[0];w=0xe08f0000|(r<<12)|r
        elif mnemonic=='word':
            label,target=args;w=(target-(labels[label+'_add']+8))&0xffffffff
        else: raise ValueError('unexpected authored instruction')
        words.append(w)
        pc+=4
    payload=struct.pack('<'+'I'*len(words),*words)
    site=branch_word(14,SITE,BASE)
    sha=lambda b: hashlib.sha256(b).hexdigest()
    if len(payload)!=380 or sha(payload)!=EXPECTED_PAYLOAD or sha(struct.pack('<I',site))!=EXPECTED_NEW_WORD_HASH:
        raise ValueError('authored guard identity changed')
    return {'base':BASE,'instruction_bytes':364,'hex':payload.hex(),'words':words,
            'siteWord':site,'expected_original_word_sha256':EXPECTED_OLD_WORD_HASH,
            'candidate_site_word_sha256':EXPECTED_NEW_WORD_HASH,'payload_sha256':EXPECTED_PAYLOAD,
            'external_direct_branches':[[0x1081754,RELOAD,'AL',False],[0x1081768,STOCK,'AL',False]],
            'labels':labels}


if __name__=='__main__':
    print(json.dumps(generate(),indent=2))
