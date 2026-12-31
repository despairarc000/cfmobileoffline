'use strict';
const {buildLifetime,verifyAuthored}=require('./generate_lifetime.js');
const manifest=require('./lifetime-manifest.json');
// Fixture CPU executes exact original displaced site words and proposed authored wrapper
// words, not the rest of Unity; frames and native field readbacks are supplied.
function testLifetime(g,source){
const need=(x,m)=>{if(!x)throw Error(m)},O=g.O;
const oldWords=new Map();
for(const p of g.sites){const a=Object.entries(source).find(([base,hex])=>p.site>=+base&&p.site+4<=+base+hex.length/2);need(a,"source site missing");oldWords.set(p.site,Buffer.from(a[1],'hex').readUInt32LE(p.site-+a[0]));}
const compare=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
let invocations=0,abi=0,bounds=0,flagFamilies=0;const reports=[];
for(const bias of[0,0x40000000])for(const side of[1,2]){
 const RW=g.RW+bias,TD=0x820000+bias,OTHER=TD+0x400,GO=0x830000+bias,HP=0x840000+bias,GR=0x850000+bias,FD=0x860000+bias,GO2=GO+0x1000,HP2=HP+0x1000,GR2=GR+0x1000,FD2=FD+0x1000,stackBase=0xb00000+bias,MODE=0x870000+bias,TDGLOBAL=0x880000+bias,TCLASS=0x890000+bias,TSTATIC=0x8a0000+bias,MGLOBAL=0x8b0000+bias,MCLASS=0x8c0000+bias,MSTATIC=0x8d0000+bias,GOT=0x8e0000+bias;
 const initialRet=bias+(side===1?0x4f9e78:0x4fa138),replaceRet=bias+(side===1?0x4fb758:0x4fb97c),roundRet=bias+0x4f9844;
 function machine(opt={}){
  const mem=new Map;
  const put=(a,v,n=4)=>{for(let i=0;i<n;i++)mem.set((a+i)>>>0,v>>>8*i&255);};
  const get=(a,n=4)=>{let v=0;for(let i=0;i<n;i++){need(mem.has(a+i),"bad fixture read "+a.toString(16));v+=mem.get(a+i)*2**(8*i);}return v>>>0;};
  const write=(o,v)=>put(RW+o,v),read=o=>get(RW+o);
  for(let i=0;i<256;i++)put(RW+i,0,1);
  for(const td of[TD,OTHER]){put(td+0xa4,opt.jm??0,1);put(td+0x9c,opt.ended??0,1);put(td+0xbb,0,1);put(td+0xb9,0,1);}
  put(MODE+0x10,opt.mode??1);put(MODE+0xc,opt.modejm??0,1);
  for(const[a,b]of[[bias+0xff09fc,TDGLOBAL],[TDGLOBAL,TCLASS],[TCLASS+0x5c,TSTATIC],[TSTATIC,opt.wrongSingleton?OTHER:TD],[bias+0xff2068,MGLOBAL],[MGLOBAL,MCLASS],[MCLASS+0x5c,MSTATIC],[MSTATIC,MODE]])put(a,b);
  put(bias+0x1001500,opt.missingTDInit?0:1,1);put(bias+0x1001e32,opt.missingModeInit?0:1,1);
  for(const [hp,gr,fd]of[[HP,GR,FD],[HP2,GR2,FD2]]){put(hp+0xc,100);put(hp+0x10,0,1);put(hp+0x18,3);put(hp+0x20,TD);put(hp+0x30,fd);put(gr+0x88,7);put(gr+0x50,hp);put(gr+0x4c,fd);put(gr+0xc,gr+0x300);put(gr+0x18,gr+0x400);put(gr+0x48,gr+0x500);}
  put(GOT,0xabcdefab);
  if(!opt.disabled)for(const[o,v]of[[O.MAGIC,g.MAGIC],[O.TD,TD],[O.SCENE,101],[O.BOOT,201],[O.SELECT_SIDE,side],[O.SELECT_SLOT,3]])write(o,v);
  if(opt.birthWrap)write(O.BIRTHSEQ,0xffffffff);if(opt.roundWrap)write(O.ROUND,0xffffffff);
  function invoke(role,{td=TD,which=side,go=GO,hp=HP,gr=GR,fd=FD,slot=3,roster=7,caller=null,replacement=false,origFlags=0xa80f0000,dead=true,matched=true,binderManager=td,binderR0=null,iterator=GO+0x6000,frameOffset=0,originOfficial=true,argItem=42}={}){
    const isStart=role.includes("Start"),startHealth=role.startsWith("hp"),startBase=stackBase-(startHealth?0x2000:0x1000);const startHook=isStart?(startHealth?"hp":"gr")+"_start_"+(role.endsWith("Enter")?"enter":role.endsWith("Root")?"root":"exit"):null;
    const n=isStart?startHook:role==="roundEnter"?"round_enter":role==="roundExit"?"round_exit":role==="origin"?(which===1?"gr_origin":"bl_origin"):role==="managerEnter"?(which===1?"gr_manager_enter":"bl_manager_enter"):role==="managerExit"?(which===1?"gr_manager_exit":"bl_manager_exit"):role==="entry"?(which===1?"gr_entry":"bl_entry"):role==="health"?(which===1?"gr_hp":"bl_hp"):role==="controller"?(which===1?"gr_controller":"bl_controller"):role==="exit"?(which===1?"gr_exit":"bl_exit"):role==="death"?"death_latch":"destroy_request_return";
    const loc=g.sites.find(p=>p.name===n);need(loc,"unknown role");
    const site=loc.site,managerRet=bias+(which===1?0x59e6cc:0x59e768),call=caller??(isStart?bias+(startHealth?0x312000:0x311000):role.startsWith("round")?roundRet:role.startsWith("manager")?managerRet:replacement?(which===1?bias+0x4fb758:bias+0x4fb97c):(which===1?bias+0x4f9e78:bias+0x4fa138));
    const R=Array.from({length:16},(_,i)=>(0x12745678+i*0x1020304)>>>0),V=Array.from({length:32},(_,i)=>(0x3f200000+i*0x80)>>>0);
    const stack=(isStart?startBase+(role.endsWith("Enter")?0:startHealth?-16:role.endsWith("Root")?-80:-36):stackBase+(role==="managerExit"?-36:replacement&&role==="entry"?-88:replacement&&["health","controller","exit"].includes(role)?-120:0))+frameOffset;
 R[13]=stack;R[11]=stack+24;R[14]=call;
    let pop=false,oldPush=false;
    if(isStart){const self=startHealth?hp:gr;if(role.endsWith("Enter")){R[0]=self;oldPush=true;}else{R[4]=self;R[11]=startBase-8+frameOffset;if(role.endsWith("Root")){R[0]=go;put(R[11]+4,call);}else{pop=true;put(R[11]+4,call);}}}
    else if(role==="roundEnter"){R[0]=td;oldPush=true;}
    else if(role==="roundExit"){R[10]=td;R[11]=stack+28;pop=true;}
    else if(role==="entry"){R[0]=binderR0??(replacement?go:which===1?argItem:roster);R[1]=go;R[2]=slot;R[3]=1;R[10]=binderManager;if(replacement)R[11]=stackBase-8;put(stack,argItem);put(stack+4,roster);oldPush=true;}
 else if(role==="origin"){R[4]=iterator;R[5]=hp;R[6]=slot;R[11]=stackBase+24;}
 else if(role==="managerEnter"){R[0]=td;R[1]=slot;R[2]=argItem;R[3]=roster;R[11]=stackBase+24;oldPush=true;}
 else if(role==="managerExit"){R[11]=stackBase-8;pop=true;}
    else if(role==="health"){R[4]=go;R[7]=hp;R[5]=GOT;if(matched&&hp)put(hp+0x18,slot);else if(hp)put(hp+0x18,slot+1);}
    else if(role==="controller"){R[4]=go;R[5]=gr;if(gr)put(gr+0x88,matched?roster:roster+1);}
    else if(role==="exit"){R[4]=fd;pop=true;}
    else if(role==="death"){R[4]=hp;R[5]=0x930000+bias;if(hp){put(hp+0xc,dead?0:100);put(hp+0x10,dead?1:0,1);}}
    else if(role==="retire"){R[4]=iterator;R[5]=hp;R[7]=go;R[6]=GOT;R[11]=stackBase+24;}
    if(["health","controller","exit","roundExit","managerExit"].includes(role)){
      // Native saved caller frame: binder fp=sp+24; round chus fp=sp+28.
      put(R[11]+4,call);
    }
    if(pop){
      const mask=oldWords.get(site)&0xffff;let j=0;for(let i=0;i<16;i++)if(mask>>>i&1){put(stack+4*j,i===15?call:(0x41410000+i*0x10)>>>0);j++;}
    }
    const rawR=R.slice(),rawV=V.slice();
    const done=pop?call:site+4+bias;
    function exec(patched){
      const code=new Map([[site+bias,oldWords.get(site)]]);if(patched){code.set(site+bias,loc.word);g.block.words.forEach((w,i)=>code.set(g.block.base+bias+i*4,w));}
      let regs=rawR.slice(),v=rawV.slice(),flags=origFlags>>>0,pc=site+bias,frames=new Map(mem),writes=[];
      const rd=(addr,n=4)=>{addr>>>=0;if(n===4&&code.has(addr))return code.get(addr);let z=0;for(let i=0;i<n;i++){need(frames.has(addr+i),"uninitialized read "+addr.toString(16)+" at "+site.toString(16));z+=frames.get(addr+i)*2**(8*i);}return z>>>0;};
      const wr=(addr,x,n=4)=>{addr>>>=0;const region=addr>=RW&&addr+n<=RW+256?"private":addr>=stack-64&&addr+n<=stack?"stack":"foreign";need(region!=="foreign","observer nonprivate store "+addr.toString(16));writes.push([addr,n,region]);for(let i=0;i<n;i++)frames.set(addr+i,x>>>(8*i)&255);};
      const cmp=(x,y)=>{const z=(x-y)>>>0;flags=((flags&0x0fffffff)|(z&0x80000000)|(z===0?1<<30:0)|(x>=y?1<<29:0)|(((x^y)&(x^z))>>>31<<28))>>>0;};
      function cc(c){let N=flags>>>31,Z=flags>>>30&1,C=flags>>>29&1,V=flags>>>28&1;switch(c){case 14:return true;case 0:return !!Z;case 1:return !Z;case 2:return !!C;case 3:return !C;case 8:return !!C&&!Z;case 12:return !Z&&N===V;default:throw Error("unsupported cond "+c);}}
      for(let i=0;i<5000;i++){
       if(pc===done){regs[15]=pc;return{regs,v,flags,writes,frames};}
       const here=pc,w=code.get(pc);need(w!==undefined,"unmapped exact site continuation "+here.toString(16));regs[15]=pc+8;pc+=4;
       const c=w>>>28,N=w>>>16&15,D=w>>>12&15;if(!cc(c))continue;
       if((w>>>25&7)===5){need(!(w&0x1000000),"unexpected wrapper call");pc=(here+8+((w<<8)>>6))>>>0;continue;}
       if(((w&0xffff0000)>>>0)===0xe92d0000){const l=Array.from({length:16},(_,j)=>j).filter(j=>w>>>j&1);regs[13]-=4*l.length;for(const[i,j]of l.entries())wr(regs[13]+4*i,regs[j]);continue;}
       if(((w&0xffff0000)>>>0)===0xe8bd0000){const l=Array.from({length:16},(_,j)=>j).filter(j=>w>>>j&1),sp=regs[13];for(const[i,j]of l.entries())regs[j]=rd(sp+4*i);regs[13]=sp+4*l.length;if(l.includes(15))pc=regs[15];continue;}
       if(w===0xe10f3000){regs[3]=flags;continue;}if(w===0xe128f003){flags=((flags&0x07ffffff)|(regs[3]&0xf8000000))>>>0;continue;}
       if((w>>>26&3)===1){need((w&0x01000000)&&!(w&0x02000000)&&!(w&0x00200000),"address mode");const a=(regs[N]+(w&4095)*(w&0x00800000?1:-1))>>>0,n=w&0x400000?1:4;if(w&0x100000)regs[D]=rd(a,n);else wr(a,regs[D],n);continue;}
       need((w>>>26&3)===0,"unsupported native or wrapper instruction");
       const rot=(w>>>8&15)*2,imm=w&255,opnd=w&0x02000000?((imm>>>rot)|(imm<<(32-rot)))>>>0:regs[w&15];if(!(w&0x02000000))need(!(w&0xff0),"unexpected register shift");const op=w>>>21&15;
       if(op===13)regs[D]=opnd;else if(op===4)regs[D]=(regs[N]+opnd)>>>0;else if(op===2)regs[D]=(regs[N]-opnd)>>>0;else if(op===10)cmp(regs[N],opnd);else throw Error("unsupported data op "+op);
      }
      throw Error("native-site fixture budget");
    }
    const b=exec(false),c=exec(true);need(compare(b.regs,c.regs)&&compare(b.v,c.v)&&b.flags===c.flags,"ABI changed "+n);abi++;invocations++;
    if(oldPush){const sp=b.regs[13];for(let i=sp;i<stack;i++)need(b.frames.get(i)===c.frames.get(i),"original pushed frame differs");}
    need(c.writes.every(x=>x[2]==="stack"||x[2]==="private"),"write boundary");bounds++;
    for(let i=0;i<256;i++)put(RW+i,c.frames.get(RW+i),1);
    return {privateWrites:c.writes.filter(x=>x[2]==="private").length};
  }
  const begin=()=>invoke("roundEnter"),finish=()=>invoke("roundExit");
  function bind({replacement=false,go=GO,hp=HP,gr=GR,fd=FD,roster=7,...x}={}){
    const args={replacement,go,hp,gr,fd,roster,...x};if(replacement){invoke("origin",{replacement:true});invoke("managerEnter",args);}
 for(const role of["entry","health","controller","exit"])invoke(role,args);
 if(replacement)invoke("managerExit",args);
  }
  const start=(family,args={})=>{for(const stage of["Enter","Root","Exit"])invoke(family+"Start"+stage,args);};
  return {invoke,begin,finish,bind,start,write,read,put,get,TD,OTHER,GO,HP,GR,FD,GO2,HP2,GR2,FD2,roundRet,initialRet,replaceRet};
 }
 function base(m){m.begin();m.bind();m.finish();need(m.read(O.RSTATE)===2&&m.read(O.CSTATE)===2&&m.read(O.PUB_BIRTH)===1&&m.read(O.PUB_ROUND)===1,"baseline candidate");}
 function dead(m){m.invoke("death");need(m.read(O.CSTATE)===3,"death latch missing");m.invoke("retire");need(m.read(O.CSTATE)===4,"retire request missing");}
 function witness(m,num){need(m.read(O.PUB_BIRTH)===num&&m.read(O.CBIRTH)===num&&m.read(O.CROUND)===1,"wrong life serial");need(m.read(O.LIVE_READY)===0&&m.read(O.REMOVAL_CONFIRMED)===0&&m.read(O.ORIGIN_TIME_VALID)===0,"promoted witness");}
 function sc(n,fn){const m=fn();reports.push([bias,side,n,m.read(O.RSTATE),m.read(O.CSTATE),m.read(O.PUB_BIRTH),m.read(O.PUB_ROUND)]);}
 sc("disabled",()=>{const m=machine({disabled:true});for(const role of["roundEnter","entry","health","controller","exit","roundExit","death","retire"])need(m.invoke(role).privateWrites===0,"disabled private write");return m;});
 sc("initial-round-stage-then-commit",()=>{const m=machine();m.begin();m.bind();need(m.read(O.RSTATE)===1&&m.read(O.CSTATE)===1&&m.read(O.PUB_BIRTH)===0,"premature publish");m.finish();witness(m,1);need(m.read(O.CGO)===m.GO&&m.read(O.CHP)===m.HP&&m.read(O.CGR)===m.GR&&m.read(O.CFDS)===m.FD&&m.read(O.CSLOT)===3&&m.read(O.CROSTER)===7&&m.read(O.CSIDE)===side,"binder fields wrong");return m;});
 sc("unselected-slot-and-side",()=>{const m=machine();m.begin();m.bind({which:side===1?2:1,slot:3});m.bind({slot:5,go:m.GO2,hp:m.HP2,gr:m.GR2,fd:m.FD2});need(m.read(O.BIRTHSEQ)===0,"foreign bind captured");m.bind();m.finish();witness(m,1);return m;});
 sc("initial-manager-register-mismatch",()=>{const m=machine();m.begin();m.bind({binderManager:m.OTHER});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"foreign initial parent manager admitted");return m;});
 sc("initial-r0-shape-mismatch",()=>{const m=machine();m.begin();m.bind({binderR0:m.TD});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"obsolete fabricated r0=TD admitted");return m;});
 sc("spawn-slot-roster-independent",()=>{const m=machine();m.begin();m.bind({roster:19});m.finish();need(m.read(O.CSLOT)===3&&m.read(O.CROSTER)===19,"conflated ids");return m;});
 sc("changed-mode-before-round-return",()=>{const m=machine();m.begin();m.bind();m.put(bias+0x870000+0x10,8);m.finish();need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"round return ignored mode change");return m;});
 sc("normal-round-without-selected-spawn",()=>{const m=machine();m.begin();m.finish();need(m.read(O.RSTATE)===2&&m.read(O.PUB_ROUND)===1&&m.read(O.PUB_BIRTH)===0,"invented spawn");return m;});
 sc("elimination-unsupported",()=>{const m=machine({jm:1,mode:7,modejm:1});m.begin();need(m.read(O.RSTATE)===3&&m.read(O.PUB_ROUND)===0,"elimination accepted");return m;});
 sc("wrong-mode",()=>{const m=machine({mode:8});m.begin();need(m.read(O.RSTATE)===3,"FFA accepted");return m;});
 sc("unknown-mode-metadata",()=>{const m=machine({missingModeInit:true});m.begin();need(m.read(O.RSTATE)===3,"uninitialized mode accepted");return m;});
 sc("wrong-current-manager",()=>{const m=machine({wrongSingleton:true});m.begin();need(m.read(O.RSTATE)===3,"wrong singleton accepted");return m;});
 sc("round-wrong-caller",()=>{const m=machine();m.invoke("roundEnter",{caller:bias+0xcffd0c});need(m.read(O.RSTATE)===3,"unknown round admitted");return m;});
 sc("duplicate-round-or-reload-unwitnessed",()=>{const m=machine();base(m);m.begin();need(m.read(O.RSTATE)===3&&m.read(O.PUB_ROUND)===0,"same-context round reused");return m;});
 sc("partial-round-interruption",()=>{const m=machine();m.begin();m.bind();m.begin();need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"interrupted round promoted");return m;});
 sc("partial-binder",()=>{const m=machine();m.begin();m.invoke("entry");m.invoke("health");m.finish();need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"partial bind published");return m;});
 sc("nested-binder",()=>{const m=machine();m.begin();m.invoke("entry");m.invoke("entry",{go:m.GO2,slot:4});need(m.read(O.RSTATE)===3,"nested binder not blocked");return m;});
 sc("missing-health-witness",()=>{const m=machine();m.begin();m.invoke("entry");m.invoke("controller");need(m.read(O.RSTATE)===3,"missing hp admitted");return m;});
 sc("wrong-health-slot-readback",()=>{const m=machine();m.begin();m.invoke("entry");m.invoke("health",{matched:false});need(m.read(O.RSTATE)===3,"wrong slot admitted");return m;});
 sc("wrong-controller-roster-readback",()=>{const m=machine();m.begin();m.invoke("entry");m.invoke("health");m.invoke("controller",{matched:false});need(m.read(O.RSTATE)===3,"wrong roster admitted");return m;});
 sc("same-component-aliased-with-root",()=>{const m=machine();m.begin();m.invoke("entry");m.invoke("health",{hp:m.GO});need(m.read(O.RSTATE)===3,"root aliased as component");return m;});
 sc("same-component-health-controller",()=>{const m=machine();m.begin();m.invoke("entry");m.invoke("health");m.invoke("controller",{gr:m.HP});need(m.read(O.RSTATE)===3,"health aliased as controller");return m;});
 sc("wrong-root-on-mid-bind",()=>{const m=machine();m.begin();m.invoke("entry");m.invoke("health",{go:m.GO2});need(m.read(O.RSTATE)===3,"foreign root admitted");return m;});
 sc("different-saved-caller-on-terminal",()=>{const m=machine();m.begin();m.invoke("entry");m.invoke("health");m.invoke("controller");m.invoke("exit",{caller:m.replaceRet});need(m.read(O.RSTATE)===3,"wrong return associated");return m;});
 sc("birth-counter-wrap",()=>{const m=machine({birthWrap:true});m.begin();m.bind();need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"wrapped birth token");return m;});
 sc("round-counter-wrap",()=>{const m=machine({roundWrap:true});m.begin();need(m.read(O.RSTATE)===3&&m.read(O.PUB_ROUND)===0,"wrapped round token");return m;});
 sc("death-latch-class-and-no-removal",()=>{const m=machine();base(m);m.invoke("death");need(m.read(O.CSTATE)===3&&m.read(O.PUB_CLASS)===2&&m.read(O.DEATH_COUNT)===1&&m.read(O.REMOVAL_CONFIRMED)===0,"death field classification");m.invoke("death");need(m.read(O.DEATH_COUNT)===1,"duplicate death");return m;});
 sc("destroy-return-is-request-not-removal",()=>{const m=machine();base(m);dead(m);need(m.read(O.PUB_CLASS)===3&&m.read(O.RETIRE_COUNT)===1&&m.read(O.REMOVAL_CONFIRMED)===0,"destroy closure overstated");m.invoke("retire");need(m.read(O.RETIRE_COUNT)===1,"duplicate retire");return m;});
 sc("replacement-manager-unproven",()=>{const m=machine();base(m);dead(m);m.invoke("entry",{replacement:true,go:m.GO2});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0&&m.read(O.BIRTHSEQ)===1,"replacement without manager provenance promoted");return m;});
 sc("distinct-replacement-candidate",()=>{const m=machine();base(m);dead(m);m.bind({replacement:true,go:m.GO2,hp:m.HP2,gr:m.GR2,fd:m.FD2,roster:11});witness(m,2);need(m.read(O.CGO)===m.GO2&&m.read(O.CROSTER)===11&&m.read(O.PREV_BIRTH)===1&&m.read(O.PREV_STATE)===4,"replacement wrong");return m;});
 sc("replacement-staged-until-parent-return",()=>{const m=machine();base(m);dead(m);m.invoke("origin",{replacement:true});const args={replacement:true,go:m.GO2,hp:m.HP2,gr:m.GR2,fd:m.FD2};m.invoke("managerEnter",args);for(const role of["entry","health","controller","exit"])m.invoke(role,args);need(m.read(O.R_OPEN)===3&&m.read(O.CSTATE)===1&&m.read(O.PUB_BIRTH)===1&&m.read(O.PUB_CLASS)===3,"new life published without parent return");m.invoke("managerExit",args);witness(m,2);return m;});
 sc("wrong-replacement-origin-iterator",()=>{const m=machine();base(m);dead(m);m.invoke("origin",{replacement:true,iterator:m.GO2});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"wrong iterator accepted");return m;});
 sc("wrong-replacement-manager",()=>{const m=machine();base(m);dead(m);m.invoke("origin",{replacement:true});m.invoke("managerEnter",{replacement:true,td:m.OTHER});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"foreign manager accepted");return m;});
 sc("replacement-manager-no-origin",()=>{const m=machine();base(m);dead(m);m.invoke("managerEnter",{replacement:true});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"manager entry accepted without origin");return m;});
 sc("replacement-manager-wrong-caller",()=>{const m=machine();base(m);dead(m);m.invoke("origin",{replacement:true});m.invoke("managerEnter",{replacement:true,caller:m.roundRet});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"unknown caller accepted");return m;});
 sc("replacement-binder-wrong-frame",()=>{const m=machine();base(m);dead(m);m.invoke("origin",{replacement:true});m.invoke("managerEnter",{replacement:true});m.invoke("entry",{replacement:true,go:m.GO2,frameOffset:4});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"wrong frame accepted");return m;});
 sc("replacement-binder-wrong-clone-alias",()=>{const m=machine();base(m);dead(m);m.invoke("origin",{replacement:true});m.invoke("managerEnter",{replacement:true});m.invoke("entry",{replacement:true,go:m.GO2,binderR0:m.GO});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"different clone accepted");return m;});
 sc("replacement-binder-wrong-arguments",()=>{const m=machine();base(m);dead(m);m.invoke("origin",{replacement:true});m.invoke("managerEnter",{replacement:true,roster:11});m.invoke("entry",{replacement:true,go:m.GO2,roster:12});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"mismatched args accepted");return m;});
 sc("replacement-ended-before-parent-return",()=>{const m=machine();base(m);dead(m);m.invoke("origin",{replacement:true});const args={replacement:true,go:m.GO2,hp:m.HP2,gr:m.GR2,fd:m.FD2};m.invoke("managerEnter",args);for(const role of["entry","health","controller","exit"])m.invoke(role,args);m.put(m.TD+0x9c,1,1);m.invoke("managerExit",args);need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"late replacement publication after result");return m;});
 sc("replacement-manager-exit-before-binder",()=>{const m=machine();base(m);dead(m);m.invoke("origin",{replacement:true});m.invoke("managerEnter",{replacement:true});m.invoke("managerExit",{replacement:true});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"parent return accepted without binder");return m;});
 sc("replacement-before-retire-witness",()=>{const m=machine();base(m);m.invoke("death");m.invoke("entry",{replacement:true,go:m.GO2});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"unwitnessed replacement accepted");return m;});
 for(const reuse of["root","health","controller","sensor"])sc("same-address-reuse-"+reuse,()=>{const m=machine();base(m);dead(m);m.bind({replacement:true,go:reuse==="root"?m.GO:m.GO2,hp:reuse==="health"?m.HP:m.HP2,gr:reuse==="controller"?m.GR:m.GR2,fd:reuse==="sensor"?m.FD:m.FD2});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"raw reused ptr admitted");return m;});
 sc("old-death-after-distinct-fresh-bind",()=>{const m=machine();base(m);dead(m);m.bind({replacement:true,go:m.GO2,hp:m.HP2,gr:m.GR2,fd:m.FD2});m.invoke("death",{hp:m.HP});m.invoke("retire",{hp:m.HP,go:m.GO});need(m.read(O.CSTATE)===2&&m.read(O.CBIRTH)===2&&m.read(O.DEATH_COUNT)===1&&m.read(O.RETIRE_COUNT)===1,"stale callbacks leaked into new birth");return m;});
 sc("death-identity-cache-mismatch",()=>{const m=machine();base(m);m.put(m.HP+0x30,m.FD2);m.invoke("death");need(m.read(O.RSTATE)===3,"mismatched component lifetime accepted");return m;});
 sc("destroy-return-with-wrong-root",()=>{const m=machine();base(m);m.invoke("death");m.invoke("retire",{go:m.GO2});need(m.read(O.RSTATE)===3,"foreign retire root accepted");return m;});
 sc("cross-kind-reused-old-address",()=>{const m=machine();base(m);dead(m);m.bind({replacement:true,go:m.GO2,hp:m.GR,gr:m.GR2,fd:m.FD2});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"old pointer reused across component kind");return m;});
 sc("changed-selected-slot-context",()=>{const m=machine();base(m);m.write(O.SELECT_SLOT,4);m.invoke("death");need(m.read(O.RSTATE)===3,"selector changed without fresh context");return m;});
 sc("external-scene-context-switch",()=>{const m=machine();base(m);m.write(O.SCENE,102);m.invoke("death");need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"stale scene issued receipt");return m;});
 sc("native-death-without-positive-latch",()=>{const m=machine();base(m);m.invoke("death",{dead:false});need(m.read(O.RSTATE)===3&&m.read(O.PUB_BIRTH)===0,"false death accepted");return m;});
 sc("disabled-start-sites",()=>{const m=machine({disabled:true});m.start("gr");m.start("hp");need(m.read(O.START_ACK)===0&&m.read(O.G_STAGE)===0&&m.read(O.H_STAGE)===0,"disabled start wrote");return m;});
 for(const first of["gr","hp"])sc("both-start-ordered-"+first,()=>{const m=machine();base(m);m.start(first);need(m.read(O.START_ACK)===0,"single Start promoted");m.start(first==="gr"?"hp":"gr");need(m.read(O.START_ACK)===1&&m.read(O.START_BIRTH)===1&&m.read(O.LIVE_READY)===0,"both Starts not acknowledged");return m;});
 sc("interleaved-starts",()=>{const m=machine();base(m);for(const stage of["Enter","Root","Exit"]){m.invoke("grStart"+stage);m.invoke("hpStart"+stage);}need(m.read(O.START_ACK)===1&&m.read(O.LIVE_READY)===0,"independent staged starts not joined");return m;});
 sc("early-start-not-credited",()=>{const m=machine();m.begin();m.start("gr");m.bind();m.finish();m.start("hp");need(m.read(O.START_ACK)===0&&m.read(O.G_STAGE)===0,"unbound early Start retroactively credited");return m;});
 sc("foreign-start-ignored",()=>{const m=machine();base(m);m.start("gr",{gr:m.GR2,go:m.GO2});m.start("hp",{hp:m.HP2,go:m.GO2});need(m.read(O.START_ACK)===0&&m.read(O.G_STAGE)===0&&m.read(O.H_STAGE)===0,"foreign Start credited");return m;});
 for(const family of["gr","hp"]){
 sc("wrong-root-"+family,()=>{const m=machine();base(m);m.invoke(family+"StartEnter");m.invoke(family+"StartRoot",{go:m.GO2});need(m.read(O.RSTATE)===3&&m.read(O.START_ACK)===0,"wrong root accepted");return m;});
 sc("wrong-frame-"+family,()=>{const m=machine();base(m);m.invoke(family+"StartEnter");m.invoke(family+"StartRoot",{frameOffset:4});need(m.read(O.RSTATE)===3&&m.read(O.START_ACK)===0,"wrong Start frame accepted");return m;});
 sc("wrong-return-"+family,()=>{const m=machine();base(m);m.invoke(family+"StartEnter");m.invoke(family+"StartRoot");m.invoke(family+"StartExit",{caller:m.roundRet});need(m.read(O.RSTATE)===3&&m.read(O.START_ACK)===0,"wrong Start return accepted");return m;});
 sc("missing-root-"+family,()=>{const m=machine();base(m);m.invoke(family+"StartEnter");m.invoke(family+"StartExit");need(m.read(O.RSTATE)===3&&m.read(O.START_ACK)===0,"missing root accepted");return m;});
 sc("duplicate-entry-"+family,()=>{const m=machine();base(m);m.invoke(family+"StartEnter");m.invoke(family+"StartEnter");need(m.read(O.RSTATE)===3&&m.read(O.START_ACK)===0,"duplicate Start entry accepted");return m;});
 }
 for(const [field,owner,val]of[[0x50,"GR","HP2"],[0x4c,"GR","FD2"],[0x88,"GR",99],[0xc,"GR",0],[0x20,"HP","OTHER"],[0x30,"HP","FD2"],[0x18,"HP",9],[0xc,"HP",0],[0xc,"HP",0xffffffff]])sc("bad-cache-"+owner+"-"+field+"-"+val,()=>{const m=machine();base(m);m.start("gr");m.put(m[owner]+field,typeof val==="string"?m[val]:val);m.start("hp");need(m.read(O.START_ACK)===0&&m.read(O.RSTATE)===3,"bad final cache accepted");return m;});
 sc("death-clears-start-ack",()=>{const m=machine();base(m);m.start("gr");m.start("hp");need(m.read(O.START_ACK)===1,"setup ack");m.invoke("death");need(m.read(O.START_ACK)===0&&m.read(O.START_BIRTH)===0,"dead life retained Start ack");return m;});
 sc("replacement-requires-fresh-starts",()=>{const m=machine();base(m);m.start("gr");m.start("hp");dead(m);const args={replacement:true,go:m.GO2,hp:m.HP2,gr:m.GR2,fd:m.FD2};m.bind(args);witness(m,2);need(m.read(O.START_ACK)===0,"old Start ack copied");m.start("gr");m.start("hp");need(m.read(O.START_ACK)===0,"old component callbacks credited");m.start("hp",args);need(m.read(O.START_ACK)===0,"one replacement Start promoted");m.start("gr",args);need(m.read(O.START_ACK)===1&&m.read(O.START_BIRTH)===2&&m.read(O.LIVE_READY)===0,"replacement Start ack invalid");return m;});
 sc("ended-before-second-start",()=>{const m=machine();base(m);m.start("gr");m.put(m.TD+0x9c,1,1);m.start("hp");need(m.read(O.START_ACK)===0&&m.read(O.RSTATE)===3,"ended match admitted Start ack");return m;});
 for(let f=0;f<32;f++){const flags=((f<<27)|0x000f0000)>>>0,m=machine();m.invoke("roundEnter",{origFlags:flags});for(const role of["entry","health","controller","exit"])m.invoke(role,{origFlags:flags});m.invoke("roundExit",{origFlags:flags});m.invoke("death",{origFlags:flags});m.invoke("retire",{origFlags:flags});need(m.read(O.CSTATE)===4,"flag family changed flow");flagFamilies++;}
}
return {scenarioCases:reports.length,flagFamilies,actualSiteInvocations:invocations,ABIComparisons:abi,writeBoundaryChecks:bounds,biases:[0,0x40000000],sides:[1,2],scope:"provisional post-publication native Start acknowledgement only",rows:reports};
}

const fs=require('node:fs'),crypto=require('node:crypto');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function exactRanges(full){
 if(full.length!==manifest.original_native_size||sha(full)!==manifest.original_native_sha256||full.subarray(0,6).toString('hex')!=='7f454c460101'||full.readUInt16LE(18)!==40)throw Error('wrong exact original ARM native');
 const off=full.readUInt32LE(28),size=full.readUInt16LE(42),num=full.readUInt16LE(44);
 if(size!==32||!num||num>256||off+size*num>full.length)throw Error('invalid ELF program table');
 const phdr=Array.from({length:num},(_,i)=>Array.from({length:8},(_,j)=>full.readUInt32LE(off+i*size+j*4)));
 const r={};
 for(const [start,end,expected]of [...manifest.executed_site_windows,...manifest.additional_inspected_windows]){
    const p=phdr.filter(x=>x[0]===1&&(x[6]&1)&&x[2]<=start&&end<=x[2]+x[4]&&x[4]<=x[5]&&x[1]+x[4]<=full.length);
    if(p.length!==1)throw Error('missing/ambiguous executable range');
    const b=full.subarray(p[0][1]+start-p[0][2],p[0][1]+end-p[0][2]);
    if(b.length!==end-start||sha(b)!==expected)throw Error('wrong original window');
    r[start]=b.toString('hex');
 }
 return r;
}
function verifyRanges(input){
 for(const [start,end,expected]of [...manifest.executed_site_windows,...manifest.additional_inspected_windows]){
    const b=Buffer.from(input[start]||'','hex');
    if(b.length!==end-start||sha(b)!==expected)throw Error('original archived window mismatch');
 }
 for(const s of manifest.sites){
    const [a,end]=manifest.executed_site_windows.find(([begin,after])=>begin<=s.site&&s.site+4<=after);
    const b=Buffer.from(input[a],'hex').subarray(s.site-a,s.site-a+4);
    if(sha(b)!==s.original_word_sha256)throw Error('wrong displaced site original');
 }
 return testLifetime(verifyAuthored(buildLifetime(),manifest),input);
}
if(require.main===module){if(process.argv.length!==3)throw Error('Usage: node test_lifetime_host.js EXACT_AUTHORIZED_ORIGINAL_ELF');console.log(JSON.stringify(verifyRanges(exactRanges(fs.readFileSync(process.argv[2]))),null,2));}
module.exports={verifyRanges,exactRanges};
