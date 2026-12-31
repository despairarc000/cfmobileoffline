import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {assemble,wordBytes,semanticStockGate,SITE,ADMITTED,EPILOGUE,DEATH,CODE,TDSS_SLOT,SOURCE_SITE_SHA,BRANCH_SHA,GUARD_SHA} from './death_gate_recipe.mjs';
// The emulator runs encoded A32 words and a synthetic memory map. The gate word is generated from reviewed branch semantics, not stored vendor bytes. It does not run Unity or execute original code at its transfer endpoints.
export function simulate(c,opt){
const {ins,base,hook}=opt;const started=SITE,off=c.bias??0;const origWord=semanticStockGate();const own=0x50002000,health=0x50003000,nav=0x50004000,aim=0x50005000,fd=0x50006000,td=0x50007000,td2=0x50008000,holder=0x50009000,type=0x5000a000,fields=0x5000b000,otherFd=0x5000c000,sp=c.sp??0x60001000;let R=new Uint32Array(16),flags=c.psr>>>0,mem=new Map(),readTrace=[],writeTrace=[],trace=[],slot=TDSS_SLOT+off,steps=0;
for(let i=0;i<15;i++)R[i]=(0x91000000+i*0x15201+(c.seed??0)*0xa6f01)>>>0;R[4]=own;R[13]=sp;R[15]=started+off;
const before=Array.from(R.slice(0,15)),status=flags,wm=(a,v,z)=>{for(let j=0;j<z;j++)mem.set(a+j,(v>>>(8*j))&255)},rm=(a,z)=>{let x=0;for(let i=0;i<z;i++){if(!mem.has(a+i))throw Error("unmodeled read "+a.toString(16));x|=mem.get(a+i)<<(8*i);}readTrace.push([a,z]);return x>>>0};
const map=(a,v,z=4)=>wm(a,v,z);
map(own+0x50,c.hpNull?0:health);map(own+0xc,c.navNull?0:nav);map(own+0x48,c.aimNull?0:aim);map(own+0x4c,c.ownerFdNull?0:fd);
map(health+0xc,c.hp>>>0);map(health+0x10,c.over,1);map(health+0x30,c.fdNull?0:c.fdMismatch?otherFd:fd);map(health+0x20,c.tdNull?0:td);
map(slot,c.gotNull?0:holder);map(holder,c.holderNull?0:type);map(type+92,c.staticNull?0:fields);map(fields,c.currentNull?0:c.tdMismatch?td2:td);
map(td+0xa4,c.mode,1);map(td+0xbb,c.clean,1);for(let i=-64;i<64;i++)map(sp+i,(i+129)&255,1);
let stackBefore=Array.from(mem.entries()).filter(([a])=>a>=sp);
const D=Array.from({length:32},(_,i)=>0x9911220000000000n+BigInt(i)),D0=D.map(String);const rv=(j,pc)=>j===15?(pc+8)>>>0:R[j];const N=0x80000000,Z=0x40000000,C=0x20000000,V=0x10000000;
const cond=n=>{let a=!!(flags&N),z=!!(flags&Z),c=!!(flags&C),v=!!(flags&V);return [z,!z,c,!c,a,!a,v,!v,c&&!z,!c||z,a===v,a!==v,!z&&a===v,z||a!==v,true,false][n]};
const cmp=(a,b)=>{a>>>=0;b>>>=0;let r=(a-b)>>>0;flags=((flags&0x0fffffff)|(r&N)|(r===0?Z:0)|(a>=b?C:0)|(((a^b)&(a^r)&N)?V:0))>>>0;};
let pc=started+off,endpoints=[0xd18824,0xd1881c,0xd18940].map(x=>x+off);
while(!endpoints.includes(pc)&&steps++<250){R[15]=pc;let at=pc-off,w=at===started?(c.stock?origWord:hook):(at>=base&&at<base+4*ins.length?ins[(at-base)/4]:null);if(w===null||w===undefined)throw Error("instruction missing "+at.toString(16));trace.push(at);if(!cond(w>>>28)){pc+=4;continue;}let k=w>>>25&7,rn=w>>>16&15,rd=w>>>12&15;
if(k===5){if(w&(1<<24))throw Error("unexpected link");pc=(pc+8+((w<<8)>>6))>>>0;continue}
if((w&0x0fbf0fff)===0x010f0000){R[rd]=flags;pc+=4;continue}
if((w&0x0db0fff0)===0x0120f000){const f=R[w&15],fm=w>>>16&15;let mask=(fm&8?0xff000000:0)|(fm&4?0x00ff0000:0)|(fm&2?0x0000ff00:0)|(fm&1?0x000000ff:0);flags=((flags&~mask)|(f&mask))>>>0;pc+=4;continue}
if(k===4){let list=Array.from({length:16},(_,i)=>i).filter(i=>w&(1<<i)),pop=!!(w&(1<<20));if(rn!==13||!(w&(1<<21))||list.includes(15))throw Error("bad mask");if(pop){if((w>>>23&3)!==1)throw Error("bad ldm");list.forEach((j,i)=>R[j]=rm(R[13]+i*4,4));R[13]+=list.length*4;}else{if((w>>>23&3)!==2)throw Error("bad stm");R[13]-=4*list.length;list.forEach((j,i)=>{let a=R[13]+4*i;wm(a,R[j],4);writeTrace.push([a,4]);});}pc+=4;continue}
if((w&0x0ff00000)===0x03000000||(w&0x0ff00000)===0x03400000){const i=((w>>>4)&0xf000)|(w&4095);R[rd]=(w&(1<<22))?((R[rd]&65535)|(i<<16))>>>0:i;pc+=4;continue;}
if((w>>>26&3)===1){if(w&(1<<25)||!(w&(1<<24))||w&(1<<21)||!(w&(1<<20)))throw Error("guard unexpected memory operation");let a=(rv(rn,pc)+(w&(1<<23)?1:-1)*(w&4095))>>>0,z=w&(1<<22)?1:4;R[rd]=rm(a,z);pc+=4;continue;}
if(k===0||k===1){let i;if(k===0){if(w&0xff0)throw Error("guard unexpected shift");i=rv(w&15,pc);}else{let s=(w>>>8&15)*2,m=w&255;i=s?((m>>>s)|(m<<(32-s)))>>>0:m;}const op=w>>>21&15;if(op===10)cmp(rv(rn,pc),i);else if(op===4&&!(w&(1<<20)))R[rd]=(rv(rn,pc)+i)>>>0;else throw Error("guard op unsupported");pc+=4;continue;}throw Error("instruction unsupported");
}
if(steps>=250)throw Error('step limit');
let after=Array.from(R.slice(0,15));let stackOkay=stackBefore.every(([a,n])=>mem.get(a)===n)&&writeTrace.every(([a,z])=>a>=sp-24&&a+z<=sp);
return {dest:pc-off,regOK:JSON.stringify(after)===JSON.stringify(before),flagsOK:flags===status,vfpOK:D.map(String).join()===D0.join(),stackOK:stackOkay,writeTrace,readTrace,trace,onlyScratch:writeTrace.every(([a,z])=>a>=sp-24&&a+z<=sp)};
}
const sha=x=>createHash('sha256').update(x).digest('hex');const guard=assemble(CODE,TDSS_SLOT),m=JSON.parse(readFileSync(new URL('./death_gate_manifest.json',import.meta.url),'utf8'));
assert.equal(sha(wordBytes([semanticStockGate()])),SOURCE_SITE_SHA);assert.equal(sha(wordBytes([guard.hook])),BRANCH_SHA);assert.equal(sha(wordBytes(guard.ins)),GUARD_SHA);assert.equal(guard.n,216);assert.equal(Buffer.from(wordBytes([guard.hook])).toString('hex'),m.authored_branch_hex);assert.equal(Buffer.from(wordBytes(guard.ins)).toString('hex'),m.guard_hex);
let counts={total:0,admitted:0,skipped:0,guarded:0,refused:0,paths:new Set()};
const negatives=[{}, {hpNull:true},{over:0},{over:2},{fdNull:true},{fdMismatch:true},{ownerFdNull:true},{tdNull:true},{gotNull:true},{holderNull:true},{staticNull:true},{currentNull:true},{tdMismatch:true},{mode:1},{mode:255},{clean:1},{clean:255},{navNull:true},{aimNull:true}];
let seen=0;for(let bias of [0,0x03000000,0x07100000])for(let nzcv=0;nzcv<16;nzcv++)for(let statusExtra of [0,0x080f0000,0x08050000])for(let hp of [-2147483648,-5,0,1,2147483647])for(let neg of negatives){let cfg={bias,psr:((nzcv<<28)|statusExtra|0x10)>>>0,hp,over:1,mode:0,clean:0,seed:seen++&63,sp:0x60001000+(seen%4)*8,...neg};let o=simulate({...cfg,stock:true},guard),a=simulate(cfg,guard);const admit=!!(cfg.psr&0x40000000),elig=!admit&&hp<=0&&Object.keys(neg).length===0,target=admit?ADMITTED:elig?DEATH:EPILOGUE;
assert.equal(a.dest,target);assert.ok(a.regOK&&a.flagsOK&&a.stackOK&&a.vfpOK&&a.onlyScratch);assert.equal(o.dest,admit?ADMITTED:EPILOGUE);
if(admit){counts.admitted++;assert.equal(a.readTrace.length,0);assert.equal(a.writeTrace.length,0);assert.equal(a.trace.length,2)}else{counts.skipped++;if(elig)counts.guarded++;else counts.refused++}counts.total++;a.trace.forEach(pc=>counts.paths.add(pc));}
assert.equal(counts.total,13680);assert.equal(counts.admitted,6840);assert.equal(counts.guarded,216);assert.equal(counts.refused,6624);assert.equal(counts.paths.size,55);
const nonadmit={hp:0,over:1,mode:0,clean:0,psr:0x81000010};let broken={...guard,ins:guard.ins.slice()};broken.ins[broken.ins.indexOf(0xe12cf00c)]=0xe1500000;assert.equal(simulate(nonadmit,broken).flagsOK,false);let wrong={...guard,ins:guard.ins.slice()};wrong.ins[0]=(wrong.ins[0]|0x10000000)>>>0;assert.notEqual(simulate({hp:1,over:0,mode:0,clean:0,psr:0x40000010},wrong).dest,ADMITTED);
console.log(JSON.stringify({...counts,paths:counts.paths.size,negative_status:true,negative_admission:true,actual_Android:false}));
