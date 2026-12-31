'use strict';
// Authored source only. Builds an isolated in-memory ARM32 witness prototype,
// never reads/writes an APK, native vendor file or a live process.
function buildProducer(){
 const RX=0x1081000,RW=0x1085300,MAGIC=0x43465034;
 const OFF={MAGIC:0,FDS:4,LIFE0:8,LIFE1:12,STATE:16,SEQ:20,ACTOR:24,ACTIVE0:28,ACTIVE1:32,ROSTER:36,LEN:40,COUNT:44,VALID:48,KIND:52,INDEX:56,TARGET:60,X:64,Y:68,Z:72,CLASS:76,PUBSEQ:80,PUBKIND:84,PUBINDEX:88,PUBTARGET:92,PUBX:96,PUBY:100,PUBZ:104,TIMEVALID:108,PUBLIFE0:112,PUBLIFE1:116,PUBSENSOR:120,PUBFORMAT:124};
 const need=(x,m)=>{if(!x)throw Error(m)};
 const branch=(c,a,b)=>{let d=b-a-8;need(d%4===0&&d/4>=-0x800000&&d/4<=0x7fffff,"branch range");return ((c<<28)|0x0a000000|((d/4)&0xffffff))>>>0;};
 const immediate=v=>{v>>>=0;for(let i=0;i<16;i++){const n=i*2,k=((v<<n)|(v>>>(32-n)))>>>0;if(k<256)return (i<<8)|k;}throw Error("ARM literal immediate unavailable");};
 class A {constructor(base){this.base=base;this.items=[];this.labels={};this.lits=[];this.pc=base;}
   e(x,m){this.items.push({w:x>>>0,m});this.pc+=4;}
   label(n){need(this.labels[n]===undefined,"duplicate "+n);this.labels[n]=this.pc;}
   b(c,t){this.items.push({c,t,m:"b"});this.pc+=4;}
   l(d,n,off=0,byte=false){need(Math.abs(off)<=4095,"load off");this.e((byte?0xe5500000:0xe5100000)|(off>=0?0x800000:0)|(n<<16)|(d<<12)|Math.abs(off),"ldr");}
   h(d,n,off){need(off>=0&&off<256,"ldrh");this.e(0xe1d000b0|(n<<16)|(d<<12)|((off&0xf0)<<4)|(off&15),"ldrh");}
   s(d,n,off=0){need(Math.abs(off)<=4095,"store off");this.e(0xe5000000|(off>=0?0x800000:0)|(n<<16)|(d<<12)|Math.abs(off),"str");}
   mov(d,r){this.e(0xe1a00000|(d<<12)|r,"mov");}
   movi(d,v){this.e(0xe3a00000|(d<<12)|immediate(v),"movi");}
   add(d,r,v){this.e(0xe2800000|(r<<16)|(d<<12)|immediate(v),"addi");}
   sub(d,r,v){this.e(0xe2400000|(r<<16)|(d<<12)|immediate(v),"subi");}
   popRegisters(mask){this.e(0xe8bd0000|mask,"pop");}
   addR(d,n,r){this.e(0xe0800000|(n<<16)|(d<<12)|r,"add");}
   shift(d,r,k,n){this.e(0xe1a00000|(d<<12)|(n<<7)|(k<<5)|r,"shift");}
   ci(r,v){this.e(0xe3500000|(r<<16)|immediate(v),"cmpi");}
   cr(r,n){this.e(0xe1500000|(r<<16)|n,"cmpr");}
   pool(d,v,relative=false){const label="literal_"+this.lits.length;this.items.push({ld:d,label,m:"literal"});this.pc+=4;const at=this.pc;if(relative)this.addR(d,15,d);this.lits.push([label,relative?(v-(at+8))>>>0:v>>>0]);}
   vstr(s,n,off){need(off%4===0&&off>=0&&off<=1020,"vfp store off");this.e(0xed800a00|(n<<16)|((s>>1)<<12)|((s&1)<<22)|(off/4),"vstr");}
   finish(){const instructionBytes=this.pc-this.base;for(const [n,v]of this.lits){this.label(n);this.e(v,"word");}
      const w=this.items.map((q,i)=>{const pc=this.base+4*i;if(q.m==="b")return branch(q.c,pc,typeof q.t==="number"?q.t:this.labels[q.t]);if(q.m==="literal"){let d=this.labels[q.label]-pc-8;need(d>=0&&d<=4095,"literal range");return (0xe59f0000|(q.ld<<12)|d)>>>0;}return q.w;});
      const ar=new Uint8Array(w.length*4),d=new DataView(ar.buffer);w.forEach((x,i)=>d.setUint32(4*i,x,true));return {base:this.base,instructionBytes,hex:Array.from(ar).map(x=>x.toString(16).padStart(2,"0")).join(""),words:w,labels:this.labels};}
 }
 const mask=0x556f; // r0-r3,r5-r6,r8,r10,r12,lr = 10 regs
 function save(a){a.e(0xe92d0000|mask,"push");a.e(0xe10f3000,"mrs");a.e(0xe92d1008,"push flags and r12");}
 function restore(a){a.e(0xe8bd1008,"pop flags and r12");a.e(0xe128f003,"msr");a.e(0xe8bd0000|mask,"pop");}
 function config(a,owner,fail){a.pool(12,RW,true);a.l(0,12,OFF.MAGIC);a.pool(1,MAGIC);a.cr(0,1);a.b(1,fail);a.l(0,12,OFF.FDS);a.cr(0,owner);a.b(1,fail);a.ci(0,0);a.b(0,fail);a.l(0,12,OFF.LIFE0);a.ci(0,0);a.b(0,fail);a.l(1,12,OFF.LIFE1);a.ci(1,0);a.b(0,fail);}
 function active(a,owner,ignore,poison){config(a,owner,ignore);a.l(2,12,OFF.STATE);a.ci(2,1);a.b(1,ignore);a.l(2,12,OFF.ACTOR);a.cr(2,owner);a.b(1,poison);a.l(2,12,OFF.ACTIVE0);a.cr(2,0);a.b(1,poison);a.l(2,12,OFF.ACTIVE1);a.cr(2,1);a.b(1,poison);}
 function clearPub(a){a.movi(0,0);for(const o of[OFF.PUBSEQ,OFF.CLASS,OFF.PUBKIND,OFF.PUBINDEX,OFF.PUBTARGET,OFF.PUBX,OFF.PUBY,OFF.PUBZ,OFF.TIMEVALID,OFF.PUBLIFE0,OFF.PUBLIFE1,OFF.PUBSENSOR,OFF.PUBFORMAT])a.s(0,12,o);}
 function clearLatest(a){a.movi(0,0);for(const o of[OFF.VALID,OFF.TARGET,OFF.X,OFF.Y,OFF.Z])a.s(0,12,o);}
 function poison(a){a.movi(0,2);a.s(0,12,OFF.STATE);a.movi(0,0);a.s(0,12,OFF.VALID);a.s(0,12,OFF.PUBSEQ);a.s(0,12,OFF.CLASS);}
 const entry=new A(RX+0x800);save(entry);config(entry,4,"stock");entry.l(2,12,OFF.STATE);entry.ci(2,0);entry.b(1,"poison");
 entry.s(4,12,OFF.ACTOR);entry.s(0,12,OFF.ACTIVE0);entry.s(1,12,OFF.ACTIVE1);
 entry.l(2,12,OFF.SEQ);entry.add(2,2,1);entry.ci(2,0);entry.b(0,"poison");entry.s(2,12,OFF.SEQ);
 entry.l(2,4,0x14);entry.ci(2,0);entry.b(0,"poison");entry.l(1,2,0x0c);entry.ci(1,32);entry.b(8,"poison");entry.s(2,12,OFF.ROSTER);entry.s(1,12,OFF.LEN);
 clearPub(entry);clearLatest(entry);entry.s(0,12,OFF.COUNT);entry.movi(0,1);entry.s(0,12,OFF.STATE);entry.b(14,"stock");
 entry.label("poison");poison(entry);entry.label("stock");restore(entry);entry.movi(6,4);entry.b(14,0x9fd90c);
 const q=new A(RX+0xa00);save(q);q.mov(6,0);q.l(10,11,-28);active(q,10,"stock","poison");
 q.l(2,11,4);q.pool(1,0x9fd94c,true);q.cr(2,1);q.b(0,"bot");q.pool(1,0x9fd9cc,true);q.cr(2,1);q.b(1,"poison");q.movi(8,2);q.b(14,"kind");q.label("bot");q.movi(8,1);q.label("kind");
 q.l(5,11,-16);q.l(2,12,OFF.LEN);q.cr(5,2);q.b(2,"poison");q.l(2,12,OFF.COUNT);q.ci(2,64);q.b(2,"poison");q.add(2,2,1);q.s(2,12,OFF.COUNT);clearLatest(q);
 q.ci(6,0);q.b(0,"stock");q.ci(6,1);q.b(1,"poison");q.ci(9,0);q.b(0,"poison");q.s(8,12,OFF.KIND);q.s(5,12,OFF.INDEX);q.s(9,12,OFF.TARGET);q.vstr(20,12,OFF.X);q.vstr(16,12,OFF.Y);q.vstr(18,12,OFF.Z);
 for(const x of [OFF.X,OFF.Y,OFF.Z]){q.l(0,12,x);q.shift(0,0,0,1);q.shift(0,0,1,24);q.ci(0,255);q.b(0,"discard");}
 q.movi(0,1);q.s(0,12,OFF.VALID);q.b(14,"stock");q.label("discard");clearLatest(q);q.b(14,"stock");q.label("poison");poison(q);q.label("stock");restore(q);q.sub(13,11,0x38);q.b(14,0x9fdd50);
 const t=new A(RX+0xd00);
 const starts={};
 for(const [name,k]of[["none",0],["bot",1],["player",2]]){t.label(name);starts[name]=t.pc;save(t);t.movi(6,k);t.b(14,"common");}
 t.label("common");active(t,4,"stock","poison");clearPub(t);
 t.l(0,4,0x14);t.l(1,12,OFF.ROSTER);t.cr(0,1);t.b(1,"invalid");t.ci(0,0);t.b(0,"invalid");t.l(2,0,0x0c);t.l(1,12,OFF.LEN);t.cr(2,1);t.b(1,"invalid");
 t.ci(6,0);t.b(1,"positive");t.cr(5,0);t.b(1,"invalid");t.l(2,13,8);t.cr(2,1);t.b(1,"invalid");t.cr(7,1);t.b(1,"invalid");t.ci(1,0);t.b(1,"normal_nonempty");t.l(0,12,OFF.COUNT);t.ci(0,0);t.b(1,"invalid");t.movi(0,1);t.b(14,"finish");
 t.label("normal_nonempty");t.movi(0,2);t.b(14,"finish");
 t.label("positive");t.cr(7,1);t.b(2,"invalid");t.l(0,12,OFF.VALID);t.ci(0,1);t.b(1,"invalid");t.l(0,12,OFF.KIND);t.cr(0,6);t.b(1,"invalid");t.l(0,12,OFF.INDEX);t.cr(0,7);t.b(1,"invalid");
 t.l(0,4,0x0c);t.ci(0,0);t.b(0,"invalid");t.l(1,12,OFF.TARGET);t.cr(0,1);t.b(1,"invalid");
 t.h(2,4,0x1c);t.ci(6,1);t.b(1,"playerFlags");t.ci(2,1);t.b(1,"invalid");t.b(14,"copy");t.label("playerFlags");t.ci(2,0x100);t.b(1,"invalid");
 t.label("copy");t.s(0,12,OFF.PUBTARGET);for(const [src,dst]of[[OFF.X,OFF.PUBX],[OFF.Y,OFF.PUBY],[OFF.Z,OFF.PUBZ]]){t.l(1,12,src);t.s(1,12,dst);} t.movi(0,3);t.b(14,"finish");
 t.label("invalid");t.movi(0,4);
 t.label("finish");t.s(0,12,OFF.CLASS);t.l(0,12,OFF.ACTIVE0);t.s(0,12,OFF.PUBLIFE0);t.l(0,12,OFF.ACTIVE1);t.s(0,12,OFF.PUBLIFE1);t.s(4,12,OFF.PUBSENSOR);t.movi(0,1);t.s(0,12,OFF.PUBFORMAT);t.s(6,12,OFF.PUBKIND);t.s(7,12,OFF.PUBINDEX);t.movi(0,0);t.s(0,12,OFF.STATE);t.s(0,12,OFF.VALID);t.l(0,12,OFF.SEQ);t.s(0,12,OFF.PUBSEQ);t.b(14,"stock");
 t.label("poison");poison(t);t.label("stock");restore(t);t.popRegisters(0x8bf0);
 const blocks=[entry.finish(),q.finish(),t.finish()];
 need(blocks[0].hex.length/2<=0x200&&blocks[1].hex.length/2<=0x300&&blocks[2].hex.length/2<=0x300,"prototype capacity");
 const sites=[[0x9fd908,blocks[0].base],[0x9fdd4c,blocks[1].base],[0x9fda34,starts.none],[0x9fda70,starts.bot],[0x9fda84,starts.player]].map(([site,target])=>({site,target,word:branch(14,site,target)}));
 return {blocks,sites,OFF,RX,RW,MAGIC,scope:"host-only witness prototype; no actual patch or policy integration"};
}

const crypto=require('node:crypto');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function verifyIdentity(g, m){
 if(g.RW!==m.rw||g.RX!==m.rx||m.rw_length!==128||g.blocks.length!==3||g.sites.length!==5)throw Error('wrong prototype layout');
 if(JSON.stringify(g.OFF)!==JSON.stringify(m.private_offsets))throw Error('private ABI offset mismatch');
 for(let i=0;i<g.blocks.length;i++){
    const b=g.blocks[i],x=m.blocks[i],raw=Buffer.from(b.hex,'hex');
    if(b.base!==x.base||raw.length!==x.bytes||b.instructionBytes!==x.instruction_bytes||sha(raw)!==x.sha256)throw Error('authored block changed');
    if(b.base<(m.rx+0x800)||b.base+raw.length>m.rx+0x1000||b.instructionBytes%4||b.instructionBytes>raw.length)throw Error('prototype placement');
    for(const [rva,n]of m.existing_phase2_slots)if(b.base<rva+n&&b.base+raw.length>rva)throw Error('would overlap existing phase2 slot');
    for(let j=0;j<i;j++)if(b.base<g.blocks[j].base+g.blocks[j].hex.length/2&&b.base+raw.length>g.blocks[j].base)throw Error('prototype block overlaps');
 }
 if(m.rw<=m.existing_phase2_rw_flag+3&&m.rw+m.rw_length>m.existing_phase2_rw_flag)throw Error('private memory overlap');
 if(m.rw<0x1085000||m.rw+m.rw_length>0x1086000)throw Error('private shape exceeds reserved hypothetical RW page');
 for(let i=0;i<g.sites.length;i++){
    const s=g.sites[i],q=m.sites[i],buf=Buffer.alloc(4);buf.writeUInt32LE(s.word);
    if(s.site!==q.site||s.target!==q.target||sha(buf)!==q.candidate_branch_sha256)throw Error('candidate site branch changed');
 }
 return g;
}
if(require.main===module){
 const manifest=require('./producer-manifest.json'),g=verifyIdentity(buildProducer(),manifest);
 console.log(JSON.stringify({scope:g.scope,generatedAuthoredBlocks:manifest.blocks,siteAnchors:manifest.sites,neverWritesGame:true},null,2));
}
module.exports={buildProducer,verifyIdentity};
