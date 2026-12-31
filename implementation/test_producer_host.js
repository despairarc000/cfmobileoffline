'use strict';
const {buildProducer,verifyIdentity}=require('./generate_producer.js');
const manifest=require('./producer-manifest.json');
// Bounded machine-word interpreter. Actual original site words are obtained
// only from hash-matching authorized original native ranges. All surrounding
// original frame contents, game fields, identity and VFP values are fixtures.
function validateProducer(g,chaHex,visHex){
 const need=(x,m)=>{if(!x)throw Error(m)}, U=0xffffffff;const O=g.OFF;
 function wordAt(hex,start,pc){const b=Buffer.from(hex,'hex'),v=new DataView(b.buffer,b.byteOffset,b.byteLength);return v.getUint32(pc-start,true);}
 const originals=new Map(g.sites.map(p=>[p.site,p.site===0x9fdd4c?wordAt(visHex,0x9fda94,p.site):wordAt(chaHex,0x9fd8d0,p.site)]));
 // The exact displaced words are interpreted for baseline, never embedded in publication.
 const floatBits=v=>{const b=new DataView(new ArrayBuffer(4));b.setFloat32(0,v,true);return b.getUint32(0,true)};
 const compare=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 let invocations=0,negativeVfpReads=0,positiveVfpReads=0,abi=0,writes=0,bounds=0,hiddenPairs=0;
 const reports=[];
 for(const bias of [0,0x40000000]){
  const RW=g.RW+bias, FDS=0x820000+bias, OTHER=FDS+0x400, ARR=0x830000+bias, ARR2=ARR+0x400, CAND=0x850000+bias, CAND2=CAND+0x400;
  const stack=0xb00000+bias,fp=stack+0x98,retAddress=0xc00000+bias;
  function machine(opts={}){
   const mem=new Map();
   function put(a,v,n=4){for(let i=0;i<n;i++)mem.set((a+i)>>>0,(v>>>(i*8))&255);}
   function get(a,n=4){let v=0;a>>>=0;for(let i=0;i<n;i++){need(mem.has(a+i),"uninitialized fixture read "+a.toString(16)+"+"+i);v+=mem.get(a+i)*2**(8*i);}return v>>>0;}
   const field=(o,v)=>put(RW+o,v),read=o=>get(RW+o);
   for(let i=0;i<128;i++)put(RW+i,0,1);
   for(const f of [FDS,OTHER]){for(let i=0;i<64;i++)put(f+i,0,1);put(f+0x14,ARR);}
   put(ARR+0xc,opts.len??2);put(ARR2+0xc,opts.len??2);
   if(opts.nullArray)put(FDS+0x14,0);
   if(!opts.disabled){field(O.MAGIC,g.MAGIC);field(O.FDS,FDS);field(O.LIFE0,17);field(O.LIFE1,41);}
   if(opts.seqWrap)field(O.SEQ,0xffffffff);
   function invoke(role,{owner=FDS,kind=1,index=0,target=CAND,result=1,coords=[1.5,-2.25,3.75],caller=null,origFlags=0xa80f0000,terminalIndex=index,terminalFlags=kind===1?1:0x100}={}){
    const site=role==="entry"?0x9fd908:role==="query"?0x9fdd4c:role==="terminal-empty"||role==="terminal-none"?0x9fda34:kind===1?0x9fda70:0x9fda84;
    // Fixture original method stack frame and caller-saved frame references.
    if(role==="query"){
     put(fp-28,owner);put(fp-16,index);put(fp+4,caller===null?bias+(kind===1?0x9fd94c:0x9fd9cc):caller);
    }
    const R=Array.from({length:16},(_,i)=>(0x12745678+i*0x1020304)>>>0),S=Array.from({length:32},(_,i)=>(0x3f000000+i*0x1000)>>>0);
    R[13]=stack;R[11]=role==='query'?fp:stack+24;R[14]=0xace01234;R[4]=owner;R[7]=terminalIndex;R[9]=target;
    if(role==="query"){R[0]=result;S[20]=floatBits(coords[0]);S[16]=floatBits(coords[1]);S[18]=floatBits(coords[2]);}
    if(role.startsWith("terminal")){
      // Existing original side effect before terminal is supplied unchanged.
      if(role==="terminal-positive"){put(owner+0xc,target);put(owner+0x1c,terminalFlags,2);R[5]=kind===1?get(owner+0x14):0x860000+bias;R[0]=kind===1?1:target;R[1]=kind===1?target:0x100;}
      else{R[5]=get(owner+0x14);R[0]=R[5]?get(R[5]+0xc):0;}
      const mask=(originals.get(site)&0xffff);let j=0;for(let i=0;i<16;i++)if(mask>>>i&1){put(stack+4*j,i===15?retAddress:(0x41410000+i*0x10)>>>0);j++;}
    }
    const originalR=R.slice(),originalS=S.slice(),stateBefore=Array.from({length:128},(_,i)=>get(RW+i,1));
    const effect=role==="entry"?bias+0x9fd90c:role==="query"?bias+0x9fdd50:retAddress;
    function exec(patched){
      const code=new Map;code.set(site+bias,originals.get(site));if(patched){code.set(site+bias,g.sites.find(p=>p.site===site).word);for(const block of g.blocks)block.words.forEach((w,i)=>code.set(block.base+bias+4*i,w));}
      let r=originalR.slice(),v=originalS.slice(),flags=origFlags>>>0,pc=site+bias,vr=0,stores=[],frames=new Map(mem);
      const rd=(a,n=4)=>{a>>>=0;if(n===4&&code.has(a))return code.get(a);let v=0;for(let i=0;i<n;i++){need(frames.has(a+i),"unexpected wrapper read "+a.toString(16));v+=frames.get(a+i)*2**(8*i);}return v>>>0};
      const wr=(a,v,n=4)=>{a>>>=0;const region=a>=RW&&a+n<=RW+128?"private":a>=stack-48&&a+n<=stack?"scratch":"forbidden";need(region!=="forbidden","game field or foreign memory write "+a.toString(16));stores.push([a,n,region]);for(let i=0;i<n;i++)frames.set(a+i,v>>>(8*i)&255);};
      const cmp=(x,y)=>{const z=(x-y)>>>0;flags=((flags&0x0fffffff)|(z&0x80000000)|(z===0?1<<30:0)|(x>=y?1<<29:0)|(((x^y)&(x^z))>>>31<<28))>>>0;};
      function cc(c){if(c===14)return true;if(c===0)return !!(flags>>>30&1);if(c===1)return !(flags>>>30&1);if(c===2)return !!(flags>>>29&1);if(c===8)return !!(flags>>>29&1)&&!(flags>>>30&1);throw Error("bad cond "+c);}
      for(let i=0;i<3100;i++){
        if(pc===effect){r[15]=pc;return {r,v,flags,stores,vr,frames};}
        const here=pc,w=code.get(pc);need(w!==undefined,"not mapped wrapper/continuation "+pc.toString(16));r[15]=pc+8;pc+=4;
        const c=w>>>28,N=w>>>16&15,D=w>>>12&15;if(!cc(c))continue;
        if((w>>>25&7)===5){need(!(w&0x1000000),"wrapper called native");pc=(here+8+((w<<8)>>6))>>>0;continue;}
        if(((w&0xffff0000)>>>0)===0xe92d0000){const list=Array.from({length:16},(_,j)=>j).filter(j=>w>>>j&1);r[13]-=4*list.length;for(let [i,j]of list.entries())wr(r[13]+4*i,r[j]);continue;}
        if(((w&0xffff0000)>>>0)===0xe8bd0000){const list=Array.from({length:16},(_,j)=>j).filter(j=>w>>>j&1),sp=r[13];for(let [i,j]of list.entries())r[j]=rd(sp+4*i);r[13]=sp+4*list.length;if(list.includes(15))pc=r[15];continue;}
        if(w===0xe10f3000){r[3]=flags;continue;}if(w===0xe128f003){flags=((flags&0x07ffffff)|(r[3]&0xf8000000))>>>0;continue;}
        if(((w&0xffb00f00)>>>0)===0xed800a00){const d=(w>>>12&15)*2+(w>>>22&1),off=(w&255)*4;need([20,16,18].includes(d),"unexpected position VFP source");vr++;wr(r[N]+off,v[d]);continue;}
        if((w&0x0ff000f0)===0x01d000b0){r[D]=rd((r[N]+(((w>>>4)&0xf0)|(w&15)))>>>0,2);continue;}
        if((w>>>26&3)===1){need((w&0x01000000)&&!(w&0x02000000)&&!(w&0x00200000),"not planned load/store");const off=(w&4095)*(w&0x00800000?1:-1),a=(r[N]+off)>>>0,n=w&0x400000?1:4;if(w&0x100000)r[D]=rd(a,n);else wr(a,r[D],n);continue;}
        need((w>>>26&3)===0,"unknown op");
        let operand;if(w&0x02000000){const rot=(w>>>8&15)*2,low=w&255;operand=((low>>>rot)|(low<<(32-rot)))>>>0;}
        else{operand=r[w&15];if(w&0xff0){need(!(w&16),"register shift");const kind=w>>>5&3,sh=w>>>7&31;need(kind===0||kind===1,"unexpected shifter");operand=kind===0?(operand<<sh)>>>0:sh===0?0:operand>>>sh;}}
        const op=w>>>21&15;if(op===13)r[D]=operand;else if(op===4)r[D]=(r[N]+operand)>>>0;else if(op===2)r[D]=(r[N]-operand)>>>0;else if(op===10)cmp(r[N],operand);else throw Error("unexpected data op "+op);
      }
      throw Error("host instruction cap");
    }
    const stock=exec(false),patch=exec(true);need(compare(stock.r,patch.r)&&compare(stock.v,patch.v)&&stock.flags===patch.flags,"ABI mismatch "+role);abi++;invocations++;
    need(stock.stores.length===0,"baseline displaced instruction wrote memory");
    for(const[a,n,region]of patch.stores)need(region==="private"||region==="scratch","write boundary");
    writes+=patch.stores.filter(x=>x[2]==="private").length;bounds++;
    if(role==="query"&&result!==1){negativeVfpReads+=patch.vr;need(patch.vr===0,"hidden coordinate register read");}else if(role==="query")positiveVfpReads+=patch.vr;
    for(let i=0;i<128;i++)put(RW+i,patch.frames.get(RW+i),1);
    return {vr:patch.vr,privateWrites:patch.stores.filter(x=>x[2]==="private").length,before:stateBefore,after:Array.from({length:128},(_,i)=>get(RW+i,1))};
   }
   return {mem,field,read,put,get,invoke,FDS,OTHER,ARR,ARR2,CAND,CAND2,fp,retAddress};
  }
  const witness=(m,kind=1,index=0,target=m.CAND,coord=[1.5,-2.25,3.75])=>{need(m.read(O.CLASS)===3&&m.read(O.PUBSEQ)>0&&m.read(O.PUBKIND)===kind&&m.read(O.PUBINDEX)===index&&m.read(O.PUBTARGET)===target,"no matched witness");need([O.PUBX,O.PUBY,O.PUBZ].every((x,i)=>m.read(x)===floatBits(coord[i])),"wrong visible vector");need(m.read(O.TIMEVALID)===0,"timestamp fabricated");need(m.read(O.PUBLIFE0)===17&&m.read(O.PUBLIFE1)===41&&m.read(O.PUBSENSOR)===m.FDS&&m.read(O.PUBFORMAT)===1,"publication scope token missing");};
  function scenario(name,fn){const m=fn();reports.push([bias,name,m.read(O.STATE),m.read(O.SEQ),m.read(O.CLASS),m.read(O.PUBSEQ)]);}
  scenario("default-disabled",()=>{const m=machine({disabled:true});for(const kind of[1,2]){need(m.invoke("entry").privateWrites===0,"disabled entry wrote");need(m.invoke("query",{kind}).vr===0,"disabled read VFP");need(m.invoke("terminal-positive",{kind}).privateWrites===0,"disabled terminal wrote");}return m;});
  scenario("bot-positive",()=>{const m=machine();m.invoke("entry");m.invoke("query",{kind:1,index:0});m.invoke("terminal-positive",{kind:1,index:0});witness(m);return m;});
  scenario("player-positive",()=>{const m=machine();m.invoke("entry");m.invoke("query",{kind:1,index:0,result:0});m.invoke("query",{kind:2,index:0});m.invoke("terminal-positive",{kind:2,index:0});witness(m,2);return m;});
  scenario("negative-no-acceptance",()=>{const m=machine();m.invoke("entry");for(let i=0;i<2;i++)m.invoke("query",{kind:1,index:i,result:0});m.invoke("terminal-none",{terminalIndex:2});need(m.read(O.CLASS)===2&&m.read(O.PUBSEQ)>0&&m.read(O.PUBTARGET)===0,"normal no-acceptance not differentiated");return m;});
  scenario("empty",()=>{const m=machine({len:0});m.invoke("entry");m.invoke("terminal-empty",{terminalIndex:0});need(m.read(O.CLASS)===1&&m.read(O.PUBTARGET)===0,"empty not distinguished");return m;});
  scenario("later-positive-overrides-earlier",()=>{const m=machine();m.invoke("entry");m.invoke("query",{target:m.CAND,coords:[4,7,-9]});m.invoke("query",{index:1,target:m.CAND2,coords:[-5,6,7]});m.invoke("terminal-positive",{index:1,target:m.CAND2});witness(m,1,1,m.CAND2,[-5,6,7]);return m;});
  scenario("negative-invalidates-earlier-positive",()=>{const m=machine();m.invoke("entry");m.invoke("query");m.invoke("query",{result:0});m.invoke("terminal-positive");need(m.read(O.CLASS)===4&&m.read(O.PUBTARGET)===0,"stale candidate published");return m;});
  scenario("same-slot-different-accepted-pointer",()=>{const m=machine();m.invoke("entry");m.invoke("query",{target:m.CAND});m.invoke("terminal-positive",{target:m.CAND2});need(m.read(O.CLASS)===4&&m.read(O.PUBTARGET)===0,"wrong target witness");return m;});
  scenario("changed-roster-pointer",()=>{const m=machine();m.invoke("entry");m.invoke("query");m.put(m.FDS+0x14,m.ARR2);m.invoke("terminal-positive");need(m.read(O.CLASS)===4,"changed roster accepted");return m;});
  scenario("changed-roster-length",()=>{const m=machine();m.invoke("entry");m.invoke("query");m.put(m.ARR+0xc,1);m.invoke("terminal-positive");need(m.read(O.CLASS)===4,"changed roster length accepted");return m;});
  scenario("wrong-kind",()=>{const m=machine();m.invoke("entry");m.invoke("query",{kind:1});m.invoke("terminal-positive",{kind:2});need(m.read(O.CLASS)===4,"wrong kind accepted");return m;});
  scenario("wrong-index",()=>{const m=machine();m.invoke("entry");m.invoke("query",{index:0});m.invoke("terminal-positive",{index:1});need(m.read(O.CLASS)===4,"wrong index accepted");return m;});
  scenario("wrong-flag-pair",()=>{const m=machine();m.invoke("entry");m.invoke("query");m.invoke("terminal-positive",{terminalFlags:0});need(m.read(O.CLASS)===4,"wrong flags accepted");return m;});
  scenario("bad-return-address",()=>{const m=machine();m.invoke("entry");need(m.invoke("query",{caller:0x9fd940+bias}).vr===0,"foreign caller sampled");m.invoke("terminal-positive");need(m.read(O.STATE)===2&&m.read(O.PUBSEQ)===0,"bad caller not poisoned");return m;});
  scenario("owner-interleaving",()=>{const m=machine();m.invoke("entry");let q=m.invoke("entry",{owner:m.OTHER});need(q.privateWrites===0,"unselected actor changed state");q=m.invoke("query",{owner:m.OTHER});need(q.privateWrites===0&&q.vr===0,"foreign actor sampled");m.invoke("terminal-positive",{owner:m.OTHER});m.invoke("query");m.invoke("terminal-positive");witness(m);return m;});
  scenario("unobserved-scan-entry",()=>{const m=machine();need(m.invoke("query").vr===0,"no entry sampled");m.invoke("terminal-positive");need(m.read(O.PUBSEQ)===0,"orphan terminal emitted");return m;});
  scenario("reentrant-or-interrupted-scan",()=>{const m=machine();m.invoke("entry");m.invoke("query");m.invoke("entry");need(m.read(O.STATE)===2,"nested scan not fenced");need(m.invoke("query").vr===0,"poisoned scope sampled");m.invoke("terminal-positive");need(m.read(O.PUBSEQ)===0,"poisoned scan emitted");return m;});
  scenario("changed-external-life-token",()=>{const m=machine();m.invoke("entry");m.invoke("query");m.field(O.LIFE0,99);m.invoke("terminal-positive");need(m.read(O.STATE)===2&&m.read(O.PUBSEQ)===0,"old-life accepted");return m;});
  scenario("sequence-wrap",()=>{const m=machine({seqWrap:true});m.invoke("entry");need(m.read(O.STATE)===2&&m.read(O.PUBSEQ)===0,"wrapped ID reused");return m;});
  scenario("oversized-roster",()=>{const m=machine({len:33});m.invoke("entry");need(m.read(O.STATE)===2,"oversize accepted");return m;});
  scenario("missing-roster",()=>{const m=machine({nullArray:true});m.invoke("entry");need(m.read(O.STATE)===2,"null roster accepted");return m;});
  for(const coords of [[NaN,1,0],[1,Infinity,0],[-Infinity,2,0]])scenario("nonfinite",()=>{const m=machine();m.invoke("entry");m.invoke("query",{coords});m.invoke("terminal-positive");need(m.read(O.CLASS)===4&&m.read(O.PUBTARGET)===0,"invalid point emitted");return m;});
  scenario("invalid-index",()=>{const m=machine();m.invoke("entry");need(m.invoke("query",{index:2}).vr===0,"out-of-roster position read");need(m.read(O.STATE)===2,"index not fenced");return m;});
  scenario("null-target",()=>{const m=machine();m.invoke("entry");need(m.invoke("query",{target:0}).vr===0,"null target position");need(m.read(O.STATE)===2,"null target not refused");return m;});
  scenario("weird-boolean",()=>{const m=machine();m.invoke("entry");need(m.invoke("query",{result:2}).vr===0,"invalid boolean read");need(m.read(O.STATE)===2,"bool weird not blocked");return m;});
  scenario("next-scan-clears-output",()=>{const m=machine();m.invoke("entry");m.invoke("query");m.invoke("terminal-positive");witness(m);const first=m.read(O.SEQ);m.invoke("entry");need(m.read(O.PUBSEQ)===0&&m.read(O.PUBX)===0&&m.read(O.SEQ)===first+1,"old position publication remained");m.invoke("query",{result:0});m.invoke("terminal-none",{terminalIndex:2});need(m.read(O.CLASS)===2&&m.read(O.PUBTARGET)===0,"new negative used old position");return m;});

  for(let i=0;i<32;i++){
    const a=machine(),b=machine();a.invoke("entry");b.invoke("entry");
    const x=a.invoke("query",{result:0,coords:[i+0.25,-50,0]});
    const y=b.invoke("query",{result:0,coords:[-i-200,1024,777]});
    need(x.vr===0&&y.vr===0&&compare(x.after,y.after),"hidden vector changed private record");
    hiddenPairs++;
  }
  // Vary initial flags (NZCVQ + GE) on all seams and confirm exact stock equivalence.
  for(let flags=0;flags<32;flags++){const f=((flags<<27)|0x000f0000)>>>0,m=machine();m.invoke("entry",{origFlags:f});m.invoke("query",{origFlags:f});m.invoke("terminal-positive",{origFlags:f});witness(m);}
 }
 return {biases:[0,0x40000000],hiddenPairs,scenarioCases:reports.length,fixtureSiteInvocations:invocations,ABIComparisons:abi,writeBoundaryChecks:bounds,positivePositionRegisterReads:positiveVfpReads,falseResultPositionRegisterReads:negativeVfpReads,privateWrites:writes,flagRoundtripFamilies:64,scenarioRows:reports};
}

const fs=require('node:fs'),crypto=require('node:crypto');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function ranges(full){
 if(full.length!==manifest.original_native_size||sha(full)!==manifest.original_native_sha256||full.subarray(0,6).toString('hex')!=='7f454c460101'||full.readUInt16LE(18)!==40)throw Error('wrong complete original ARM native');
 const off=full.readUInt32LE(28),size=full.readUInt16LE(42),num=full.readUInt16LE(44);
 if(size!==32||!num||num>256||off+size*num>full.length)throw Error('invalid ELF table');
 const phdr=Array.from({length:num},(_,i)=>Array.from({length:8},(_,j)=>full.readUInt32LE(off+i*size+j*4)));
 return manifest.original_ranges.map(([start,end,expected])=>{
    const p=phdr.filter(x=>x[0]===1&&(x[6]&1)&&x[2]<=start&&end<=x[2]+x[4]&&x[4]<=x[5]&&x[1]+x[4]<=full.length);
    if(p.length!==1)throw Error('missing/ambiguous executable source');
    const b=full.subarray(p[0][1]+start-p[0][2],p[0][1]+end-p[0][2]);if(sha(b)!==expected)throw Error('original range changed');
    return b.toString('hex');
 });
}
function verifyRanges(cha,vis){
 const input=[Buffer.from(cha,'hex'),Buffer.from(vis,'hex')];
 for(let i=0;i<input.length;i++)if(sha(input[i])!==manifest.original_ranges[i][2])throw Error('actual archived source window mismatch');
 for(const s of manifest.sites){
   const idx=s.site===0x9fdd4c?1:0,base=manifest.original_ranges[idx][0],b=input[idx].subarray(s.site-base,s.site-base+4);
   if(b.length!==4||sha(b)!==s.original_word_sha256)throw Error('displaced site word mismatch');
 }
 return validateProducer(verifyIdentity(buildProducer(),manifest),cha,vis);
}
if(require.main===module){
 if(process.argv.length!==3)throw Error('Usage: node test_producer_host.js AUTHORIZED_EXACT_ORIGINAL_ELF');
 console.log(JSON.stringify(verifyRanges(...ranges(fs.readFileSync(process.argv[2]))),null,2));
}
module.exports={verifyRanges,ranges};
