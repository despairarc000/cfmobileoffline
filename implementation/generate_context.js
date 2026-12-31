"use strict";
// Original authored hypothetical witness. No executable image writer, no game actions.
function buildContext(){const RX=0x1089000,RW=0x1085500,MAGIC=0x43465331;
const O={MAGIC:0,BOOT:4,TD:8,GR:12,HP:16,FDS:20,ROUND:24,BIRTH:28,SEEN_BOOT:32,POISON:36,SCENE_SEQ:40,EVENT_KIND:44,EVENT_A:48,EVENT_B:52,ACTIVE_RAW:56,ACTIVE_OBSERVED:60,ACTIVE_EVENT:64,GLOBAL_FRAME_VALID:68,GLOBAL_FRAME:72,RECEIPT_SEQ:76,TD_VALID:80,TD_FRAME:84,TD_SCENE_SEQ:88,TD_RECEIPT:92,GR_VALID:96,GR_FRAME:100,GR_SCENE_SEQ:104,GR_RECEIPT:108,GR_ROUND:112,GR_BIRTH:116,SCENE_READY:120,ORIGIN_TIME_VALID:124,MODE_VALID:128,TD_WITNESS:132,GR_WITNESS:136,GR_HP_WITNESS:140,GR_FDS_WITNESS:144,CFG_TD:148,CFG_GR:152,CFG_HP:156,CFG_FDS:160,CFG_ROUND:164,CFG_BIRTH:168};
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

const a=new A(RX),mask=0x5fff,sites=[];
const hooks=[["loaded",0x429428,1,"event","push4c70"],["unloaded",0x429518,2,"event","push4830"],["active",0x429600,3,"event","push4c70"],["td_frame",0x4fa274,4,"frame","movw"],["gr_frame",0xd187fc,5,"frame","movw"]];
function save(){a.e(0xe92d0000|mask,"push");a.e(0xe10f3000,"mrs");a.e(0xe92d1008,"push flag pair");}
function restore(){a.e(0xe8bd1008,"pop flag pair");a.e(0xe128f003,"msr");a.e(0xe8bd0000|mask,"pop");}
function orig(r,d){a.l(d,13,8+4*r);}
function set(o,v){a.movi(0,v);a.s(0,12,o);}
function zero(list){a.movi(0,0);for(const o of list)a.s(0,12,o);}
function increment(o,d=0){a.l(d,12,o);a.add(d,d,1);a.ci(d,0);a.b(0,"poison");a.s(d,12,o);}
function invalidateFrames(){zero([O.TD_VALID,O.TD_FRAME,O.TD_SCENE_SEQ,O.TD_RECEIPT,O.GR_VALID,O.GR_FRAME,O.GR_SCENE_SEQ,O.GR_RECEIPT,O.GR_ROUND,O.GR_BIRTH,O.TD_WITNESS,O.GR_WITNESS,O.GR_HP_WITNESS,O.GR_FDS_WITNESS,O.SCENE_READY,O.ORIGIN_TIME_VALID,O.MODE_VALID]);}
for(let i=0;i<hooks.length;i++){
 const[n,site,kind,op]=hooks[i];a.label(n);sites.push({site,target:a.pc,word:branch(14,site,a.pc),name:n});save();a.movi(10,i);a.movi(8,kind);a.b(14,op);
}
function config(){
 a.pool(12,RW,true);a.l(0,12,O.MAGIC);a.pool(1,MAGIC);a.cr(0,1);a.b(1,"exit");
 a.l(0,12,O.POISON);a.ci(0,0);a.b(1,"exit");
 a.l(0,12,O.BOOT);a.l(1,12,O.SEEN_BOOT);a.ci(1,0);a.b(1,"bootExisting");a.ci(0,0);a.b(0,"exit");a.s(0,12,O.SEEN_BOOT);
 const cfg=[[O.TD,O.CFG_TD],[O.GR,O.CFG_GR],[O.HP,O.CFG_HP],[O.FDS,O.CFG_FDS],[O.ROUND,O.CFG_ROUND],[O.BIRTH,O.CFG_BIRTH]];
 for(const[x,y]of cfg){a.l(0,12,x);a.s(0,12,y);}a.b(14,"bootChecked");
 a.label("bootExisting");a.cr(0,1);a.b(1,"poison");for(const[x,y]of cfg){a.l(0,12,x);a.l(1,12,y);a.cr(0,1);a.b(1,"poison");}a.label("bootChecked");
}
a.label("event");a.b(14,"common");a.label("frame");a.b(14,"common");a.label("common");config();a.ci(8,3);a.b(8,"recordFrame");
 // Scene event generations conservatively invalidate any prior frame witness.
 increment(O.SCENE_SEQ);invalidateFrames();orig(0,4);orig(1,5);a.s(8,12,O.EVENT_KIND);a.s(4,12,O.EVENT_A);a.ci(8,2);a.b(1,"withB");a.movi(5,0);a.label("withB");a.s(5,12,O.EVENT_B);
 a.ci(8,3);a.b(0,"changed");a.ci(8,2);a.b(1,"exit");a.l(0,12,O.ACTIVE_RAW);a.cr(0,4);a.b(1,"exit");zero([O.ACTIVE_RAW,O.ACTIVE_OBSERVED,O.ACTIVE_EVENT]);a.b(14,"exit");
 a.label("changed");a.s(5,12,O.ACTIVE_RAW);a.ci(5,0);a.b(0,"unknownActive");a.cr(4,5);a.b(0,"unknownActive");set(O.ACTIVE_OBSERVED,1);a.l(0,12,O.SCENE_SEQ);a.s(0,12,O.ACTIVE_EVENT);a.b(14,"exit");a.label("unknownActive");zero([O.ACTIVE_OBSERVED,O.ACTIVE_EVENT]);a.b(14,"exit");
 a.label("recordFrame");
 a.l(0,12,O.ACTIVE_OBSERVED);a.ci(0,1);a.b(1,"exit");a.l(0,12,O.SCENE_SEQ);a.ci(0,0);a.b(0,"exit");a.l(9,12,O.TD);a.ci(9,0);a.b(0,"exit");
 a.ci(8,4);a.b(1,"grOwner");orig(8,6);a.cr(6,9);a.b(1,"exit");a.b(14,"mode");
 a.label("grOwner");orig(4,6);a.l(0,12,O.GR);a.ci(0,0);a.b(0,"exit");a.cr(0,6);a.b(1,"exit");
 // Validate only original observed selected actor caches; not scene membership or generation proof.
 a.l(4,6,0x50);a.l(0,12,O.HP);a.ci(0,0);a.b(0,"unknownFrame");a.cr(4,0);a.b(1,"unknownFrame");a.l(5,6,0x4c);a.l(0,12,O.FDS);a.ci(0,0);a.b(0,"unknownFrame");a.cr(5,0);a.b(1,"unknownFrame");
 // HP/FDS cached pointers are raw identity witnesses, never dereferenced by this observer.
 a.l(0,12,O.ROUND);a.ci(0,0);a.b(0,"unknownFrame");a.l(0,12,O.BIRTH);a.ci(0,0);a.b(0,"unknownFrame");
 a.label("mode");
 a.pool(0,0x1001500,true);a.l(0,0,0,true);a.ci(0,1);a.b(1,"unknownFrame");
 a.pool(0,0xff09fc,true);for(const off of[0,0,0x5c,0]){a.l(0,0,off);a.ci(0,0);a.b(0,"unknownFrame");}a.cr(0,9);a.b(1,"unknownFrame");
 a.l(0,9,0xa4,true);a.ci(0,0);a.b(1,"unknownFrame");a.l(0,9,0xbb,true);a.ci(0,0);a.b(1,"unknownFrame");a.l(0,9,0xb9,true);a.ci(0,0);a.b(1,"unknownFrame");
 a.pool(0,0x1001e32,true);a.l(0,0,0,true);a.ci(0,1);a.b(1,"unknownFrame");
 a.pool(0,0xff2068,true);for(const off of[0,0,0x5c,0]){a.l(0,0,off);a.ci(0,0);a.b(0,"unknownFrame");}
 a.l(1,0,0xc,true);a.ci(1,0);a.b(1,"unknownFrame");a.l(1,0,0x10);a.ci(1,1);a.b(1,"unknownFrame");
 orig(0,7);a.ci(7,0);a.b(4,"poison"); // signed frame count cannot wrap silently
 a.l(0,12,O.GLOBAL_FRAME_VALID);a.ci(0,0);a.b(0,"newFrame");a.l(0,12,O.GLOBAL_FRAME);a.cr(7,0);a.b(3,"poison");a.label("newFrame");increment(O.RECEIPT_SEQ,11);a.s(7,12,O.GLOBAL_FRAME);set(O.GLOBAL_FRAME_VALID,1);set(O.MODE_VALID,1);
 a.l(1,12,O.SCENE_SEQ);a.ci(8,4);a.b(1,"grRecord");a.s(7,12,O.TD_FRAME);a.s(1,12,O.TD_SCENE_SEQ);a.s(11,12,O.TD_RECEIPT);a.s(9,12,O.TD_WITNESS);set(O.TD_VALID,1);a.b(14,"exit");
 a.label("grRecord");a.s(7,12,O.GR_FRAME);a.s(1,12,O.GR_SCENE_SEQ);a.s(11,12,O.GR_RECEIPT);a.s(6,12,O.GR_WITNESS);a.s(4,12,O.GR_HP_WITNESS);a.s(5,12,O.GR_FDS_WITNESS);a.l(0,12,O.ROUND);a.s(0,12,O.GR_ROUND);a.l(0,12,O.BIRTH);a.s(0,12,O.GR_BIRTH);set(O.GR_VALID,1);a.b(14,"exit");
 a.label("unknownFrame");invalidateFrames();a.b(14,"exit");
 a.label("poison");set(O.POISON,1);invalidateFrames();zero([O.ACTIVE_OBSERVED,O.ACTIVE_EVENT,O.GLOBAL_FRAME_VALID]);
 a.label("exit");for(let i=0;i<hooks.length;i++){a.ci(10,i);a.b(0,"replay_"+i);}a.b(14,"replay_0");
 for(let i=0;i<hooks.length;i++){const[n,site,kind,op,replay]=hooks[i];a.label("replay_"+i);restore();if(replay.startsWith("push"))a.e(0xe92d0000|parseInt(replay.slice(4),16),"stock prologue");
 else if(replay==="movw"){/* replay MOVW r1,#0x6667 from exact stock semantics */a.e(0xe3061667,"stock MOVW");}else throw Error("unknown displacement");a.b(14,site+4);}
 const block=a.finish();need(block.hex.length/2<=0x1000,"context block exceeds one RX page");return{block,sites,O,RX,RW,MAGIC};
}
module.exports={buildContext};
