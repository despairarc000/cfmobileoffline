"use strict";
const fs=require("node:fs"), crypto=require("node:crypto"), assert=require("node:assert/strict");
const {buildContext}=require("./generate_context.js");
const manifest=require("./context-manifest.json");
function testContext(g,source){
const need=(x,m)=>{if(!x)throw Error(m)},O=g.O;
const oldWords=new Map();
for(const p of g.sites){const a=Object.entries(source).find(([base,hex])=>p.site>=+base&&p.site+4<=+base+hex.length/2);need(a,"source site missing");oldWords.set(p.site,Buffer.from(a[1],"hex").readUInt32LE(p.site-+a[0]));}
const compare=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
let invocations=0,abi=0,bounds=0,flagFamilies=0;const reports=[];
for(const bias of[0,0x40000000]){
const TD=0x820000+bias,OTHER=TD+0x1000,GR=0x830000+bias,HP=0x840000+bias,FD=0x850000+bias,RW=g.RW+bias,stack=0xb00000+bias,MODE=0x870000+bias,TDGLOBAL=0x880000+bias,TCLASS=0x890000+bias,TSTATIC=0x8a0000+bias,MGLOBAL=0x8b0000+bias,MCLASS=0x8c0000+bias,MSTATIC=0x8d0000+bias;
function machine(opt={}){
 const mem=new Map;
 const put=(a,v,n=4)=>{for(let i=0;i<n;i++)mem.set((a+i)>>>0,v>>>8*i&255);};
 const get=(a,n=4)=>{let v=0;for(let i=0;i<n;i++){need(mem.has(a+i),"bad fixture read "+a.toString(16));v+=mem.get(a+i)*2**(8*i);}return v>>>0;};
 const write=(o,v)=>put(RW+o,v),read=o=>get(RW+o);
 for(let i=0;i<256;i++)put(RW+i,0,1);
 for(const td of[TD,OTHER]){put(td+0xa4,opt.jm??0,1);put(td+0xbb,0,1);put(td+0xb9,0,1);}
 put(MODE+0x10,opt.mode??1);put(MODE+0xc,opt.modejm??0,1);
 for(const[a,b]of[[bias+0xff09fc,TDGLOBAL],[TDGLOBAL,TCLASS],[TCLASS+0x5c,TSTATIC],[TSTATIC,opt.wrongSingleton?OTHER:TD],[bias+0xff2068,MGLOBAL],[MGLOBAL,MCLASS],[MCLASS+0x5c,MSTATIC],[MSTATIC,MODE]])put(a,b);
 put(bias+0x1001500,opt.missingTDInit?0:1,1);put(bias+0x1001e32,opt.missingModeInit?0:1,1);
 put(GR+0x50,HP);put(GR+0x4c,FD);/* Intentionally no HP/FDS pointee memory: raw identity tokens only. */
 if(!opt.disabled)for(const[o,v]of[[O.MAGIC,g.MAGIC],[O.BOOT,opt.boot??201],[O.TD,opt.noManager?0:TD],[O.GR,GR],[O.HP,HP],[O.FDS,FD],[O.ROUND,1],[O.BIRTH,11]])write(o,v);
 function invoke(n,{a=0,b=0,frame=100,td=TD,gr=GR,origFlags=0xa80f0000}={}){
  const loc=g.sites.find(p=>p.name===n);need(loc,"unknown role");
  const site=loc.site,R=Array.from({length:16},(_,i)=>(0x12745678+i*0x1020304)>>>0),V=Array.from({length:32},(_,i)=>(0x3f200000+i*0x80)>>>0);
  R[13]=stack;R[11]=stack+24;R[14]=bias+0x434004;let oldPush=false;
  if(n==="td_frame"){R[8]=td;R[0]=frame;}
  else if(n==="gr_frame"){R[4]=gr;R[0]=frame;}
  else{R[0]=a;R[1]=b;oldPush=true;}
  const rawR=R.slice(),rawV=V.slice();const done=site+4+bias;
    function exec(patched){
      const code=new Map([[site+bias,oldWords.get(site)]]);if(patched){code.set(site+bias,loc.word);g.block.words.forEach((w,i)=>code.set(g.block.base+bias+i*4,w));}
      let regs=rawR.slice(),v=rawV.slice(),flags=origFlags>>>0,pc=site+bias,frames=new Map(mem),writes=[];
      const rd=(addr,n=4)=>{addr>>>=0;if(n===4&&code.has(addr))return code.get(addr);let z=0;for(let i=0;i<n;i++){need(frames.has(addr+i),"uninitialized read "+addr.toString(16)+" at "+site.toString(16));z+=frames.get(addr+i)*2**(8*i);}return z>>>0;};
      const wr=(addr,x,n=4)=>{addr>>>=0;const region=addr>=RW&&addr+n<=RW+256?"private":addr>=stack-64&&addr+n<=stack?"stack":"foreign";need(region!=="foreign","observer nonprivate store "+addr.toString(16));writes.push([addr,n,region]);for(let i=0;i<n;i++)frames.set(addr+i,x>>>(8*i)&255);};
      const cmp=(x,y)=>{const z=(x-y)>>>0;flags=((flags&0x0fffffff)|(z&0x80000000)|(z===0?1<<30:0)|(x>=y?1<<29:0)|(((x^y)&(x^z))>>>31<<28))>>>0;};
      function cc(c){let N=flags>>>31,Z=flags>>>30&1,C=flags>>>29&1,V=flags>>>28&1;switch(c){case 14:return true;case 0:return !!Z;case 1:return !Z;case 2:return !!C;case 3:return !C;case 8:return !!C&&!Z;case 4:return !!N;case 12:return !Z&&N===V;case 13:return !!Z||N!==V;default:throw Error("unsupported cond "+c);}}
      for(let i=0;i<5000;i++){
       if(pc===done){regs[15]=pc;return{regs,v,flags,writes,frames};}
       const here=pc,w=code.get(pc);need(w!==undefined,"unmapped exact site continuation "+here.toString(16));regs[15]=pc+8;pc+=4;
       const c=w>>>28,N=w>>>16&15,D=w>>>12&15;if(!cc(c))continue;
       if((w>>>25&7)===5){need(!(w&0x1000000),"unexpected wrapper call");pc=(here+8+((w<<8)>>6))>>>0;continue;}
       if(((w&0xffff0000)>>>0)===0xe92d0000){const l=Array.from({length:16},(_,j)=>j).filter(j=>w>>>j&1);regs[13]-=4*l.length;for(const[i,j]of l.entries())wr(regs[13]+4*i,regs[j]);continue;}
       if(((w&0xffff0000)>>>0)===0xe8bd0000){const l=Array.from({length:16},(_,j)=>j).filter(j=>w>>>j&1),sp=regs[13];for(const[i,j]of l.entries())regs[j]=rd(sp+4*i);regs[13]=sp+4*l.length;if(l.includes(15))pc=regs[15];continue;}
       if(w===0xe10f3000){regs[3]=flags;continue;}if(w===0xe128f003){flags=((flags&0x07ffffff)|(regs[3]&0xf8000000))>>>0;continue;}
       if(((w&0x0ff00000)>>>0)===0x03000000){regs[D]=((w>>>4)&0xf000)|(w&0xfff);continue;}
       if((w>>>26&3)===1){need((w&0x01000000)&&!(w&0x02000000)&&!(w&0x00200000),"address mode");const a=(regs[N]+(w&4095)*(w&0x00800000?1:-1))>>>0,n=w&0x400000?1:4;if(w&0x100000)regs[D]=rd(a,n);else wr(a,regs[D],n);continue;}
       need((w>>>26&3)===0,"unsupported native or wrapper instruction");
       const rot=(w>>>8&15)*2,imm=w&255,opnd=w&0x02000000?((imm>>>rot)|(imm<<(32-rot)))>>>0:regs[w&15];if(!(w&0x02000000))need(!(w&0xff0),"unexpected register shift");const op=w>>>21&15;
       if(op===13)regs[D]=opnd;else if(op===4)regs[D]=(regs[N]+opnd)>>>0;else if(op===10)cmp(regs[N],opnd);else throw Error("unsupported data op "+op);
      }
      throw Error("native-site fixture budget");
    }

 const b0=exec(false),c=exec(true);need(compare(b0.regs,c.regs)&&compare(b0.v,c.v)&&b0.flags===c.flags,"ABI changed "+n);abi++;invocations++;
 if(oldPush){const sp=b0.regs[13];for(let i=sp;i<stack;i++)need(b0.frames.get(i)===c.frames.get(i),"original pushed frame differs");}
 need(c.writes.every(x=>x[2]==="stack"||x[2]==="private"),"write boundary");bounds++;
 for(let i=0;i<256;i++)put(RW+i,c.frames.get(RW+i),1);
 need(read(O.SCENE_READY)===0&&read(O.ORIGIN_TIME_VALID)===0,"raw witness promoted");
 return {privateWrites:c.writes.filter(x=>x[2]==="private").length};
 }
 return{read,write,invoke,put,get,GR,HP,FD,TD,OTHER,MODE,TSTATIC};}
 function scene(m,prev=10,next=20){m.invoke("active",{a:prev,b:next});}
 function frames(m,f=100){m.invoke("td_frame",{frame:f});m.invoke("gr_frame",{frame:f});need(m.read(O.TD_VALID)===1&&m.read(O.GR_VALID)===1&&m.read(O.TD_FRAME)===f&&m.read(O.GR_FRAME)===f&&m.read(O.TD_SCENE_SEQ)===m.read(O.SCENE_SEQ)&&m.read(O.GR_SCENE_SEQ)===m.read(O.SCENE_SEQ),"missing frame stamp");}
 function invalid(m){need(m.read(O.TD_VALID)===0&&m.read(O.GR_VALID)===0,"stale frame remains");}
 function poisoned(m){need(m.read(O.POISON)===1,"missing poison");invalid(m);}
 function sc(n,fn){const m=fn();reports.push([bias,n,m.read(O.SCENE_SEQ),m.read(O.TD_VALID),m.read(O.GR_VALID),m.read(O.POISON)]);}
 sc("unarmed",()=>{const m=machine({disabled:true});for(const n of g.sites.map(p=>p.name))need(m.invoke(n,{a:10,b:20}).privateWrites===0,"unarmed write");return m;});
 sc("no-boot",()=>{const m=machine({boot:0});for(const n of g.sites.map(p=>p.name))need(m.invoke(n).privateWrites===0,"bootless write");return m;});
 sc("frame-without-scene-event",()=>{const m=machine();m.invoke("td_frame");m.invoke("gr_frame");invalid(m);need(m.read(O.SCENE_SEQ)===0,"invented scene");return m;});
 sc("load-is-not-active",()=>{const m=machine();m.invoke("loaded",{a:20,b:0});m.invoke("td_frame");invalid(m);need(m.read(O.ACTIVE_OBSERVED)===0&&m.read(O.EVENT_A)===20,"load conflated active");return m;});
 sc("active-and-both-frames",()=>{const m=machine();scene(m);frames(m);need(m.read(O.GR_BIRTH)===11&&m.read(O.GR_ROUND)===1&&m.read(O.GR_WITNESS)===GR&&m.read(O.TD_WITNESS)===TD&&m.read(O.GR_HP_WITNESS)===HP&&m.read(O.GR_FDS_WITNESS)===FD,"raw owner mismatch");need(m.read(O.TD_RECEIPT)===1&&m.read(O.GR_RECEIPT)===2,"receipt sequence");return m;});
 sc("negative-scene-handle-raw",()=>{const m=machine();scene(m,0xffffffff,0xfffffff0);frames(m,0);need(m.read(O.ACTIVE_RAW)===0xfffffff0&&m.read(O.GLOBAL_FRAME_VALID)===1,"signed scene handle/zero frame mishandled");return m;});
 sc("unknown-zero-scene",()=>{const m=machine();scene(m,10,0);m.invoke("td_frame");invalid(m);need(m.read(O.ACTIVE_OBSERVED)===0,"zero active promoted");return m;});
 sc("same-scene-change-not-new-proof",()=>{const m=machine();scene(m);frames(m);scene(m,20,20);invalid(m);m.invoke("td_frame");invalid(m);need(m.read(O.SCENE_SEQ)===2,"same callback generation lost");return m;});
 sc("unload-active",()=>{const m=machine();scene(m);frames(m);m.invoke("unloaded",{a:20,b:0xdeadbeef});m.invoke("td_frame",{frame:101});invalid(m);need(m.read(O.ACTIVE_RAW)===0&&m.read(O.EVENT_B)===0,"unload argument or active wrong");return m;});
 sc("unload-other-invalidates",()=>{const m=machine();scene(m);frames(m);m.invoke("unloaded",{a:99,b:7});invalid(m);need(m.read(O.ACTIVE_RAW)===20&&m.read(O.SCENE_SEQ)===2,"other unload clobber");return m;});
 sc("loaded-after-active-invalidates",()=>{const m=machine();scene(m);frames(m);m.invoke("loaded",{a:20,b:0});invalid(m);frames(m,101);need(m.read(O.ACTIVE_EVENT)===1&&m.read(O.SCENE_SEQ)===2,"misrepresented load order");return m;});
 sc("same-handle-reuse-new-event",()=>{const m=machine();scene(m);frames(m);m.invoke("unloaded",{a:20});m.invoke("loaded",{a:20,b:0});scene(m,10,20);frames(m,102);need(m.read(O.SCENE_SEQ)===4&&m.read(O.GR_SCENE_SEQ)===4,"scene reused previous epoch");return m;});
 sc("positive-frame-jump-no-ms",()=>{const m=machine();scene(m);frames(m);frames(m,10000);need(m.read(O.GLOBAL_FRAME)===10000,"jump retained old frame");return m;});
 sc("same-frame-order-independent",()=>{const m=machine();scene(m);m.invoke("gr_frame",{frame:222});m.invoke("td_frame",{frame:222});need(m.read(O.GR_RECEIPT)===1&&m.read(O.TD_RECEIPT)===2,"receipt/order inferred");return m;});
 sc("different-frames-not-equated",()=>{const m=machine();scene(m);m.invoke("td_frame",{frame:100});m.invoke("gr_frame",{frame:101});need(m.read(O.TD_FRAME)===100&&m.read(O.GR_FRAME)===101,"nonmatching frames collapsed");return m;});
 sc("backward-frame",()=>{const m=machine();scene(m);frames(m);m.invoke("td_frame",{frame:99});poisoned(m);return m;});
 sc("backward-across-scene-without-new-boot",()=>{const m=machine();scene(m);frames(m);scene(m,20,21);m.invoke("td_frame",{frame:1});poisoned(m);return m;});
 sc("signed-frame-wrap",()=>{const m=machine();scene(m);frames(m,0x7fffffff);m.invoke("td_frame",{frame:0x80000000});poisoned(m);return m;});
 sc("negative-first-frame",()=>{const m=machine();scene(m);m.invoke("gr_frame",{frame:0xffffffff});poisoned(m);return m;});
 sc("scene-sequence-wrap",()=>{const m=machine();scene(m);frames(m);m.write(O.SCENE_SEQ,0xffffffff);scene(m,20,21);poisoned(m);return m;});
 sc("frame-receipt-wrap",()=>{const m=machine();scene(m);frames(m);m.write(O.RECEIPT_SEQ,0xffffffff);m.invoke("td_frame",{frame:101});poisoned(m);return m;});
 sc("boot-changed-without-rearm",()=>{const m=machine();scene(m);frames(m);m.write(O.BOOT,202);scene(m,20,21);poisoned(m);return m;});
 sc("zeroed-boot-after-stamp",()=>{const m=machine();scene(m);frames(m);m.write(O.BOOT,0);m.invoke("td_frame",{frame:101});poisoned(m);return m;});
 sc("unknown-configured-manager",()=>{const m=machine({noManager:true});scene(m);m.invoke("td_frame");m.invoke("gr_frame");invalid(m);return m;});
 sc("other-manager-and-controller",()=>{const m=machine();scene(m);m.invoke("td_frame",{td:OTHER});m.invoke("gr_frame",{gr:OTHER});invalid(m);need(m.read(O.RECEIPT_SEQ)===0,"foreign callback stamped");return m;});
 sc("manager-singleton-mismatch",()=>{const m=machine({wrongSingleton:true});scene(m);m.invoke("td_frame");invalid(m);return m;});
 sc("metadata-uninitialized",()=>{const m=machine({missingTDInit:true});scene(m);m.invoke("td_frame");invalid(m);return m;});
 sc("mode-changed-after-stamp",()=>{const m=machine();scene(m);frames(m);m.put(MODE+0x10,7);m.invoke("td_frame",{frame:101});invalid(m);return m;});
 sc("manager-ended",()=>{const m=machine();scene(m);frames(m);m.put(TD+0xb9,1,1);m.invoke("gr_frame",{frame:101});invalid(m);return m;});
 sc("actor-cache-unknown",()=>{const m=machine();scene(m);frames(m);m.put(GR+0x50,0);m.invoke("gr_frame",{frame:101});invalid(m);return m;});
 sc("actor-sensor-mismatch",()=>{const m=machine();scene(m);frames(m);m.put(GR+0x4c,OTHER);m.invoke("gr_frame",{frame:101});invalid(m);return m;});
 sc("raw-stamp-does-not-assert-death-state",()=>{const m=machine();scene(m);frames(m);m.put(HP+0x10,1,1);m.invoke("gr_frame",{frame:101});need(m.read(O.GR_VALID)===1&&m.read(O.SCENE_READY)===0,"raw clock incorrectly tied to health");return m;});
 sc("raw-stamp-no-dereference-dead-cache",()=>{const m=machine();scene(m);frames(m);m.put(HP+0xc,0xffffffff);m.invoke("gr_frame",{frame:101});need(m.read(O.GR_VALID)===1&&m.read(O.SCENE_READY)===0,"raw timestamp incorrectly asserted life");return m;});
 sc("actor-no-birth-token",()=>{const m=machine();m.write(O.BIRTH,0);scene(m);m.invoke("gr_frame");invalid(m);return m;});
 for(const k of ["TD","GR","HP","FDS","ROUND","BIRTH"])sc("configuration-mutated-"+k,()=>{const m=machine();scene(m);frames(m);m.write(O[k],m.read(O[k])+1);m.invoke("td_frame",{frame:101});poisoned(m);return m;});
 // All flags families including GE; both disabled and qualifying conditional paths.
 for(let nzcvq=0;nzcvq<32;nzcvq++)for(const ge of[0,5,10,15]){
  const f=(nzcvq*0x08000000+ge*0x10000)>>>0,m=machine(),off=machine({disabled:true});
  m.invoke("active",{a:10,b:20,origFlags:f});m.invoke("td_frame",{frame:123,origFlags:f});m.invoke("gr_frame",{frame:123,origFlags:f});m.invoke("loaded",{a:20,origFlags:f});m.invoke("unloaded",{a:20,origFlags:f});
  for(const n of g.sites.map(s=>s.name))off.invoke(n,{a:10,b:20,origFlags:f});flagFamilies++;
 }
}
return{histories:reports.length,flagFamilies,invocations,abi,bounds,reports};
}
const sha=x=>crypto.createHash("sha256").update(x).digest("hex");
function verifyRanges(ranges){const out={};for(const q of manifest.source_ranges){const h=ranges[q.rva];assert.equal(typeof h,"string","missing exact range "+q.name);assert.match(h,/^[a-f0-9]+$/);const z=Buffer.from(h,"hex");assert.equal(z.length,q.bytes,"range size "+q.name);assert.equal(sha(z),q.sha256,"range hash "+q.name);out[q.rva]=h;}return out;}
function verifyGenerated(g){assert.equal(g.block.hex.length/2,manifest.wrapper_bytes);assert.equal(g.block.instructionBytes,manifest.wrapper_instruction_bytes);assert.equal(sha(Buffer.from(g.block.hex,"hex")),manifest.wrapper_sha256);assert.deepEqual(g.O,manifest.rw_offsets);assert.deepEqual(g.sites.map(({name,site,target})=>({name,site,target})),manifest.sites.map(q=>({name:q.name,site:q.rva,target:q.wrapper_rva})));}
function verifyClock(source){const get=(addr)=>{const q=manifest.source_ranges.find(q=>addr>=q.rva&&addr+4<=q.rva+q.bytes);assert(q);return Buffer.from(source[q.rva],"hex").readUInt32LE(addr-q.rva);};const target=(at,w)=>((at+8+((w<<8)>>6))>>>0);for(const[a,b]of [[0x4fa270,0x431678],[0xd187f8,0x431678],[0xd19830,0x4314c0]]){const w=get(a);assert.equal((w&0x0f000000)>>>0,0x0b000000);assert.equal(target(a,w),b);}const timeMethods=new Set([0x431430,0x431478,0x4314c0,0x431508,0x431550,0x431598,0x4315e0,0x431628,0x431678,0x4316c0]);for(const q of manifest.source_ranges.filter(q=>q.name.startsWith("fdis_"))){const data=Buffer.from(source[q.rva],"hex");for(let j=0;j<data.length;j+=4){const w=data.readUInt32LE(j);if((w&0x0f000000)===0x0b000000)assert(!timeMethods.has(target(q.rva+j,w)),"unexpected direct time call in sensor");}}for(const s of manifest.sites){const q=manifest.source_ranges.find(q=>s.rva>=q.rva&&s.rva+4<=q.rva+q.bytes);const h=Buffer.from(source[q.rva],"hex");assert.equal(sha(h.subarray(s.rva-q.rva,s.rva-q.rva+4)),s.original_displaced_sha256);}}
function runRanges(privateRanges){const source=verifyRanges(privateRanges),g=buildContext();verifyGenerated(g);verifyClock(source);const q=manifest.source_ranges[0],i=source[q.rva];let refusal=0;for(const h of [undefined,i.slice(0,-2),(i.slice(0,2)==="00"?"01":"00")+i.slice(2)]){const copy={...source,[q.rva]:h};assert.throws(()=>verifyRanges(copy));refusal++;}const mutant={...g,block:{...g.block,hex:(g.block.hex[0]==="0"?"1":"0")+g.block.hex.slice(1)}};assert.throws(()=>verifyGenerated(mutant));refusal++;const result=testContext(g,source);const {reports,...summary}=result;return {...summary,tampered_fixture_refusals:refusal,clock_direct_call_checks:3,no_direct_time_read_sensor_ranges:3,origin_time_valid:false,scene_ready:false,internal_game_hook_applied:false,game_or_android_run:false,wrapper_sha256:manifest.wrapper_sha256};}
function sourceFromFile(path){const bytes=fs.readFileSync(path);assert.equal(bytes.length,manifest.original_native_bytes,"wrong source length");assert.equal(sha(bytes),manifest.original_native_sha256,"wrong original library");return Object.fromEntries(manifest.source_ranges.map(q=>[q.rva,bytes.subarray(q.rva,q.rva+q.bytes).toString("hex")]));}
if(require.main===module){assert.equal(process.argv.length,3,"supply authorized original ELF path; read-only fixture source");console.log(JSON.stringify(runRanges(sourceFromFile(process.argv[2])),null,2));}
module.exports={runRanges,sourceFromFile};
