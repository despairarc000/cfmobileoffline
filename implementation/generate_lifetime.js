'use strict';
// Authored inert source. Generate a hypothetical private native witness block only;
// no original game file/process modification, no actor arming, no APK.
function buildLifetime(){
const RX=0x1087000,RW=0x1085400,MAGIC=0x43464c31;
const O={MAGIC:0,TD:4,SCENE:8,BOOT:12,SELECT_SIDE:16,SELECT_SLOT:20,RSTATE:24,ROUND:28,BIRTHSEQ:32,MANAGER:36,ASCENE:40,ABOOT:44,BSTATE:48,ORIGIN:52,PSIDE:56,PSLOT:60,PROSTER:64,PGO:68,PHP:72,PGR:76,PCALL:80,CSTATE:84,CBIRTH:88,CROUND:92,CSIDE:96,CSLOT:100,CROSTER:104,CGO:108,CHP:112,CGR:116,CFDS:120,CSCOPE:124,PREV_BIRTH:128,PREV_STATE:132,PUB_ROUND:136,PUB_BIRTH:140,LIVE_READY:144,REMOVAL_CONFIRMED:148,ORIGIN_TIME_VALID:152,PUB_CLASS:156,DEATH_COUNT:160,RETIRE_COUNT:164,ROUND_CALL:168,ASIDE:172,ASLOT:176,R_ITER:180,R_FP:184,R_ORIGIN:188,R_OPEN:192,R_ENTRY_SP:196,R_ARG_ITEM:200,R_ARG_ROSTER:204,R_SIDE:208,R_RETURN:212,R_BIND_SP:216,G_STAGE:220,G_SP:224,G_RETURN:228,H_STAGE:232,H_SP:236,H_RETURN:240,START_BIRTH:244,START_ACK:248};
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
   pool(d,v,relative=false){const start=this.pc;this.e(0xe59f0000|(d<<12),"inline literal load");this.b(14,start+12);this.e(relative?(v-(start+20))>>>0:v>>>0,"inline literal data");if(relative)this.addR(d,15,d);}
   vstr(s,n,off){need(off%4===0&&off>=0&&off<=1020,"vfp store off");this.e(0xed800a00|(n<<16)|((s>>1)<<12)|((s&1)<<22)|(off/4),"vstr");}
   finish(){const instructionBytes=this.pc-this.base;for(const [n,v]of this.lits){this.label(n);this.e(v,"word");}
      const w=this.items.map((q,i)=>{const pc=this.base+4*i;if(q.m==="b")return branch(q.c,pc,typeof q.t==="number"?q.t:this.labels[q.t]);if(q.m==="literal"){let d=this.labels[q.label]-pc-8;need(d>=0&&d<=4095,"literal range");return (0xe59f0000|(q.ld<<12)|d)>>>0;}return q.w;});
      const ar=new Uint8Array(w.length*4),d=new DataView(ar.buffer);w.forEach((x,i)=>d.setUint32(4*i,x,true));return {base:this.base,instructionBytes,hex:Array.from(ar).map(x=>x.toString(16).padStart(2,"0")).join(""),words:w,labels:this.labels};}
 }

const a=new A(RX),mask=0x5fff,sites=[];
const hooks=[
["round_enter",0x4f9b68,0,"roundEnter","push4ff0"],["round_exit",0x4fa1d8,0,"roundExit","pop8ff0"],
["gr_entry",0x4fafe0,1,"bindEnter","push4bf0"],["bl_entry",0x4fb298,2,"bindEnter","push4bf0"],
["gr_hp",0x4fb0a4,1,"healthStore","ldr1_5"],["bl_hp",0x4fb35c,2,"healthStore","ldr1_5"],
["gr_controller",0x4fb20c,1,"controllerStore","mov1zero"],["bl_controller",0x4fb4c4,2,"controllerStore","mov1zero"],
["gr_exit",0x4fb258,1,"bindExit","pop8bf0"],["bl_exit",0x4fb510,2,"bindExit","pop8bf0"],
["death_latch",0x77dfa4,0,"death","cmp5zero"],["destroy_request_return",0x59e624,0,"retire","ldr0_6"],
["gr_origin",0x59e69c,1,"replacementOrigin","ldr5_5td"],["bl_origin",0x59e738,2,"replacementOrigin","ldr5_5td"],
["gr_manager_enter",0x4fb550,1,"replacementEnter","push4ff0"],["bl_manager_enter",0x4fb774,2,"replacementEnter","push4ff0"],
["gr_manager_exit",0x4fb75c,1,"replacementExit","pop8ff0"],["bl_manager_exit",0x4fb980,2,"replacementExit","pop8ff0"],
["gr_start_enter",0xd17f88,1,"start","push4ff0"],["hp_start_enter",0x77dcf0,2,"start","push4830"],
["gr_start_root",0xd18050,1,"start","mov5_0"],["hp_start_root",0x77de78,2,"start","mov5_0"],
["gr_start_exit",0xd18590,1,"start","pop8ff0"],["hp_start_exit",0x77ded4,2,"start","pop8830"]];
function save(){a.e(0xe92d0000|mask,"push");a.e(0xe10f3000,"mrs");a.e(0xe92d1008,"push flag pair");}
function restore(){a.e(0xe8bd1008,"pop flag pair");a.e(0xe128f003,"msr");a.e(0xe8bd0000|mask,"pop");}
function orig(r,d){a.l(d,13,8+4*r);}
function incomingLR(d){a.l(d,13,60);}
for(let i=0;i<hooks.length;i++){
 const[n,site,side,op]=hooks[i];a.label(n);sites.push({site,target:a.pc,word:branch(14,site,a.pc),name:n});save();a.movi(10,i);a.movi(8,side);a.b(14,op);
}
const FAIL="exit",POISON="poison", START_CLEAR=[O.G_STAGE,O.G_SP,O.G_RETURN,O.H_STAGE,O.H_SP,O.H_RETURN,O.START_BIRTH,O.START_ACK];
function config(fail=FAIL){
 a.pool(12,RW,true);a.l(0,12,O.MAGIC);a.pool(1,MAGIC);a.cr(0,1);a.b(1,fail);
 a.l(9,12,O.TD);a.ci(9,0);a.b(0,fail);
 for(const o of [O.SCENE,O.BOOT]){a.l(0,12,o);a.ci(0,0);a.b(0,fail);}
 a.l(0,12,O.SELECT_SIDE);a.ci(0,1);a.b(3,fail);a.ci(0,2);a.b(8,fail);
 a.l(0,12,O.SELECT_SLOT);a.ci(0,31);a.b(8,fail);
}
function active(){
 config();a.l(0,12,O.RSTATE);a.ci(0,1);a.b(3,FAIL);a.ci(0,2);a.b(8,FAIL);
 a.l(0,12,O.MANAGER);a.cr(0,9);a.b(1,POISON);
 for(const [x,y]of [[O.SCENE,O.ASCENE],[O.BOOT,O.ABOOT],[O.SELECT_SIDE,O.ASIDE],[O.SELECT_SLOT,O.ASLOT]]){a.l(0,12,x);a.l(1,12,y);a.cr(0,1);a.b(1,POISON);}
}
function modeGuard(){
 const done=POISON;
 a.l(0,9,0xa4,true);a.ci(0,0);a.b(1,done);a.l(0,9,0x9c,true);a.ci(0,0);a.b(1,done);
 a.l(0,9,0xbb,true);a.ci(0,0);a.b(1,done);
 a.l(0,9,0xb9,true);a.ci(0,0);a.b(1,done);
 a.pool(0,0x1001500,true);a.l(0,0,0,true);a.ci(0,1);a.b(1,done);
 a.pool(0,0xff09fc,true);for(const off of[0,0,0x5c,0]){a.l(0,0,off);a.ci(0,0);a.b(0,done);}a.cr(0,9);a.b(1,done);
 a.pool(0,0x1001e32,true);a.l(0,0,0,true);a.ci(0,1);a.b(1,done);
 a.pool(0,0xff2068,true);for(const off of[0,0,0x5c,0]){a.l(0,0,off);a.ci(0,0);a.b(0,done);}
 a.l(1,0,0xc,true);a.ci(1,0);a.b(1,done);a.l(1,0,0x10);a.ci(1,1);a.b(1,done);
}
function set(o,v){a.movi(0,v);a.s(0,12,o);}
function zero(list){a.movi(0,0);for(const o of list)a.s(0,12,o);}
function increment(o,d=0){a.l(d,12,o);a.add(d,d,1);a.ci(d,0);a.b(0,POISON);a.s(d,12,o);}
function verifyPending(expected,root=true){
 active();a.l(0,12,O.BSTATE);a.ci(0,0);a.b(0,FAIL);a.ci(0,expected);a.b(1,POISON);
 a.l(0,12,O.PSIDE);a.cr(0,8);a.b(1,POISON);
 a.l(0,11,4);a.l(1,12,O.PCALL);a.cr(0,1);a.b(1,POISON);
 a.l(0,12,O.ORIGIN);a.ci(0,2);a.b(1,"pendingFrame_"+expected);a.l(0,12,O.R_OPEN);a.ci(0,2);a.b(1,POISON);a.l(0,12,O.R_BIND_SP);a.sub(0,0,8);a.cr(0,11);a.b(1,POISON);a.label("pendingFrame_"+expected);
 if(root){orig(4,7);a.l(1,12,O.PGO);a.cr(7,1);a.b(1,POISON);}
}
function distinctFromOld(newR,oldOff,label){a.l(0,12,O.ORIGIN);a.ci(0,2);a.b(1,label);for(const o of [O.CGO,O.CHP,O.CGR,O.CFDS]){a.l(0,12,o);a.cr(newR,0);a.b(0,POISON);}a.label(label);}
a.label("roundEnter");config();orig(0,0);a.cr(0,9);a.b(1,FAIL);a.l(0,12,O.RSTATE);a.ci(0,0);a.b(1,POISON);incomingLR(4);a.pool(1,0x4f9844,true);a.cr(4,1);a.b(1,POISON);modeGuard();
 a.s(9,12,O.MANAGER);a.s(4,12,O.ROUND_CALL);a.l(0,12,O.SCENE);a.s(0,12,O.ASCENE);a.l(0,12,O.BOOT);a.s(0,12,O.ABOOT);a.l(0,12,O.SELECT_SIDE);a.s(0,12,O.ASIDE);a.l(0,12,O.SELECT_SLOT);a.s(0,12,O.ASLOT);increment(O.ROUND);zero([O.BSTATE,O.CSTATE,O.PUB_ROUND,O.PUB_BIRTH,O.LIVE_READY,O.REMOVAL_CONFIRMED,O.ORIGIN_TIME_VALID,O.PUB_CLASS,O.R_ORIGIN,O.R_OPEN,...START_CLEAR]);set(O.RSTATE,1);a.b(14,FAIL);
a.label("roundExit");active();orig(10,7);a.cr(7,9);a.b(1,FAIL);a.l(0,12,O.RSTATE);a.ci(0,1);a.b(1,POISON);a.l(0,11,4);a.l(1,12,O.ROUND_CALL);a.cr(0,1);a.b(1,POISON);a.l(0,12,O.BSTATE);a.ci(0,0);a.b(1,POISON);modeGuard();
 a.l(0,12,O.CSTATE);a.ci(0,0);a.b(0,"roundOnly");a.ci(0,1);a.b(1,POISON);set(O.CSTATE,2);a.l(0,12,O.CBIRTH);a.s(0,12,O.PUB_BIRTH);set(O.PUB_CLASS,1);a.label("roundOnly");set(O.RSTATE,2);a.l(0,12,O.ROUND);a.s(0,12,O.PUB_ROUND);a.b(14,FAIL);
a.label("bindEnter");active();a.l(0,12,O.BSTATE);a.ci(0,0);a.b(1,POISON);a.l(0,12,O.SELECT_SIDE);a.cr(0,8);a.b(1,FAIL);orig(2,3);a.l(0,12,O.SELECT_SLOT);a.cr(0,3);a.b(1,FAIL);modeGuard();
 orig(1,7);a.ci(7,0);a.b(0,POISON);orig(2,3);a.l(6,13,68);a.ci(6,31);a.b(8,POISON);incomingLR(4);
 a.ci(8,1);a.b(1,"blCaller");a.pool(0,0x4f9e78,true);a.cr(4,0);a.b(0,"initial");a.pool(0,0x4fb758,true);a.cr(4,0);a.b(1,POISON);a.b(14,"replacement");
 a.label("blCaller");a.pool(0,0x4fa138,true);a.cr(4,0);a.b(0,"initial");a.pool(0,0x4fb97c,true);a.cr(4,0);a.b(1,POISON);a.b(14,"replacement");
 a.label("initial");orig(10,0);a.cr(0,9);a.b(1,POISON);orig(0,0);a.ci(8,1);a.b(1,"initialBLShape");a.l(1,13,64);a.b(14,"initialShape");a.label("initialBLShape");a.l(1,13,68);a.label("initialShape");a.cr(0,1);a.b(1,POISON);a.l(0,12,O.RSTATE);a.ci(0,1);a.b(1,POISON);a.l(0,12,O.CSTATE);a.ci(0,0);a.b(1,POISON);set(O.ORIGIN,1);a.b(14,"stage");
 a.label("replacement");a.l(0,12,O.RSTATE);a.ci(0,2);a.b(1,POISON);a.l(0,12,O.CSTATE);a.ci(0,4);a.b(1,POISON);
 a.l(0,12,O.R_OPEN);a.ci(0,1);a.b(1,POISON);a.l(0,12,O.R_SIDE);a.cr(0,8);a.b(1,POISON);
 orig(0,0);a.cr(0,7);a.b(1,POISON);a.add(0,13,64);a.l(1,12,O.R_ENTRY_SP);a.sub(1,1,88);a.cr(0,1);a.b(1,POISON);a.s(0,12,O.R_BIND_SP);
 orig(11,0);a.l(1,12,O.R_ENTRY_SP);a.sub(1,1,8);a.cr(0,1);a.b(1,POISON);
 orig(3,0);a.ci(0,1);a.b(1,POISON);a.l(0,13,64);a.l(1,12,O.R_ARG_ITEM);a.cr(0,1);a.b(1,POISON);a.l(0,12,O.R_ARG_ROSTER);a.cr(0,6);a.b(1,POISON);
 for(const o of[O.CGO,O.CHP,O.CGR,O.CFDS]){a.l(0,12,o);a.cr(7,0);a.b(0,POISON);}set(O.ORIGIN,2);set(O.R_OPEN,2);
 a.label("stage");a.s(8,12,O.PSIDE);a.s(3,12,O.PSLOT);a.s(6,12,O.PROSTER);a.s(7,12,O.PGO);a.s(4,12,O.PCALL);zero([O.PHP,O.PGR]);set(O.BSTATE,1);a.b(14,FAIL);
a.label("healthStore");verifyPending(1);orig(7,6);a.ci(6,0);a.b(0,POISON);a.l(0,12,O.PGO);a.cr(6,0);a.b(0,POISON);a.l(0,6,0x18);a.l(1,12,O.PSLOT);a.cr(0,1);a.b(1,POISON);distinctFromOld(6,O.CHP,"hpDistinct");a.s(6,12,O.PHP);set(O.BSTATE,2);a.b(14,FAIL);
a.label("controllerStore");verifyPending(2);orig(5,6);a.ci(6,0);a.b(0,POISON);for(const o of[O.PGO,O.PHP]){a.l(0,12,o);a.cr(6,0);a.b(0,POISON);}a.l(0,6,0x88);a.l(1,12,O.PROSTER);a.cr(0,1);a.b(1,POISON);distinctFromOld(6,O.CGR,"grDistinct");a.s(6,12,O.PGR);set(O.BSTATE,3);a.b(14,FAIL);
a.label("bindExit");verifyPending(3,false);orig(4,6);a.ci(6,0);a.b(0,POISON);for(const o of[O.PGO,O.PHP,O.PGR]){a.l(0,12,o);a.cr(6,0);a.b(0,POISON);}distinctFromOld(6,O.CFDS,"fdDistinct");
 a.l(0,12,O.CBIRTH);a.s(0,12,O.PREV_BIRTH);a.l(0,12,O.CSTATE);a.s(0,12,O.PREV_STATE);
 increment(O.BIRTHSEQ);a.s(0,12,O.CBIRTH);
 a.l(0,12,O.ROUND);a.s(0,12,O.CROUND);a.l(0,12,O.ASCENE);a.s(0,12,O.CSCOPE);
 for(const[x,y]of [[O.PSIDE,O.CSIDE],[O.PSLOT,O.CSLOT],[O.PROSTER,O.CROSTER],[O.PGO,O.CGO],[O.PHP,O.CHP],[O.PGR,O.CGR]]){a.l(0,12,x);a.s(0,12,y);}a.s(6,12,O.CFDS);zero([O.BSTATE,O.LIVE_READY,O.REMOVAL_CONFIRMED,O.ORIGIN_TIME_VALID,...START_CLEAR]);
 a.l(0,12,O.RSTATE);a.ci(0,1);a.b(1,"publishReplacement");set(O.CSTATE,1);a.b(14,FAIL);
 a.label("publishReplacement");set(O.CSTATE,1);set(O.R_OPEN,3);a.b(14,FAIL); // staged only, wait manager terminal
a.label("replacementOrigin");active();a.l(0,12,O.RSTATE);a.ci(0,2);a.b(1,FAIL);a.l(0,12,O.CSTATE);a.ci(0,4);a.b(1,FAIL);a.l(0,12,O.SELECT_SIDE);a.cr(0,8);a.b(1,FAIL);orig(6,0);a.l(1,12,O.CSLOT);a.cr(0,1);a.b(1,FAIL);modeGuard();
 orig(5,0);a.l(1,12,O.CHP);a.cr(0,1);a.b(1,POISON);a.l(0,0,0x20);a.cr(0,9);a.b(1,POISON);
 orig(4,0);a.l(1,12,O.R_ITER);a.cr(0,1);a.b(1,POISON);orig(11,0);a.l(1,12,O.R_FP);a.cr(0,1);a.b(1,POISON);
 a.l(0,12,O.R_ORIGIN);a.ci(0,0);a.b(1,POISON);set(O.R_ORIGIN,1);a.b(14,FAIL);
a.label("replacementEnter");active();a.l(0,12,O.SELECT_SIDE);a.cr(0,8);a.b(1,FAIL);orig(1,0);a.l(1,12,O.SELECT_SLOT);a.cr(0,1);a.b(1,FAIL);modeGuard();
 a.l(0,12,O.RSTATE);a.ci(0,2);a.b(1,POISON);a.l(0,12,O.CSTATE);a.ci(0,4);a.b(1,POISON);a.l(0,12,O.R_ORIGIN);a.ci(0,1);a.b(1,POISON);a.l(0,12,O.R_OPEN);a.ci(0,0);a.b(1,POISON);
 orig(0,0);a.cr(0,9);a.b(1,POISON);orig(11,0);a.l(1,12,O.R_FP);a.cr(0,1);a.b(1,POISON);
 incomingLR(4);a.ci(8,1);a.b(1,"blManagerCall");a.pool(0,0x59e6cc,true);a.b(14,"managerCaller");a.label("blManagerCall");a.pool(0,0x59e768,true);a.label("managerCaller");a.cr(0,4);a.b(1,POISON);
 a.add(0,13,64);a.s(0,12,O.R_ENTRY_SP);orig(2,0);a.s(0,12,O.R_ARG_ITEM);orig(3,0);a.s(0,12,O.R_ARG_ROSTER);a.s(8,12,O.R_SIDE);a.s(4,12,O.R_RETURN);set(O.R_OPEN,1);set(O.R_ORIGIN,0);a.b(14,FAIL);
a.label("replacementExit");active();a.l(0,12,O.R_OPEN);a.ci(0,0);a.b(0,FAIL);a.ci(0,3);a.b(1,POISON);modeGuard();
 a.l(0,12,O.R_SIDE);a.cr(0,8);a.b(1,POISON);a.l(0,12,O.R_ENTRY_SP);a.sub(1,0,8);a.cr(1,11);a.b(1,POISON);a.sub(1,0,36);a.add(0,13,64);a.cr(0,1);a.b(1,POISON);a.l(0,11,4);a.l(1,12,O.R_RETURN);a.cr(0,1);a.b(1,POISON);
 a.l(0,12,O.RSTATE);a.ci(0,2);a.b(1,POISON);a.l(0,12,O.CSTATE);a.ci(0,1);a.b(1,POISON);a.l(0,12,O.BSTATE);a.ci(0,0);a.b(1,POISON);
 set(O.CSTATE,2);a.l(0,12,O.CBIRTH);a.s(0,12,O.PUB_BIRTH);set(O.PUB_CLASS,1);set(O.R_OPEN,0);a.b(14,FAIL);
a.label("death");active();a.l(0,12,O.RSTATE);a.ci(0,2);a.b(1,FAIL);a.l(0,12,O.CSTATE);a.ci(0,2);a.b(1,FAIL);orig(4,6);a.l(0,12,O.CHP);a.cr(0,6);a.b(1,FAIL);
 a.l(0,6,0x18);a.l(1,12,O.CSLOT);a.cr(0,1);a.b(1,POISON);a.l(0,6,0x20);a.cr(0,9);a.b(1,POISON);a.l(0,6,0x30);a.l(1,12,O.CFDS);a.cr(0,1);a.b(1,POISON);a.l(0,6,0xc);a.ci(0,0);a.b(12,POISON);a.l(0,6,0x10,true);a.ci(0,1);a.b(1,POISON);increment(O.DEATH_COUNT);zero(START_CLEAR);set(O.CSTATE,3);set(O.PUB_CLASS,2);a.b(14,FAIL);
a.label("retire");active();a.l(0,12,O.RSTATE);a.ci(0,2);a.b(1,FAIL);a.l(0,12,O.CSTATE);a.ci(0,3);a.b(1,FAIL);orig(5,6);a.l(0,12,O.CHP);a.cr(0,6);a.b(1,FAIL);orig(7,7);a.l(0,12,O.CGO);a.cr(0,7);a.b(1,POISON);a.l(0,6,0x10,true);a.ci(0,1);a.b(1,POISON);orig(4,0);a.ci(0,0);a.b(0,POISON);a.s(0,12,O.R_ITER);orig(11,0);a.ci(0,0);a.b(0,POISON);a.s(0,12,O.R_FP);zero([O.R_ORIGIN,O.R_OPEN]);increment(O.RETIRE_COUNT);set(O.CSTATE,4);set(O.PUB_CLASS,3);a.b(14,FAIL);

// Start acknowledgements are post-publication only. A real earlier callback is
// not recovered from cached fields; no synthetic birth or Start is minted.
a.label("start");active();a.l(0,12,O.RSTATE);a.ci(0,2);a.b(1,FAIL);a.l(0,12,O.CSTATE);a.ci(0,2);a.b(1,FAIL);a.l(0,12,O.PUB_CLASS);a.ci(0,1);a.b(1,FAIL);a.l(0,12,O.R_OPEN);a.ci(0,0);a.b(1,FAIL);a.l(0,12,O.BSTATE);a.ci(0,0);a.b(1,FAIL);
 a.ci(8,1);a.b(1,"startHP");a.l(7,12,O.CGR);a.add(6,12,O.G_STAGE);a.b(14,"startActor");a.label("startHP");a.l(7,12,O.CHP);a.add(6,12,O.H_STAGE);
 a.label("startActor");a.ci(7,0);a.b(0,POISON);a.ci(10,20);a.b(3,"startEntrySelf");orig(4,0);a.b(14,"startSelf");a.label("startEntrySelf");orig(0,0);a.label("startSelf");a.cr(0,7);a.b(1,FAIL);
 modeGuard();a.l(0,12,O.CBIRTH);a.ci(0,0);a.b(0,POISON);a.l(1,12,O.PUB_BIRTH);a.cr(0,1);a.b(1,POISON);a.l(1,12,O.CROUND);a.l(2,12,O.PUB_ROUND);a.cr(1,2);a.b(1,POISON);
 a.ci(10,20);a.b(3,"startEnter");a.l(1,12,O.START_BIRTH);a.cr(0,1);a.b(1,POISON);
 a.l(0,6,4);a.sub(1,0,8);a.cr(1,11);a.b(1,POISON);a.l(1,11,4);a.l(2,6,8);a.cr(1,2);a.b(1,POISON);
 a.ci(10,22);a.b(3,"startRoot");
 a.label("startExit");a.l(1,6,0);a.ci(1,2);a.b(1,POISON);a.ci(8,1);a.b(1,"hpExitSP");a.sub(0,0,36);a.b(14,"checkExitSP");a.label("hpExitSP");a.sub(0,0,16);
 a.label("checkExitSP");a.add(1,13,64);a.cr(0,1);a.b(1,POISON);a.movi(0,3);a.s(0,6,0);a.l(0,12,O.G_STAGE);a.ci(0,3);a.b(1,FAIL);a.l(0,12,O.H_STAGE);a.ci(0,3);a.b(1,FAIL);a.b(14,"startCaches");
 a.label("startRoot");a.l(1,6,0);a.ci(1,1);a.b(1,POISON);a.ci(8,1);a.b(1,"hpRootSP");a.sub(0,0,80);a.b(14,"checkRootSP");a.label("hpRootSP");a.sub(0,0,16);
 a.label("checkRootSP");a.add(1,13,64);a.cr(0,1);a.b(1,POISON);orig(0,0);a.l(1,12,O.CGO);a.ci(0,0);a.b(0,POISON);a.cr(0,1);a.b(1,POISON);a.movi(0,2);a.s(0,6,0);a.b(14,FAIL);
 a.label("startEnter");a.l(1,6,0);a.ci(1,0);a.b(1,POISON);a.l(1,12,O.START_BIRTH);a.ci(1,0);a.b(0,"firstStart");a.cr(0,1);a.b(1,POISON);a.b(14,"startFrame");
 a.label("firstStart");a.s(0,12,O.START_BIRTH);a.label("startFrame");a.add(0,13,64);a.s(0,6,4);incomingLR(0);a.ci(0,0);a.b(0,POISON);a.s(0,6,8);a.movi(0,1);a.s(0,6,0);a.b(14,FAIL);
 a.label("startCaches");a.l(7,12,O.CGR);a.l(5,12,O.CHP);
 a.l(0,7,0x88);a.l(1,12,O.CROSTER);a.cr(0,1);a.b(1,POISON);a.l(0,7,0x50);a.cr(0,5);a.b(1,POISON);
 a.l(0,7,0x4c);a.l(1,12,O.CFDS);a.cr(0,1);a.b(1,POISON);
 for(const off of[0xc,0x18,0x48]){a.l(0,7,off);a.ci(0,0);a.b(0,POISON);}
 a.l(0,5,0x20);a.cr(0,9);a.b(1,POISON);a.l(0,5,0x30);a.l(1,12,O.CFDS);a.cr(0,1);a.b(1,POISON);a.l(0,5,0x18);a.l(1,12,O.CSLOT);a.cr(0,1);a.b(1,POISON);a.l(0,5,0x10,true);a.ci(0,0);a.b(1,POISON);a.l(0,5,0xc);a.ci(0,0);a.b(12,"startPositive");a.b(14,POISON);a.label("startPositive");set(O.START_ACK,1);a.b(14,FAIL);
a.label(POISON);set(O.RSTATE,3);set(O.BSTATE,0);set(O.CSTATE,5);zero([O.PUB_CLASS,O.PUB_BIRTH,O.PUB_ROUND,O.LIVE_READY,O.REMOVAL_CONFIRMED,O.ORIGIN_TIME_VALID,O.R_ORIGIN,O.R_OPEN,...START_CLEAR]);
a.label(FAIL);for(let i=0;i<hooks.length;i++){a.ci(10,i);a.b(0,"replay_"+i);} // every stub provides an exact constant, no native indirect branch
a.b(14,"replay_0"); // structurally unreachable for generated entry stubs; exact fixture checks all ordinals
for(let i=0;i<hooks.length;i++){const[n,site,side,op,replay]=hooks[i];a.label("replay_"+i);restore();if(replay.startsWith("push")){a.e(0xe92d0000|parseInt(replay.slice(4),16),"original stock prologue");}else if(replay.startsWith("pop")){a.popRegisters(parseInt(replay.slice(3),16));continue;}else if(replay==="ldr1_5"){a.l(1,5,0);}else if(replay==="mov1zero"){a.movi(1,0);}else if(replay==="mov5_0"){a.mov(5,0);}else if(replay==="cmp5zero"){a.ci(5,0);}else if(replay==="ldr0_6"){a.l(0,6,0);}else if(replay==="ldr5_5td"){a.l(5,5,0x20);}else throw Error("unknown replay");a.b(14,site+4);}
const block=a.finish();need(block.hex.length/2<=0x3000,"hypothetical native tool exceeds three hypothetical RX pages");return {block,sites,O,RX,RW,MAGIC,scope:"one selected sa1 side/slot, provisional post-birth Start acknowledgement; no actual runtime"};
}

const crypto=require('node:crypto');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function verifyAuthored(g,m){
 const b=g.block,raw=Buffer.from(b.hex,'hex');
 if(g.RX!==m.rx||g.RW!==m.rw||m.rw_length!==256||JSON.stringify(g.O)!==JSON.stringify(m.private_offsets)||g.sites.length!==24||b.base!==m.block.base||raw.length!==m.block.bytes||b.instructionBytes!==m.block.instruction_bytes||sha(raw)!==m.block.sha256)throw Error('authored prototype identity changed');
 if(b.base+b.hex.length/2>m.rx+m.rx_capacity||b.base<m.rx||b.instructionBytes%4||b.instructionBytes>raw.length)throw Error('hypothetical placement');
 for(const prior of[m.prior_phase2_rx])if(b.base<prior[1]&&b.base+raw.length>prior[0])throw Error('prior RX overlap');
 for(const prior of[m.prior_phase2_rw_flag,m.prior_passive_producer_rw])if(g.RW<prior[1]&&g.RW+m.rw_length>prior[0])throw Error('prior RW overlap');
 if(g.RW<0x1085000||g.RW+m.rw_length>0x1086000)throw Error('hypothetical RW bounds');
 for(let i=0;i<g.sites.length;i++){let p=g.sites[i],q=m.sites[i],a=Buffer.alloc(4);a.writeUInt32LE(p.word);if(p.name!==q.name||p.site!==q.site||p.target!==q.target||sha(a)!==q.candidate_word_sha256)throw Error('site identity changed');}
 return g;
}
if(require.main===module){
 const manifest=require('./lifetime-manifest.json');verifyAuthored(buildLifetime(),manifest);
 console.log(JSON.stringify({scope:manifest.scope,authoredBlock:manifest.block,siteAnchors:manifest.sites,defaultDisabled:true},null,2));
}
module.exports={buildLifetime,verifyAuthored};
