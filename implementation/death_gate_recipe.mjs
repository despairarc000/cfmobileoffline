export function assemble(base,slot,selectorSlot=0xff2068){
let ins=[],labels={},pending=[];const emit=(n)=>ins.push(n>>>0),pc=()=>base+4*ins.length,label=n=>labels[n]=pc(),B=(target,cond=14)=>{pending.push({i:ins.length,cond,target});emit(0);},ldr=(rd,rn,off,byte=false)=>emit(0xe5900000|(byte?1<<22:0)|(rn<<16)|(rd<<12)|off),cmp=(rn,v,imm=true)=>emit((imm?0xe3500000:0xe1500000)|(rn<<16)|v),movh=(rd,value,high)=>emit((high?0xe3400000:0xe3000000)|((value&0xf000)<<4)|(rd<<12)|(value&0xfff));
const aligned=r=>{emit(0xe3100003|(r<<16));B("reject",1);};
const nonnull=r=>{cmp(r,0);B("reject",0);aligned(r);};
B(0xd18824,0); // original admitted PC path, no register or memory changes
emit(0xe92d500f); // save original scratch + lr
emit(0xe10fc000); // preserve APSR through existing user-mode CPSR read
nonnull(4);ldr(0,4,0x50);nonnull(0);
ldr(1,0,0xc);cmp(1,0);B("reject",12); // signed positive hp
ldr(1,0,0x10,true);cmp(1,1);B("reject",1); // existing over exactly true
ldr(1,0,0x30);nonnull(1);
ldr(2,4,0x4c);cmp(2,1,false);B("reject",1); // same cached sensor owner
ldr(1,0,0x20);nonnull(1); // cached current TD
let d=(slot-(pc()+16))>>>0;movh(2,d&65535,false);movh(2,d>>>16,true);emit(0xe08f2002); // add r2,pc,r2 ; pc at third instruction + 8
ldr(2,2,0);nonnull(2); // known static global chain, fail closed
ldr(2,2,0);nonnull(2);
ldr(2,2,92);nonnull(2);
ldr(2,2,0);cmp(2,1,false);B("reject",1); // equality cached/current TD
ldr(3,1,0xA4,true);cmp(3,0);B("reject",1); // respawn only, elimination unchanged
ldr(3,1,0xBB,true);cmp(3,0);B("reject",1); // not round cleanup
ldr(1,4,0xc);nonnull(1); // original nav cache exists
ldr(1,4,0x48);nonnull(1); // stock qin needs own aim cache
// stt selector static reference is exact independent evidence from stt.Awake.
let selDelta=(selectorSlot-(pc()+16))>>>0;movh(2,selDelta&65535,false);movh(2,selDelta>>>16,true);emit(0xe08f2002);
ldr(2,2,0);nonnull(2);ldr(2,2,0);nonnull(2);ldr(2,2,92);nonnull(2);ldr(2,2,0);nonnull(2);
ldr(3,2,0x10);cmp(3,1);B("reject",1); // stt.sa: team-respawn selector only
ldr(3,2,0xC,true);cmp(3,0);B("reject",1); // stt.jm matches TD.jm=false
// No write to original gameplay fields; original dead path owns movement+qin.
emit(0xe12cf00c);emit(0xe8bd500f);B(0xd18940);
label("reject");emit(0xe12cf00c);emit(0xe8bd500f);B(0xd1881c);
for(let p of pending){let t=typeof p.target==="string"?labels[p.target]:p.target,at=base+p.i*4,d=t-at-8;if(d%4||d< -0x2000000||d>0x1fffffc)throw Error("branch range");ins[p.i]=((p.cond<<28)|0x0a000000|((d>>2)&0xffffff))>>>0}
const branchSite=0xd18818,delta=base-branchSite-8;if(delta%4||delta< -0x2000000||delta>0x1fffffc)throw Error('entry branch range');return {base,ins,hook:((0xea000000|(delta>>2&0xffffff)))>>>0,n:ins.length*4};
}
// Exact reviewed RVA anchors; digest of original bytes, never vendor bytes in source.
export const SITE=0xd18818, ADMITTED=0xd18824, EPILOGUE=0xd1881c, DEATH=0xd18940;
export const CODE=0x1081400, TDSS_SLOT=0xff09fc, SELECTOR_SLOT=0xff2068;
export const SOURCE_SITE_SHA='f5f360698e44cfa4fe91b6d2eb149c97880caa174e95f01cfadc3cb6757eacdb';
export const BRANCH_SHA='8bbc0e80a37d4fbcb1db530c97c59de90a4597f0e9900aaee5962af637dcc3ad';
export const GUARD_SHA='cb3608f57b601b00e2192a5bf6e102e065b7399f2f691cd785bdbd15e6387f78';
export function wordBytes(words) { const bytes=new Uint8Array(words.length*4), view=new DataView(bytes.buffer); words.forEach((w,i)=>view.setUint32(i*4,w,true)); return bytes; }
// Construct synthetic branch from semantic relation, independently matched to original-site digest.
export const semanticStockGate=()=> (0x0a000000 | (((ADMITTED-SITE-8)>>2)&0xffffff))>>>0;
