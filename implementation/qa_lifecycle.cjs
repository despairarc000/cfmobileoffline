'use strict';
// Read-only QA for three-birth provenance. No ELF or APK writes and no game process.
const fs=require('node:fs'), cp=require('node:child_process'), crypto=require('node:crypto'), vm=require('node:vm');
const check=(v,m)=>{if(!v)throw Error(m);}, eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const REF='3a33f16164400db003c73e55906c79c881f83dee';
const NORMAL='ecebf47f21458ce8d4c466fb64708cd4e8674e94';
const DIAG='72b7b400072fb728cbd4b763713f381219538173';
const PINS={"generate_lifetime.js":"044f971b41ad43340851eae98bce915a9d4b12fe7a0bec77ecaf28f577d03083","test_lifetime_host.js":"48561dda97198224514ba0b60e7c394f1a00c8a53670e5bf8803f6d9908ffda6","lifetime-manifest.json":"005550f58480836c16e1dc521335e985860fb7b1b64a8e70d912f55fd23bc7b4","normal":"258166d57ae5f35f4dd4bfc3dbdf9d33885720730b6ee4675268fafc72090eeb","stationary":"9a37c5dbec50a27b52218ddaaf32a438a71a71e8e4af69407e287690c268150c"};
const CALLS=[[5217888,5217912,"initial_gr",1,"ef7e2debcf13615711b2d7fd3af647314bfed6545dc75fd7fac0f46326c38591"],[5218584,5218616,"initial_bl",2,"54f753521ee4083a8d6394e6289682669c9347c5c3f4be2e708450c62fc5ef0f"],[5224248,5224280,"replacement_gr",1,"a83eabf2c18bb973b6b277269dc4cbe86f9dcb3a96dc7aa461306ca35156e0e2"],[5224796,5224828,"replacement_bl",2,"36fcbb8a1e3a532d1bfba87d73b2cfcfadbce2d686fb1124111d71a183b2ef65"]];
const REFS=Object.fromEntries(Object.keys(PINS).map(k=>[k,[(k==='normal'?NORMAL:k==='stationary'?DIAG:REF),'implementation/'+(k==='normal'||k==='stationary'?'manifest.json':k)]]));
function runCaller(bytes, start, end, fixture, expectedBinder){
 // Exact original ARM argument setup basic block, starting after earlier call. Deliberately not a Unity/Instantiate emulator.
 const r=Array(16).fill(0xfeed1), sp=0xc00000, stack=new Map();
 r[0]=fixture.go; r[4]=fixture.go; r[6]=fixture.slot; r[8]=fixture.slot; r[9]=fixture.slot; r[13]=sp;
 stack.set(sp+24,1);stack.set(sp+28,fixture.item);stack.set(sp+32,fixture.roster);stack.set(sp+48,fixture.roster);
 if(start===CALLS[0][0])r[6]=fixture.roster;
 const word=(a)=>{check(stack.has(a),'missing stack word');return stack.get(a)};
 let called=false;
 for(let pc=start;pc<end;pc+=4){const w=bytes.readUInt32LE(pc-start), rd=w>>>12&15,rn=w>>>16&15;
  if((w>>>24)===0xeb){const dest=pc+8+((w<<8)>>6);check(pc===end-4&&dest===expectedBinder,'wrong call target');called=true;break;}
  if((w>>>20)===0xe1a&&!(w&0xff0)){r[rd]=r[w&15];continue;}
  if((w>>>20)===0xe3a&&!(w&0xf00)){r[rd]=w&255;continue;}
  if((w>>>16)===0xe88d){let a=sp;for(let n=0;n<16;n++)if(w&(1<<n)){stack.set(a,r[n]);a+=4;}continue;}
  if((w>>>20)===0xe59&&rn===13){r[rd]=word(sp+(w&4095));continue;}
  if((w>>>20)===0xe58&&rn===13){stack.set(sp+(w&4095),r[rd]);continue;}
  throw Error('unhandled caller-word at '+pc.toString(16));
 }
 check(called,'missing native caller edge');return {td:r[0],go:r[1],slot:r[2],arg3:r[3],item:word(sp),roster:word(sp+4)};
}
function archiveBytes(elf,man){
 check(elf.length===man.original_native_size&&sha(elf)===man.original_native_sha256,'exact original ELF required');
 check(elf.readUInt16LE(18)===40&&elf[4]===1&&elf[5]===1,'not ARM32 little endian');
 const o=elf.readUInt32LE(28),z=elf.readUInt16LE(42),n=elf.readUInt16LE(44);
 check(z===32&&n>0&&n<=256&&o+n*z<=elf.length,'ELF PHDR');
 const ph=Array.from({length:n},(_,i)=>Array.from({length:8},(_,j)=>elf.readUInt32LE(o+i*z+4*j)));
 function range(a,e){let rr=ph.filter(p=>p[0]===1&&(p[6]&1)&&p[2]<=a&&e<=p[2]+p[4]&&p[4]<=p[5]&&p[1]+p[4]<=elf.length);check(rr.length===1,'nonunique source mapping');const p=rr[0];return elf.subarray(p[1]+a-p[2],p[1]+e-p[2]).toString('hex');}
 return {words:Object.fromEntries(man.sites.map(s=>[s.site,range(s.site,s.site+4)])),callers:Object.fromEntries(CALLS.map(([a,e,k])=>[k,range(a,e)]))};
}
function pinnedSources(raw){for(const k of Object.keys(PINS))check(typeof raw[k]==='string'&&sha(Buffer.from(raw[k],'utf8'))===PINS[k],'wrong pinned source: '+k);}
function checkWindows(a,m){for(const p of m.sites){let s=a.words[p.site];check(typeof s==='string'&&/^[0-9a-f]{8}$/.test(s)&&sha(Buffer.from(s,'hex'))===p.original_word_sha256,'displaced opcode identity: '+p.name);}
 for(const [s,e,k,side,h] of CALLS){let x=a.callers[k];check(typeof x==='string'&&new RegExp('^[0-9a-f]{'+(e-s)*2+'}$').test(x)&&sha(Buffer.from(x,'hex'))===h,'caller window identity: '+k);}}
function run(input){
 const {sources,archive}=input;pinnedSources(sources);
 const man=JSON.parse(sources['lifetime-manifest.json']);checkWindows(archive,man);
 const normals=JSON.parse(sources.normal),station=JSON.parse(sources.stationary);
 check(normals.native_sha256===man.original_native_sha256&&station.native_sha256===man.original_native_sha256,'different build');
 for(const p of normals.patches.filter(x=>x.name!=='observer')){let d=station.patches.find(q=>q.name===p.name);check(d&&d.entry===p.entry&&d.entry_branch_sha256===p.entry_branch_sha256&&d.payload_hex===p.payload_hex&&sha(Buffer.from(p.payload_hex,'hex'))===p.payload_sha256,'changed normal gameplay guard');}
 const touched=new Set([...normals.patches,...station.patches].map(p=>p.entry));check(!man.sites.some(s=>touched.has(s.site)),'previous witness unexpectedly installed by provided package recipes');
 // Deliberately use the exact vendor-independent upstream machine fixture and generator. Expose one callback at the documented extension boundary; never rewrite gate logic, test input registers or emulator semantics.
 const req=(k)=>{if(k==='./generate_lifetime.js')return gen; if(k==='./lifetime-manifest.json')return man;if(k==='node:crypto'||k==='node:fs')return require(k);throw Error('unexpected upstream dependency '+k);};
 function compile(src,extra={}){const module={exports:{}};new vm.Script(src).runInNewContext({module,require:req,Buffer,console,...extra});return module.exports;}
 const gen=compile(sources['generate_lifetime.js']);const g=gen.verifyAuthored(gen.buildLifetime(),man);
 const snip=' for(let f=0;f<32;f++)';const original=sources['test_lifetime_host.js'];check(original.split(snip).length===2,'fixture extension seam changed');
 const counts={},cases=[],count=(s)=>counts[s]=(counts[s]||0)+1,visits={abi:0,bounds:0,invocations:0};
 const snapshot=(m,O)=>[O.RSTATE,O.CSTATE,O.PUB_CLASS,O.PUB_BIRTH,O.DEATH_COUNT,O.RETIRE_COUNT,O.PUB_ROUND,O.LIVE_READY,O.REMOVAL_CONFIRMED,O.ORIGIN_TIME_VALID].map(k=>m.read(k));
 function record(m,O,bias,side,id,kind){
  check(!m.read(O.LIVE_READY)&&!m.read(O.REMOVAL_CONFIRMED)&&!m.read(O.ORIGIN_TIME_VALID),'promoted hidden authority');
  count(kind);cases.push([bias,side,id,kind,...snapshot(m,O)]);
 }
 function exercise({machine,base,dead,O,bias,side,mark}){
  const before=mark(), snap=m=>snapshot(m,O), tag=(m,id,k)=>record(m,O,bias,side,id,k);
  const A=m=>({go:m.GO,hp:m.HP,gr:m.GR,fd:m.FD}), B=m=>({go:m.GO2,hp:m.HP2,gr:m.GR2,fd:m.FD2});
  function emitDeath(m,t){m.invoke('death',t);}function emitRetire(m,t){m.invoke('retire',t);}
  function init(m,t){m.put(t.hp+0x18,3);m.put(t.hp+0x20,m.TD);m.put(t.hp+0x30,t.fd);m.put(t.hp+0xc,100);m.put(t.hp+0x10,0,1);}
  function arrive(m,t){init(m,t);m.bind({replacement:true,...t,roster:13});}
  // The four real callers determine register arguments. Earlier Instantiate return/object and local numeric values are mocked and deliberately unequal.
  for(const [s,e,k,w]of CALLS.filter(x=>x[3]===side))for(const [item,roster]of [[42,7],[3,19],[0,1]]){
   const m=machine(), repl=k.startsWith('replacement'),t=repl?B(m):A(m),f={go:t.go,slot:3,item,roster};
   const args=runCaller(Buffer.from(archive.callers[k],'hex'),s,e,f,side===1?0x4fafe0:0x4fb298);
   check(args.td===(repl?t.go:side===1?item:roster)&&args.go===t.go&&args.slot===3&&args.arg3===1&&args.item===item&&args.roster===roster,'unexpected original argument producer: '+k);
   if(repl){base(m);dead(m);}else m.begin();
   m.bind({...t,...args,replacement:repl});if(!repl)m.finish();
   check(m.read(O.PUB_BIRTH)===(repl?1:0)&&m.read(O.CSTATE)===(repl?4:0),'pinned baseline stopped reproducing caller mismatch');
   tag(m,k+':'+item+'/'+roster,'nativeCallerMiss');
  }
  // The next lane *deliberately seeds a provisional birth* with the upstream artificial TD-in-r0 convention. This isolates additional bugs even if the natural caller flow never admitted any initial birth.
  function third(mask){const m=machine(),a=A(m),b=B(m);base(m);dead(m);arrive(m,b);check(m.read(O.PUB_BIRTH)===2,'artificial B seeding failed');emitDeath(m,b);emitRetire(m,b);
   const t={};for(const [i,k] of ['go','hp','gr','fd'].entries())t[k]=mask&(1<<i)?a[k]:a[k]+0x2000;
   arrive(m,t);check(m.read(O.PUB_BIRTH)===3&&m.read(O.CSTATE)===2,'unexpected third candidate revision');return {m,a,b,t};}
  for(let mask=0;mask<16;mask++){
   let {m,a}=third(mask);emitDeath(m,a);check(m.read(O.CSTATE)===(mask&2?3:2),'ABA death attribution mismatch');
   tag(m,'late-death:'+mask,mask&2?'ambiguousOldDeathAttributedToThird':'distinguishableOldDeathIgnored');
   let {m:q,a:old,t:fresh}=third(mask);emitDeath(q,fresh);emitRetire(q,old);
   const c=q.read(O.CSTATE), expected=mask&2?(mask&1?4:5):3;
   check(c===expected,'ABA request attribution mismatch');tag(q,'late-destroy-return:'+mask,c===4?'ambiguousOldDestroyReturnAttributedToThird':c===5?'ambiguousMismatchedRootPoisoned':'distinguishableOldDestroyReturnIgnored');
  }
  // Same numerical pointer evidence under two conceptual owners does not tell us which lifetime actually ran the callback. These are possible host inputs, not measured Unity UAFs.
  const changes={
   mode:m=>m.put(bias+0x870000+0x10,7), modeJm:m=>m.put(bias+0x870000+0xc,1,1),
   managerJm:m=>m.put(m.TD+0xa4,1,1),cleanup:m=>m.put(m.TD+0xb9,1,1),
   otherEndFlag:m=>m.put(m.TD+0xbb,1,1),managerSingleton:m=>m.put(bias+0x8a0000,m.OTHER),
   sttInit:m=>m.put(bias+0x1001e32,0,1)
  };
  for(const [name,change] of Object.entries(changes))for(const edge of ['death','retire','replaceReturn']){
   const m=machine();base(m);if(edge==='retire')emitDeath(m,A(m));
   if(edge==='replaceReturn'){dead(m);const b=B(m);init(m,b);for(const r of ['entry','health','controller'])m.invoke(r,{...b,replacement:true});}
   change(m);
   if(edge==='death')emitDeath(m,A(m));else if(edge==='retire')emitRetire(m,A(m));else m.invoke('exit',{...B(m),replacement:true});
   const cls=edge==='death'?2:edge==='retire'?3:1;check(m.read(O.PUB_CLASS)===cls,'pinned observer scope behavior changed');
   tag(m,name+':'+edge,'provisionalEventAfterScopeChanged');
  }
  // Representative actual controls: unrelated survivors/callbacks, mode invalid on original round commit, changed external scene, distinct fresh life and addressing. Preserve the selected ledger across unrelated physical actors.
  for(const which of [side,3-side]){const m=machine();base(m);const state=snap(m),t=B(m);init(m,t);
   m.bind({...t,which,slot:side===which?5:3});emitDeath(m,t);emitRetire(m,t);check(eq(state,snap(m)),'unrelated actor changed selected ledger');tag(m,'other-life:'+which,'otherActorPreserved');}
  for(const field of ['BOOT','SCENE']){const m=machine();base(m);m.write(O[field],m.read(O[field])+1);emitDeath(m,A(m));check(m.read(O.RSTATE)===3&&!m.read(O.PUB_BIRTH),'external epoch transition accepted');tag(m,field,'externalEpochRefused');}
  for(const [name,change]of Object.entries(changes)){const m=machine();m.begin();m.bind();change(m);m.finish();check(m.read(O.RSTATE)===3&&!m.read(O.PUB_BIRTH),'round commit mode control accepted');tag(m,'at-initial-round-exit:'+name,'roundCommitRefused');}
  const after=mark();for(const k of Object.keys(visits))visits[k]+=after[k]-before[k];
 }
 const host=compile(original.replace(snip," extension({machine,base,dead,O,bias,side,mark:()=>({abi,bounds,invocations})});\n"+snip)+"\nmodule.exports.testLifetime=testLifetime;",{extension:exercise});
 const all=host.testLifetime(g,archive.words);
 check(all.scenarioCases===156&&all.flagFamilies===128&&all.actualSiteInvocations-visits.invocations===2004,'baseline drift');
 check(visits.invocations===visits.abi&&visits.abi===visits.bounds&&visits.abi>0,'missing ABI check');
 return {evidence:'exact-displaced-word-and-authored-observer-host-replay-with-mocked-Unity',baselineRef:REF,inheritedCases:all.scenarioCases,newHistories:cases.length,newEncodedAbiComparisons:visits.abi,newWriteBoundaryChecks:visits.bounds,categoryCounts:counts,orderedOutcomesSha256:sha(JSON.stringify(cases)),allLiveReadyRemovalConfirmedTimeValidZero:true,publishedNormalAndStationaryPackagesIncludeThisWitness:false,androidGameplayTested:false};
}
function main(args){let src,archive;
 if(eq(args,['--input-stdin']))({sources:src,archive}=JSON.parse(fs.readFileSync(0,'utf8')));
 else if(args.length===2&&args[0]==='--elf'){src={};for(const[k,[ref,p]]of Object.entries(REFS))src[k]=cp.execFileSync('git',['show',ref+':'+p],{encoding:'utf8',maxBuffer:200000});pinnedSources(src);archive=archiveBytes(fs.readFileSync(args[1]),JSON.parse(src['lifetime-manifest.json']));}
 else throw Error('Run node qa_lifecycle.cjs --elf /path/to/authorized/exact/libil2cpp.so from repo with pinned commit objects. --input-stdin accepts pinned authored sources and only the matching exact source slices; no network calls.');
 console.log(JSON.stringify(run({sources:src,archive}),null,2));}
if(!module.parent)main(process.argv.slice(2));
module.exports={run,archiveBytes,checkWindows};
