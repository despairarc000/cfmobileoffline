'use strict';
const {classify,Adapter}=require('./original_scan_adapter.js');
// Original instruction words are read only from the exact authorized native input.
// All game/Unity/identity/position sources are explicit fixtures.
function exactLoop(hex,fixture,bias){
const need=(v,m)=>{if(!v)throw Error(m)},base=0x9fd8d0,end=0x9fda94,buf=Buffer.from(hex,'hex'),dv=new DataView(buf.buffer,buf.byteOffset,buf.byteLength),memory=new Map,r=Array(16).fill(0),ctx=0x820000+bias,arr=0x830000+bias,arr2=0x840000+bias,player=0x850000+bias,ph=0x860000+bias,bp=0x900000+bias,oldTarget=0x880000+bias,meta=0x890000+bias,identity=0x8a0000+bias;
function put(a,v,n=4){for(let i=0;i<n;i++)memory.set((a+i)>>>0,v>>>(8*i)&255)}
function get(a,n=4){a>>>=0;if(n===4&&a>=base+bias&&a+4<=end+bias)return dv.getUint32(a-base-bias,true);let v=0;for(let i=0;i<n;i++){need(memory.has(a+i),"unmapped "+a.toString(16));v+=memory.get(a+i)*2**(8*i);}return v>>>0;}
const bots=fixture.bots.map((b,i)=>({handle:bp+i*0x1000,hp:b.hp,seen:b.seen,life:i+1}));
put(ctx+0x14,arr);put(ctx+0x20,player);put(ctx+0x28,ph);put(ctx+0x24,+fixture.sd,1);put(ctx+0x1c,fixture.flags[0],1);put(ctx+0x1d,fixture.flags[1],1);put(ctx+0xc,oldTarget);put(ph+0x10,fixture.playerHP);put(ph+0x39,fixture.wudi,1);put(arr+0xc,bots.length);put(arr2+0xc,bots.length);
for(let i=0;i<bots.length;i++){put(arr+0x10+i*4,bots[i].handle);put(arr2+0x10+i*4,bots[i].handle);put(bots[i].handle+0x100+0xc,bots[i].hp);}
if(fixture.initialArrayNull)put(ctx+0x14,0);
let s5=0x9fd904+8+0x184;
const got=(bias+0x9fd918+get(bias+s5))>>>0;put(got,meta);put(meta,identity);
const calls=[],loops=[],writes=[],positiveSamples=[],changes=[];let N=0,Z=0,C=0,V=0,positionReads=0,pc=bias+0x9fd904,exit=null,abort=null;
r[4]=ctx; // post-metadata-init state, fixture owner
const cmp=(a,b)=>{const v=(a-b)>>>0;N=v>>>31;Z=+(v===0);C=+(a>=b);V=((a^b)&(a^v))>>>31};
const cond=c=>{if(c===14)return true;if(c===0)return !!Z;if(c===1)return !Z;if(c===8)return !!C&&!Z;if(c===10)return N===V;if(c===11)return N!==V;throw Error("unknown cond "+c);};
let lastQ;
for(let i=0;i<3500;i++){
 const here=pc-bias;if([0x9fda34,0x9fda70,0x9fda84].includes(here)){exit={rva:here,index:r[7],rawR5:r[5],array:get(ctx+0x14),length:here===0x9fda34?r[0]:(get(ctx+0x14)?get(get(ctx+0x14)+0xc):null)};break;}
 if(here===0x9fda28)loops.push({index:r[7],array:r[5],length:get(r[5]+0xc)});
 const word=get(pc);r[15]=pc+8;pc+=4;if(!cond(word>>>28))continue;
 if((word>>>25&7)===5){let dest=(here+8+((word<<8)>>6))>>>0;if(word&0x1000000){
   if([0x25da5c,0x25da80,0x25da30].includes(dest)){abort="native-guard-"+dest.toString(16);break;}
   if(dest===0x9fda94){const kind=here===0x9fd948?"bot":here===0x9fd9c8?"player":"unknown";need(kind!=="unknown","bad query site");const ptr=r[1];
      if(fixture.abortAt===calls.length){abort="fixture callback interrupted";break;}
      const target=bots.find(x=>x.handle===ptr);const seen=fixture.preRayFailure===true?false:kind==="bot"?!!target?.seen:ptr===player&&!!fixture.playerSeen;
      lastQ={kind,index:r[7],array:get(ctx+0x14),ptr,visible:seen,rayExecuted:fixture.preRayFailure!==true,policy:!!get(ctx+0x24,1),stamp:100+calls.length*3,life:kind==="bot"?target?.life:null,callsite:here};
      calls.push(lastQ);
      if(seen){positionReads++;positiveSamples.push({...lastQ,pos:[positionReads*17,3,5]});} // original-positive-only sink; actual VFP coords exercised separately
      if(fixture.mutation==="swap-array-after-bot-visible"&&kind==="bot"&&seen&&changes.length===0&&bots.length>1){
         put(ctx+0x14,arr2);put(arr2+0x10+4*r[7],bots[(r[7]+1)%bots.length].handle); changes.push("array swap");}
      if(fixture.mutation==="swap-element-after-bot-visible"&&kind==="bot"&&seen&&changes.length===0&&bots.length>1){
         put(arr+0x10+4*r[7],bots[(r[7]+1)%bots.length].handle);changes.push("same-array element swap");}
      if(fixture.mutation==="shrink-after-first-reject"&&kind==="bot"&&!seen&&changes.length===0&&bots.length>1){put(arr+0xc,1);changes.push("shrunk");}
      if(fixture.mutation==="swap-player-after-visible"&&kind==="player"&&seen){put(ctx+0x20,player+0x100);changes.push("player swap");}
      if(fixture.mutation==="swap-back-roster"&&kind==="bot"&&!seen&&changes.length===0&&bots.length>1){put(ctx+0x14,arr2);put(arr2+0x14,bots[0].handle);changes.push("second candidate replaced");}
      else if(fixture.mutation==="swap-back-roster"&&kind==="bot"&&!seen&&changes.length===1){put(ctx+0x14,arr);changes.push("original array restored");}
      r[0]=+seen;r[1]=0xdeadbeef;r[2]=0xabcd1234;r[3]=0xdeadcafe;r[12]=0xfee1dead;
   } else if(dest===0x6a9728){const x=bots.find(x=>x.handle===r[0]);r[0]=x?x.handle+0x100:0;r[1]=0xdeadcafe;r[2]=0xfee1dead;r[3]=0xdeadbeef;r[12]=0xabadcafe;}
   else throw Error("unknown mocked call "+dest.toString(16));
 } else pc=bias+dest;continue;}
 if((word&0x0ff000f0)===0x01c000b0){const n=word>>>16&15,d=word>>>12&15;const a=r[n]+(((word>>>4)&0xf0)|(word&15));put(a,r[d],2);writes.push([a,2,r[d]]);continue}
 if((word>>>26&3)===1){const n=word>>>16&15,d=word>>>12&15;need((word&0x01000000)&&(word&0x00800000)&&!(word&0x00200000),"address mode");let x=word&0xfff;if(word&0x02000000){let sh=word>>>7&31;need(!(word&16)&&(word>>>5&3)===0,"load shift");x=(r[word&15]<<sh)>>>0;}const a=(r[n]+x)>>>0,nb=word&0x00400000?1:4;if(word&0x00100000)r[d]=get(a,nb);else{put(a,r[d],nb);writes.push([a,nb,r[d]]);}continue;}
 need((word>>>26&3)===0,"not supported instruction");const rot=(word>>>8&15)*2,v=word&255,operand=word&0x02000000?((v>>>rot)|(v<<(32-rot)))>>>0:r[word&15],op=word>>>21&15,n=word>>>16&15,d=word>>>12&15;
 if(!(word&0x02000000))need(!(word&0xff0),"shifted arithmetic");
 switch(op){case 2:r[d]=(r[n]-operand)>>>0;break;case 4:r[d]=(r[n]+operand)>>>0;break;case 10:cmp(r[n],operand);break;case 13:r[d]=operand;break;default:throw Error("unsupported data op");}
}
need(exit||abort,"no native termination");return {initial:arr,initialIds:bots.map(x=>x.handle),initialLifetimes:bots.map(x=>x.life),initialPlayer:player,sd:fixture.sd,loops,calls,positiveSamples,positionReads,exit,abort,changes,writes,flags:[get(ctx+0x1c,1),get(ctx+0x1d,1)],accepted:exit&&exit.rva!==0x9fda34?get(ctx+0xc):null};
}
function verify(run,classify,h,X,fixtures){let rows=[],unknownNativePositive=0,readNeg=0,positive=0;
for(const bias of [0,0x40000000])for(const[name,bots,k,scan,neg]of fixtures){const trace=run(h,{...X,bots,...k},bias);const tr=k.foreignTrack?{handle:999999,life:99}:k.trackPlayer?{handle:trace.initialPlayer,life:19}:{handle:trace.initialIds[0],life:1};const result=classify(trace,tr,true);if(result.scan!==scan||result.negative!==neg)throw Error(name+" "+JSON.stringify(result));if(result.target){positive++;if(!trace.calls.at(-1).visible)throw Error("false position");}else if(trace.exit&&trace.exit.rva!==0x9fda34)unknownNativePositive++;if(trace.positionReads!==trace.calls.filter(q=>q.visible).length)throw Error("negative position read");rows.push({name,bias,terminal:trace.exit?.rva??null,index:trace.exit?.index??null,scan:result.scan,negative:result.negative,positionPublished:!!result.target});}
return{cases:rows.length,uniqueCases:fixtures.length,positivePublished:positive,unknownNativePositive,negativePositionReadCount:readNeg,rows:rows.slice(0,fixtures.length)};}
function positionProof(hex){
const a=0x9fda94,v=(()=>{const b=Buffer.from(hex,'hex');return new DataView(b.buffer,b.byteOffset,b.byteLength)})(),word=pc=>v.getUint32(pc-a,true),need=(x,m)=>{if(!x)throw Error(m)};
// The caller pins the complete original range SHA. Decode supported A32/VFP
// operands rather than publishing a copy of the original instruction bytes.
let cases=0,accepted=0,totalPosReads=0,falseReads=0,invalid=0;
function run({target,observer,equality,early=false,mismatch=false,clock=true}){
 const s=Array(32).fill(NaN),sp=new Map([[24,target[0]],[28,target[1]],[32,target[2]]]),r=[equality?7:0,0],retained=[-1,-1,-1],reads=[];
 function load(pc){const w=word(pc);need((w&0xffbf0000)>>>0===0xed9d0000,"unexpected VFP load");const d=((w>>>12)&15)*2+((w>>22)&1),off=(w&255)*4;s[d]=sp.get(off);}
 if(!early){for(const pc of[0x9fdbc8,0x9fdbcc,0x9fdbd4])load(pc);sp.set(24,observer[0]);sp.set(28,observer[1]);sp.set(32,observer[2]);for(const pc of[0x9fdc14,0x9fdc1c,0x9fdc24])load(pc);
 // Execute the actual VFP arithmetic operand fields, retaining source registers.
 for(const pc of[0x9fdc28,0x9fdc2c,0x9fdc34]){const w=word(pc);need(((w&0xffb00f50)>>>0)===0xee300a40,"unknown VFP binary operation");const d=(w>>>12&15)*2+(w>>>22&1),n=(w>>>16&15)*2+(w>>>7&1),m=(w&15)*2+(w>>>5&1);s[d]=Math.fround(s[n]-s[m]);}
 for(let i=0;i<16;i++)s[i]=NaN; // mock compliant downstream Unity call clobbers caller-saved only
 } // If early, fixture has already traversed an original false-return branch.
 let pc=early?0x9fdd48:0x9fdd34,z=false,steps=0;
 while(pc!==0x9fdd4c){need(++steps<=16,"unexpected visibility tail path");const here=pc,w=word(pc);pc+=4;const cc=w>>>28;need(cc===14||cc===0,"unsupported tail condition");if(cc===0&&!z)continue;
 if((w>>>25&7)===5){need(!(w&0x1000000),"unexpected tail call");pc=here+8+((w<<8)>>6);continue;}
 need((w>>>26&3)===0,"unsupported tail instruction");const op=(w>>>21)&15,n=(w>>>16)&15,d=(w>>>12)&15;const rot=((w>>>8)&15)*2,v=w&255,val=w&0x02000000?((v>>>rot)|(v<<(32-rot)))>>>0:r[w&15];
 if(op===13)r[d]=val;else if(op===10)z=r[n]===val;else throw Error("unsupported visibility tail data operation");
 }
 need(r[0]===0||r[0]===1,"invalid native boolean");
 const out={accepted:!!r[0],position:null};
 if(r[0]===1&&!mismatch&&clock){for(const k of[20,16,18])reads.push(s[k]);if(reads.every(Number.isFinite))out.position=reads.slice();}
 for(const k of[20,16,18])s[k]=retained[0]; // original VPOP boundary happens after observation
 cases++;totalPosReads+=reads.length;if(!r[0])falseReads+=reads.length;if(out.position)accepted++;else if(r[0])invalid++;
 return out;
}
let hiddenPairs=0;
for(let i=0;i<32;i++){
 const observer=[i,3,9],a=[i+0.25,2.5,-13.75],b=[-i-20.25,17.75,55.5];
 let first=run({target:a,observer,equality:false}),second=run({target:b,observer,equality:false});
 need(JSON.stringify(first)===JSON.stringify(second),"hidden vector leakage");hiddenPairs++;
 let p=run({target:a,observer,equality:true});need(JSON.stringify(p.position)===JSON.stringify(a),"actual VFP coordinate mapping wrong");
 run({target:b,observer,equality:false,early:true});
}
for(const option of [{target:[NaN,0,1]},{target:[Infinity,1,0]},{target:[1,2,3],mismatch:true},{target:[1,2,3],clock:false}]){let p=run({observer:[0,0,0],equality:true,...option});need(p.position===null,"invalid provenance accepted");}
return {fixtures:cases,hiddenPairs,accepted,invalidPositive:invalid,positionRegisterReads:totalPosReads,falseResultPositionReads:falseReads,method:"authentic VFP load/sub operands and final equality-tail instruction semantics; mocked candidate_get/engine/ABI and early exit"};
}
function adapterProof(Adapter){
const need=(x,m)=>{if(!x)throw Error(m)};
const ctx={boot:"p1",epoch:1,round:"r1",mode:1,coverage:true};
const base={...ctx,td:"tdA",currentTD:"tdA",ownerTD:"tdA",typeinfoInitialized:true,jm:0,cleanup:0,ending:0,hp:100,over:false,actor:"A",health:"HA",sensor:"SA",healthSensor:"SA",spawnObject:"GOA",controllerObject:"GOA",healthObject:"GOA",sensorObject:"GOA",startGRais:true,startAIHP:true,spawnWitness:true,spawnOrdinal:1,slot:2};
function setup(){const a=new Adapter;need(a.open(ctx),"open");need(a.bind(base),"bind");need(a.targetBind({pointer:"E",serial:1,validWitness:true,epoch:1}),"target");return a;}
const hit={kind:"accepted-bot",pointer:"E",targetEpoch:JSON.stringify(['p1','r1',1,1]),pos:[1,2,3],observedAt:102,validScan:true};
let n=0,rej=0,ok=0;
function test(label,fn){n++;fn();}
const rejected=x=>{need(!x,"expected blocked");rej++;};const accepted=x=>{need(x,"expected accepted");ok++;};
test("origin not delivery",()=>{const a=setup(),t=a.begin(base,100);let e=a.complete(t,base,180,hit);accepted(e);need(e.origin===102&&e.key===hit.targetEpoch&&e.pointer===undefined,"bad origin/leak");rejected(a.complete(t,base,181,hit));});
for(const field of ['actorKey','life','seq','sensor','epoch','started'])test("forged-"+field,()=>{const a=setup(),t=a.begin(base,100);rejected(a.complete({...t,[field]:"wrong"},base,105,hit));accepted(a.complete(t,base,106,hit));});
for(const bad of [{hp:0},{hp:Infinity},{spawnObject:undefined},{controllerObject:'foreign'},{jm:undefined},{cleanup:undefined},{ending:undefined},{over:true},{cleanup:1},{ending:1},{coverage:false},{sensor:"foreign"},{currentTD:"foreign"},{ownerTD:"other"},{mode:7},{epoch:2},{startAIHP:false},{spawnWitness:false},{actor:"other"},{spawnOrdinal:2}]){
 test("interrupted-current-"+JSON.stringify(bad),()=>{const a=setup(),t=a.begin(base,100);rejected(a.complete(t,{...base,...bad},106,hit));rejected(a.begin(base,110));});
}
test("observed replacement same raw addresses",()=>{const a=setup(),t=a.begin(base,100);a.fence();const b={...base,spawnOrdinal:2};accepted(a.bind(b));const u=a.begin(b,103);rejected(a.complete(t,b,105,hit));accepted(a.complete(u,b,108,{...hit,observedAt:104}));});
test("reuse without new spawn witness",()=>{const a=setup();a.fence();rejected(a.bind({...base,spawnOrdinal:2,spawnWitness:false}));rejected(a.bind(base));});
test("same textual round after new process epoch",()=>{const a=setup(),t=a.begin(base,100);const c={...ctx,boot:"p2",epoch:2};accepted(a.open(c));const b={...base,...c,spawnOrdinal:1};accepted(a.bind(b));accepted(a.targetBind({pointer:"E",serial:1,validWitness:true,epoch:2}));let u=a.begin(b,100);rejected(a.complete(t,b,106,hit));accepted(a.complete(u,b,107,{...hit,targetEpoch:JSON.stringify(['p2','r1',2,1])}));});
test("cannot replay previously accepted context",()=>{const a=setup();rejected(a.open(ctx));});
test("target raw pointer reused",()=>{const a=setup(),t=a.begin(base,100);accepted(a.targetDeath("E",hit.targetEpoch));accepted(a.targetBind({pointer:"E",serial:2,validWitness:true,epoch:1}));rejected(a.complete(t,base,110,hit));let q=a.begin(base,112);accepted(a.complete(q,base,120,{...hit,targetEpoch:JSON.stringify(['p1','r1',1,2]),observedAt:115}));});
test("unclosed/reentrant native scan",()=>{const a=setup(),t=a.begin(base,100);rejected(a.begin(base,101));rejected(a.complete(t,base,106,hit));});
for(const observedAt of [99,111,NaN,Infinity])test("bad origin "+observedAt,()=>{const a=setup(),t=a.begin(base,100);rejected(a.complete(t,base,110,{...hit,observedAt}));});
test("clock rollback",()=>{const a=setup(),t=a.begin(base,100);rejected(a.complete(t,base,99,hit));});
test("unknown player lifetime ephemeral only",()=>{const a=setup(),t=a.begin(base,100);let e=a.complete(t,base,110,{...hit,kind:"accepted-player"});accepted(e);need(e.key===null&&e.kind==="ephemeral-player","unsafe player key");});
for(const bad of [{completedOriginalRay:false},{exactQueriedLifetime:false},{targetEpoch:"old"},{validScan:false}]){
 test("negative target identity:"+JSON.stringify(bad),()=>{const a=setup(),t=a.begin(base,100);rejected(a.complete(t,base,110,{...hit,kind:"native-no-match",completedOriginalRay:true,exactQueriedLifetime:true,...bad}));});}
test("negative matched exact lifetime",()=>{const a=setup(),t=a.begin(base,100);let e=a.complete(t,base,110,{...hit,kind:"native-no-match",completedOriginalRay:true,exactQueriedLifetime:true});accepted(e);need(!e.position,"negative retained coordinates");});

test("old target death receipt cannot close replacement",()=>{const a=setup();accepted(a.targetDeath("E",hit.targetEpoch));accepted(a.targetBind({pointer:"E",serial:2,validWitness:true,epoch:1}));rejected(a.targetDeath("E",hit.targetEpoch));let t=a.begin(base,100);accepted(a.complete(t,base,106,{...hit,targetEpoch:JSON.stringify(['p1','r1',1,2])}));});
test("duplicate target generation on distinct pointer",()=>{const a=setup();rejected(a.targetBind({pointer:"not-E",serial:1,validWitness:true,epoch:1}));rejected(a.targetBind({pointer:"E",serial:2,validWitness:true,epoch:1}));});
test("bounded live registry and retirement watermarks",()=>{const a=setup();for(let i=2;i<=64;i++) need(a.targetBind({pointer:'B'+i,serial:i,validWitness:true,epoch:1}),"valid bounded bind");rejected(a.targetBind({pointer:"overflow",serial:65,validWitness:true,epoch:1}));accepted(a.targetDeath("E",hit.targetEpoch));accepted(a.targetBind({pointer:"replacement",serial:65,validWitness:true,epoch:1}));rejected(a.targetBind({pointer:"late-E",serial:1,validWitness:true,epoch:1}));});
test("no resume after nested unknown window",()=>{const a=setup(),t=a.begin(base,100);rejected(a.begin(base,101));rejected(a.begin(base,102));rejected(a.complete(t,base,110,hit));});
return {cases:n,acceptedControls:ok,refusedInputs:rej,contract:"synthetic identity/lifetime/timing adapter. Requires externally witnessed init/spawn/round/coverage and original scan classifier; live Unity integration not established."};
}
function combinedTraceProof(run,classify,Adapter,hex,baseFixture,fixtures){
const need=(x,m)=>{if(!x)throw Error(m)};
const c={boot:"fixture-process",round:"round-1",epoch:3,mode:1,coverage:true};
const actor={...c,td:"T",currentTD:"T",ownerTD:"T",typeinfoInitialized:true,jm:0,cleanup:0,ending:0,hp:100,over:false,actor:"C",health:"H",sensor:"S",healthSensor:"S",spawnObject:"GO",controllerObject:"GO",healthObject:"GO",sensorObject:"GO",startGRais:true,startAIHP:true,spawnWitness:true,spawnOrdinal:1,slot:0};
function setup(trace){const a=new Adapter;need(a.open(c)&&a.bind(actor),"owner bind");
  for(let i=0;i<trace.initialIds.length;i++){const pointer=trace.initialIds[i];need(a.targetBind({pointer,serial:i+1,epoch:c.epoch,validWitness:true}),"target bind");}
  const key=p=>a.lifeRegistry.get(p)?.key??null;
  trace.initialLifetimes=trace.initialIds.map(key);
  trace.calls=trace.calls.map(q=>({...q,life:key(q.ptr)}));
  trace.positiveSamples=trace.positiveSamples.map(q=>({...q,life:key(q.ptr)}));
  const first=trace.initialIds[0];return{a,tracked:first?{pointer:first,key:key(first)}:null};
}
let scenarios=0,accepted=0,negative=0,unknown=0,refused=0,tokenTrials=0;
for(const bias of [0,0x40000000])for(const[name,bots,k,scan,neg]of fixtures){
 const trace=run(hex,{...baseFixture,bots,...k},bias),{a,tracked}=setup(trace),t=a.begin(actor,90);trace.token=t;
 let input=k.foreignTrack||k.trackPlayer?null:tracked;
 const event=a.completeTrace(t,actor,400,trace,input);
 if(scan==="accepted-bot"||scan==="accepted-player"){need(event&&event.position&&event.origin>=100&&event.origin<400,"positive consumer "+name);if(scan==="accepted-bot")need(event.key!==null,"bot lifetime missing");else need(event.key===null,"player epoch guessed");accepted++;}
 else if(neg==="native-no-match"){need(event?.kind==="native-no-match"&&!event.position&&event.origin>=100,"negative consumer "+name);negative++;}
 else if(scan==="unknown"){need(event===null,"unsafe accepted history "+name);refused++;}
 else{need(event?.kind==="unknown-no-update"&&event.origin===null&&!event.position,"unknown refreshed memory "+name);unknown++;}
 need(a.completeTrace(t,actor,401,trace,input)===null,"duplicate terminal consumer");
 if(event)need(!('pointer' in event)&&!('targetPointer' in event)&&!('sensor' in event),"raw address export");
 scenarios++;
}
for(const bad of ["actorKey","life","seq","sensor","epoch","started"]){
 const trace=run(hex,{...baseFixture,bots:[{hp:100,seen:true}]},0),{a,tracked}=setup(trace),t=a.begin(actor,90);
 trace.token={...t,[bad]:"not-this-invocation"};
 need(a.completeTrace(t,actor,400,trace,tracked)===null,"uncorrelated trace accepted");trace.token=t;need(a.completeTrace(t,actor,401,trace,tracked)?.kind==="accepted-bot","old trace invalidated correct in-flight invocation");tokenTrials++;
}

let privacyControls=0;
for(const mode of ["negative-coordinates-in-query","negative-coordinates-as-positive","pre-ray-missing-proof","wrong-positive-life"]){
 const trace=run(hex,{...baseFixture,bots:[{hp:100,seen:mode==="wrong-positive-life"}]},0),{a,tracked}=setup(trace),t=a.begin(actor,90);trace.token=t;
 if(mode==="negative-coordinates-in-query")trace.calls[0].pos=[5,6,7];
 if(mode==="negative-coordinates-as-positive")trace.positiveSamples.push({...trace.calls[0],pos:[8,9,10]});
 if(mode==="pre-ray-missing-proof")delete trace.calls[0].rayExecuted;
 if(mode==="wrong-positive-life")trace.positiveSamples[0].life="wrong";
 const e=a.completeTrace(t,actor,400,trace,tracked);
 need(e===null||e.kind==="unknown-no-update"&&e.origin===null&&!e.position,"unsafe position attribution");
 privacyControls++;
}
return {scenarios,accepted,negative,unknownNoOrigin:unknown,refused,wrongEmbeddedTokenRefused:tokenTrials,privacyControls};
}
const BASE_FIXTURE={"sd":true,"playerHP":100,"wudi":0,"flags":[1,0],"playerSeen":false};
const FIXTURES=[["empty-retains",[],{},"empty-not-evidence","unknown"],["one-miss",[{"hp":100,"seen":false}],{},"complete-no-acceptance","native-no-match"],["first-reject-second-accept",[{"hp":100,"seen":false},{"hp":100,"seen":true}],{},"accepted-bot","unknown"],["visible-ineligible-previous",[{"hp":0,"seen":true}],{},"complete-no-acceptance","visible-but-not-accepted"],["last-known-not-in-roster",[{"hp":100,"seen":false}],{"foreignTrack":true},"complete-no-acceptance","unknown"],["earlier-player-wins-over-later-bot",[{"hp":100,"seen":false},{"hp":100,"seen":true}],{"playerSeen":true},"accepted-player","unknown"],["player-visible-zero-HP",[{"hp":100,"seen":false}],{"playerSeen":true,"playerHP":0},"accepted-player","unknown"],["player-visible-ineligible",[{"hp":100,"seen":false}],{"playerSeen":true,"wudi":1,"trackPlayer":true},"complete-no-acceptance","unknown"],["native-null-array-guard",[],{"initialArrayNull":true},"unknown","unknown"],["aborted-after-first-failure",[{"hp":100,"seen":false},{"hp":100,"seen":false}],{"sd":false,"abortAt":1},"unknown","unknown"],["array-swap-positive",[{"hp":100,"seen":true},{"hp":100,"seen":true}],{"mutation":"swap-array-after-bot-visible"},"unknown","unknown"],["same-array-index-mutated-positive",[{"hp":100,"seen":true},{"hp":100,"seen":true}],{"mutation":"swap-element-after-bot-visible"},"unknown","unknown"],["player-swap-positive",[{"hp":100,"seen":false}],{"playerSeen":true,"mutation":"swap-player-after-visible"},"unknown","unknown"],["shrink-to-one",[{"hp":100,"seen":false},{"hp":100,"seen":false}],{"sd":false,"mutation":"shrink-after-first-reject"},"unknown","unknown"],["transient-array-substitution",[{"hp":100,"seen":false},{"hp":100,"seen":false}],{"sd":false,"mutation":"swap-back-roster"},"unknown","unknown"],["over-cap",[{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false},{"hp":100,"seen":false}],{"sd":false},"unknown","unknown"],["pre-ray-early-false-not-target-negative",[{"hp":100,"seen":true}],{"preRayFailure":true},"complete-no-acceptance","unknown"]];

const fs=require('node:fs'),crypto=require('node:crypto');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function exactRanges(full){
 if(full.length!==16776768||sha(full)!=='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'||full.subarray(0,6).toString('hex')!=='7f454c460101'||full.readUInt16LE(18)!==40)throw Error('wrong exact original ARM native');
 const off=full.readUInt32LE(28),size=full.readUInt16LE(42),num=full.readUInt16LE(44);
 if(size!==32||!num||num>256||off+size*num>full.length)throw Error('invalid original ELF program table');
 const phdr=Array.from({length:num},(_,i)=>Array.from({length:8},(_,j)=>full.readUInt32LE(off+i*size+j*4)));
 function take(start,end,expected) {
   const p=phdr.filter(x=>x[0]===1&&(x[6]&1)&&x[2]<=start&&end<=x[2]+x[4]&&x[4]<=x[5]&&x[1]+x[4]<=full.length);
   if(p.length!==1)throw Error('unmapped/ambiguous native bytes');
   const b=full.subarray(p[0][1]+start-p[0][2],p[0][1]+end-p[0][2]);
   if(sha(b)!==expected)throw Error('wrong method range');
   return b.toString('hex');
 }
 return [take(0x9fd8d0,0x9fda94,'79c14694ab8757b8878824465725256f685ff0b4d29312895ab1f8d2123eeb5c'),
         take(0x9fda94,0x9fdd6c,'34b5f871ac33d4ab61c0f67f7305687fc04fadf7ad6a5e41de688d61081a8eec')];
}
function verifyRanges(cha,vis){
 if(sha(Buffer.from(cha,'hex'))!=='79c14694ab8757b8878824465725256f685ff0b4d29312895ab1f8d2123eeb5c'||sha(Buffer.from(vis,'hex'))!=='34b5f871ac33d4ab61c0f67f7305687fc04fadf7ad6a5e41de688d61081a8eec')throw Error('unsupported original method range');
 return {nativeLoop:verify(exactLoop,classify,cha,BASE_FIXTURE,FIXTURES),positionRegisters:positionProof(vis),
         lifetimeContract:adapterProof(Adapter),combined:combinedTraceProof(exactLoop,classify,Adapter,cha,BASE_FIXTURE,FIXTURES),actualAndroid:false};
}
if(require.main===module){
 if(process.argv.length===3&&process.argv[2]==='--contracts'){
   console.log(JSON.stringify({syntheticOnly:adapterProof(Adapter),actualAndroid:false},null,2));
 }else if(process.argv.length===3){
   console.log(JSON.stringify(verifyRanges(...exactRanges(fs.readFileSync(process.argv[2]))),null,2));
 }else throw Error('Usage: node test_original_scan_adapter.js PATH_TO_ORIGINAL_NATIVE or --contracts');
}
module.exports={verifyRanges,exactRanges};
