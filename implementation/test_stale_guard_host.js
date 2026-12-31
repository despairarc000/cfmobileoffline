'use strict';
// The deliberately small A32 interpreter executes the actual encoded guard and original
// selector/reload instructions; engine/player-reference/coroutine boundaries are fixtures.
function verify(guard,gohex){
const L={go:0xd18fd0,site:0xd19130,after:0xd19134,reload:0xd19038,exit:0xd19070,precheck:0xd19084,guard:guard.base};
const U=0xffffffff,bit=(n,x)=>(n>>>x)&1,ok=(x,s)=>{if(!x)throw Error(s)};
const window=Buffer.from(gohex,'hex'); const stockWords=Array.from({length:window.length/4},(_,i)=>window.readUInt32LE(i*4));
const BASE=0x820000,FD=0x830000,HP=0x840000,TD=0x850000,MODE=0x860000,TDGLOBAL=0x870000,TCLASS=0x880000,TSTATIC=0x890000,MGLOBAL=0x8a0000,MCLASS=0x8b0000,MSTATIC=0x8c0000,STACK=0xb00000;
const validNulls=["sensor","health","ownerSensor","ownerTD","tdInit","tdSlot","tdGlobal","tdClassStatic","tdSingleton","modeInit","modeSlot","modeGlobal","modeClassStatic","modeSingleton"];
function run(s,patch,bias){
 let m=new Map,code=new Map,dispatches=[],memWrites=[],gateTraces=[],calls=0;
 const put=(a,v,n=4)=>{for(let i=0;i<n;i++)m.set((a+i)>>>0,v>>>8*i&255);};
 for(let i=0;i<stockWords.length;i++)code.set(bias+L.go+i*4,stockWords[i]);
 if(patch){code.set(bias+L.site,guard.siteWord);guard.words.forEach((w,i)=>code.set(bias+guard.base+i*4,w));}
 function get(a,n=4){a>>>=0;if(n===4&&code.has(a))return code.get(a);let v=0;for(let i=0;i<n;i++){ok(m.has(a+i),`unmapped ${a.toString(16)} +${i}`);v+=m.get(a+i)*2**(8*i);}return v>>>0;}
 const B=BASE+bias,F=FD+bias,H=HP+bias,T=TD+bias,M=MODE+bias;
 const a=s.bad;
 function absent(n,x){return a===n?0:x;}
 for(const [t,v,nb]of[[B+0x6d,s.busy,1],[B+0x6c,s.ready,1],[B+0x64,s.ammo,4],[B+0x4c,absent("sensor",F),4],[B+0x50,absent("health",H),4],[B+0x2c,s.state,4],[F+0x1c,s.B,1],[F+0x1d,s.P,1],[F+0x24,s.sd,1],[H+0x0c,s.hp,4],[H+0x10,s.over,1],[H+0x30,absent("ownerSensor",a==="foreignSensor"?F+0x100:F),4],[H+0x20,absent("ownerTD",a==="foreignTD"?T+0x1000:T),4],[T+0xa4,s.jm,1],[T+0xbb,s.cleanup,1],[T+0xb9,s.ending,1],[M+0xc,s.modejm,1],[M+0x10,s.mode,4],
 [bias+0x1001500,a==="tdInit"?0:1,1],[bias+0x1001e32,a==="modeInit"?0:1,1],
 [bias+0xff09fc,absent("tdSlot",bias+TDGLOBAL),4],[bias+TDGLOBAL,absent("tdGlobal",bias+TCLASS),4],[bias+TCLASS+0x5c,absent("tdClassStatic",bias+TSTATIC),4],[bias+TSTATIC,absent("tdSingleton",T),4],
 [bias+0xff2068,absent("modeSlot",bias+MGLOBAL),4],[bias+MGLOBAL,absent("modeGlobal",bias+MCLASS),4],[bias+MCLASS+0x5c,absent("modeClassStatic",bias+MSTATIC),4],[bias+MSTATIC,absent("modeSingleton",M),4]])put(t,v,nb);
 // Prior replay's fixture metadata-handle labels; original selector supplies coroutine names.
 const ids=new Map();
 for(const[load,second,label,slot]of [[0xd19168,0xd1916c,"player",0xa20000],[0xd19174,0xd19178,"bot",0xa30000],[0xd19058,0xd19060,"reload",0xa40000]]){const literal=bias+load+8+(code.get(bias+load)&4095);const got=(bias+second+8+get(literal))>>>0;put(got,bias+slot);put(bias+slot,bias+slot+4);ids.set(bias+slot+4,label);}
 const R=Array.from({length:16},(_,i)=>(0x76543210+i*0x1020304)>>>0);R[4]=B;R[13]=STACK+bias;R[14]=0x9abcdef0;
 const entrySP=R[13];let Fg=(s.flags??0x88000000)>>>0,pc=bias+0xd1902c,halt="return",entered=null,exited=null,guarded=false;
 const flagsSub=(x,y)=>{const v=(x-y)>>>0;Fg=(Fg&0x0fffffff)|((v&0x80000000)>>>0)|(v===0?1<<30:0)|(x>=y?1<<29:0)|(((((x^y)&(x^v))>>>31)&1)<<28);Fg>>>=0;};
 function cond(c){if(c===14)return true;if(c===0)return bit(Fg,30);if(c===1)return !bit(Fg,30);if(c===11)return bit(Fg,31)!==bit(Fg,28);throw Error("unsupported condition "+c);}
 const snap=()=>({r:R.slice(0,15),flags:Fg});
 const fixedSP=entrySP;
 for(let step=0;step<200;step++){
  if(pc===bias+L.exit){return {dispatches,entered,exited,guarded,halt,memWrites,calls,fields:[get(B+0x64),get(B+0x6c,1),get(B+0x6d,1)]};}
  if(pc===bias+L.precheck){pc=bias+(s.valid?L.site:L.reload);continue;}
  if(pc===bias+L.site){entered=snap();}
  if(patch&&entered&&!exited&&(pc===bias+L.after||pc===bias+L.reload)){exited=snap();guarded=pc===bias+L.reload;}
  if(!patch&&entered&&!exited&&pc===bias+L.after)exited=snap();
  const here=pc,w=code.get(pc);ok(w!==undefined,"outside method/wrapper");R[15]=pc+8;pc+=4;const c=w>>>28,n=w>>>16&15,d=w>>>12&15;
  if(!cond(c))continue;
  if((w>>>25&7)===5){const dest=(here+8+((w<<8)>>6))>>>0;if(w&0x1000000){calls++;if(dest===bias+0x25da5c){halt="stock-null-guard";return {dispatches,entered,exited,guarded,halt,memWrites,calls};}
    ok(dest===bias+0x583ea0&&ids.has(R[1]),"unexpected native call");const lab=ids.get(R[1]);dispatches.push(lab);if(s.first&&lab!=="reload"){put(B+0x64,get(B+0x64)-1);put(B+0x6d,1,1);}continue;}pc=dest;continue;}
  if(((w&0xffff0000)>>>0)===0xe92d0000){let list=[];for(let j=0;j<16;j++)if(w>>>j&1)list.push(j);R[13]-=4*list.length;for(let [i,j]of list.entries()){const addr=R[13]+4*i;ok(addr>=fixedSP-32&&addr<fixedSP,"unexpected store");put(addr,R[j]);memWrites.push(addr);}continue;}
  if(((w&0xffff0000)>>>0)===0xe8bd0000){let list=[];for(let j=0;j<16;j++)if(w>>>j&1)list.push(j);for(let [i,j]of list.entries())R[j]=get(R[13]+4*i);R[13]+=4*list.length;continue;}
  if(w===0xe10f3000){R[3]=Fg;continue;}if(w===0xe128f003){Fg=((Fg&0x07ffffff)|(R[3]&0xf8000000))>>>0;continue;}
  if((w&0x0ff000f0)===0x01d000b0){R[d]=get(R[n]+(((w>>>4)&0xf0)|(w&15)),2);continue;}
  if((w>>>26&3)===1){ok((w&0x01100000)===0x01100000&&(w&0x00800000)&&!(w&0x00200000),"not supported ldr");const off=w&0x02000000?R[w&15]:w&4095;if(w&0x02000000)ok(!(w&0xff0),"shifted address");R[d]=get((R[n]+off)>>>0,w&0x400000?1:4);continue;}
  ok((w>>>26&3)===0,"unknown op "+here.toString(16)+" "+w.toString(16));let operand;if(w&0x02000000){const rot=(w>>>8&15)*2,v=w&255;operand=((v>>>rot)|(v<<(32-rot)))>>>0;}else if(w&0xff0){ok((w>>>5&3)===2&&(w>>>7&31)===31&&!(w&16),"shift");operand=R[w&15]>>31>>>0;}else operand=R[w&15];let op=w>>>21&15;
  if(op===0)R[d]=(R[n]&operand)>>>0;else if(op===4)R[d]=(R[n]+operand)>>>0;else if(op===10)flagsSub(R[n],operand);else if(op===13)R[d]=operand;else throw Error("unsupported op "+op);
 }
 throw Error("instruction limit");
}
function expectedGuard(s){return !s.B&&!s.P&&s.state===1&&s.mode===1&&!s.modejm&&!s.jm&&!s.cleanup&&!s.ending&&s.hp>=1&&!s.over&&!s.bad}
const defaultS={B:0,P:0,sd:0,state:1,mode:1,modejm:0,jm:0,cleanup:0,ending:0,hp:100,over:0,bad:null,ammo:1,busy:0,ready:1,valid:true,first:true};
let cases=0,changes=0,matched=0,guardEntries=0,owing=0,fromZero=0,abi=0,missGuards=0;
function check(s,bias,index){
 const base=run(s,false,bias),candidate=run(s,true,bias);
 const qualifies=expectedGuard(s)&&!s.busy&&s.ready&&s.valid;
 ok(candidate.guarded===!!qualifies,`incorrect branch ${JSON.stringify(s)}`);
 if(base.entered){guardEntries++;ok(candidate.entered&&candidate.exited,"missing wrapper trace");const target=qualifies?base.entered:base.exited;ok(JSON.stringify(candidate.exited)===JSON.stringify(target),"ABI/register/flags differing");abi++;ok(candidate.memWrites.length===8&&new Set(candidate.memWrites).size===8,"unbalanced or out-of-frame stores");}
 else ok(!candidate.entered&&candidate.memWrites.length===0,"early bypass changed");
 if(qualifies){ok(base.dispatches[0]==="bot"&&candidate.dispatches.every(x=>x==="reload"),"stock vs corrected");changes++;if(s.ammo<0){ok(candidate.dispatches.includes("reload"),"lost owed reload");owing++;}if(s.ammo===0&&s.first){ok(base.dispatches.includes("reload")&&!candidate.dispatches.includes("reload"),"zero ammo difference");fromZero++;}}
 else{ok(JSON.stringify(base.dispatches)===JSON.stringify(candidate.dispatches)&&base.halt===candidate.halt,"unexpected behavior");matched++;if(s.bad)missGuards++;}
 if(!qualifies&&base.fields)ok(JSON.stringify(base.fields)===JSON.stringify(candidate.fields),"fallback fields");
 cases++;
}
for(const bias of [0,0x40000000])for(const B of[0,1])for(const P of[0,1])for(const sd of[0,1])for(const state of[0,1,2])for(const mode of[1,7,8,4])for(const ammo of[-1,0,1])for(const busy of[0,1])for(const ready of[0,1])for(const valid of[false,true])for(const first of[false,true]){
 const flags=((cases%32)<<27)>>>0;check({...defaultS,B,P,sd,state,mode,ammo,busy,ready,valid,first,flags},bias,cases);
}
const controls=[...validNulls,"foreignSensor","foreignTD"].map(bad=>({bad}));
controls.push({hp:0},{hp:-99},{over:1},{modejm:1},{jm:1},{cleanup:1},{ending:1},{mode:0},{mode:2},{state:-1},{B:2},{P:2});
for(const bias of [0,0x40000000])for(const ctl of controls)for(const flags of [0,0xf8000000])for(const ammo of[-1,0,3])for(const sd of[0,1]){check({...defaultS,...ctl,flags,ammo,sd},bias,cases);}
return {scenarioPairs:cases,changes,matched,guardEntries,owIndependentlyReload:owing,zeroCausedReloadRemoved:fromZero,ABIcomparisons:abi,unknownScopeFallbacks:missGuards,guardBytes:guard.words.length*4,loadBiases:[0,0x40000000],actualEncodedGuardExecuted:true,actualOriginalSelectorExecuted:true,engineBoundariesMocked:true};
}

const fs=require('node:fs');
const crypto=require('node:crypto');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function checkedManifest(g) {
  const b=Buffer.from(g.hex,'hex');
  if (b.length!==380 || sha(b)!=='ca58dafba70a4011753997a49b5efc805612026e7bae45639f2a36d9dc797593' ||
      g.words.length*4!==b.length || !g.words.every((x,i)=>x===b.readUInt32LE(i*4)) ||
      g.siteWord!==0xea0da132 || g.base!==0x1081600) throw Error('wrong authored guard');
  return g;
}
function readWindow(full,manifest){
  if (full.length!==16776768 || sha(full)!=='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e' ||
      full.subarray(0,6).toString('hex')!=='7f454c460101'||full.readUInt16LE(18)!==40) throw Error('wrong complete original native');
  const off=full.readUInt32LE(28),size=full.readUInt16LE(42),num=full.readUInt16LE(44);
  if(size!==32||!num||num>256||off+size*num>full.length)throw Error('ELF program headers');
  const programs=Array.from({length:num},(_,i)=>Array.from({length:8},(_,j)=>full.readUInt32LE(off+i*size+j*4)));
  let result=null;
  for(const [start,end,expected]of manifest.original_ranges){
    const p=programs.filter(x=>x[0]===1&&(x[6]&1)&&x[2]<=start&&end<=x[2]+x[4]&&x[4]<=x[5]&&x[1]+x[4]<=full.length);
    if(p.length!==1)throw Error('ambiguous range');
    const b=full.subarray(p[0][1]+start-p[0][2],p[0][1]+end-p[0][2]);
    if(sha(b)!==expected)throw Error('original method hash');
    if(start===0xd18fd0)result=b;
  }
  if(!result||sha(result)!=='71e5a8afed2580bb8b258835e0fdc6ebb6e6bf09b90224212703446227c646d5'||
      sha(result.subarray(0xd19130-0xd18fd0,0xd19134-0xd18fd0))!==manifest.expected_original_word_sha256)
    throw Error('original selector anchor mismatch');
  return result;
}
if(require.main===module){
  if(process.argv.length!==3)throw Error('Usage: node test_stale_guard_host.js PATH_TO_ORIGINAL_NATIVE');
  const manifest=checkedManifest(JSON.parse(fs.readFileSync(__dirname+'/stale-guard-manifest.json','utf8')));
  const original=readWindow(fs.readFileSync(process.argv[2]),manifest);
  console.log(JSON.stringify(verify(manifest,original.toString('hex')),null,2));
}
module.exports={checkedManifest,readWindow,verify};
