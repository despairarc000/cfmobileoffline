'use strict';
// Synthetic host producer. Imports the user-authored passive Adapter, never a game binary or process.
const path=require('path');
const MAGIC=0x314f4350, BYTES=112, POS=63, NEG=15, COMPLETE=1, MAX_MM=10000000;
const U64_NONE=(1n<<64n)-1n;
const requireOk=(x,m)=>{if(!x)throw Error(m);};
function uint(v,max=0xffffffff){requireOk(Number.isSafeInteger(v)&&v>=0&&v<=max,'invalid unsigned value');return v;}
function encode(event,envelope,owner,targetMap,resolveCue,classification){
  requireOk(envelope&&envelope.token&&envelope.token.actorKey===envelope.actorKey,'unbound invocation');
  const t=envelope.token,start=uint(t.started,Number.MAX_SAFE_INTEGER),end=uint(envelope.deliveredAt,Number.MAX_SAFE_INTEGER);
  const seq=uint(t.seq,Number.MAX_SAFE_INTEGER);
  requireOk(seq>0&&start<=end&&t.life===owner.birth&&t.epoch===owner.epoch,'wrong observer life or chronology');
  for(const key of ['scene','round','slot','birth','epoch'])uint(owner[key]);
  if(event){
    requireOk(event.scanSeq===seq&&!('pointer' in event)&&!('sensor' in event)&&!('targetPointer' in event),'unsafe result');
  }else requireOk(classification==='aborted-fixture','missing classified result');
  const w=Buffer.alloc(BYTES);
  w.writeUInt32LE(MAGIC,0);w.writeUInt16LE(1,4);w.writeUInt16LE(BYTES,6);
  ['scene','round','slot','birth','epoch'].forEach((key,i)=>w.writeUInt32LE(owner[key],16+4*i));
  w.writeBigUInt64LE(BigInt(seq),40);w.writeBigUInt64LE(BigInt(start),48);w.writeBigUInt64LE(U64_NONE,56);
  w.writeBigUInt64LE(BigInt(end),64);
  let kind=0,flags=0;
  function timestamp(){
    const at=uint(event.origin,Number.MAX_SAFE_INTEGER);
    requireOk(start<=at&&at<=end,'query time outside invocation');w.writeBigUInt64LE(BigInt(at),56);
  }
  function identity(){
    const id=targetMap.get(event.key);requireOk(id,'unresolved target lifetime');
    requireOk(id.scene===owner.scene&&id.round===owner.round&&id.birth>0&&id.slot!==owner.slot,'bad target lifetime');
    ['scene','round','slot','birth'].forEach((key,i)=>w.writeUInt32LE(uint(id[key]),72+4*i));
  }
  function finiteSample(){
    requireOk(Array.isArray(event.position)&&event.position.length===3&&event.position.every(Number.isFinite),'invalid positive sample');
    return event.position.map(x=>{const q=Math.round(x*1000);requireOk(Number.isSafeInteger(q)&&Math.abs(q)<=MAX_MM,'sample overflow');return q;});
  }
  if(!event){kind=5;}
  else if(event.kind==='accepted-bot'){
    kind=3;flags=POS;timestamp();identity();
    const sample=finiteSample();const cue=resolveCue(event.position);
    requireOk(cue&&uint(cue.id)>0&&uint(cue.surface)>0&&cue.verified===true,'no verified cue');w.writeUInt32LE(cue.id,88);w.writeUInt32LE(cue.surface,92);
    sample.forEach((q,i)=>w.writeInt32LE(q,96+4*i));
  }else if(event.kind==='native-no-match'){
    requireOk(!('position' in event),'negative coordinates');
    kind=2;flags=NEG;timestamp();identity();
  }else if(event.kind==='ephemeral-player'){
    requireOk(event.key===null,'unmapped player identity must not persist');
    finiteSample();kind=4;flags=COMPLETE; // strip all identity, coordinate and origin fields
  }else if(event.kind==='unknown-no-update'){
    requireOk(event.origin===null&&!('position' in event)&&!('key' in event),'unknown contained observation data');
    if(classification==='empty-not-evidence'){kind=1;flags=COMPLETE;}
  }else throw Error('unsupported adapter result');
  w.writeUInt32LE(kind,8);w.writeUInt32LE(flags,12);return w;
}
module.exports={encode};
if(require.main===module){
  const adapterFile=process.argv[2],mode=process.argv[3]||'--trace';
  requireOk(adapterFile&&['--trace','--hidden','--mixed','--encoder-tests'].includes(mode),'usage: node producer_fixture.js /path/to/authorized/original_scan_adapter.js --trace|--hidden|--mixed|--encoder-tests');
  const {Adapter,classify}=require(path.resolve(adapterFile));
  const ctx={boot:'fixture-boot',round:'fixture-round',epoch:1,mode:1,coverage:true};
  const actor={...ctx,td:'T',currentTD:'T',ownerTD:'T',typeinfoInitialized:true,jm:0,cleanup:0,ending:0,hp:100,over:false,
    actor:'C',health:'H',sensor:'S',healthSensor:'S',spawnObject:'GO',controllerObject:'GO',healthObject:'GO',
    sensorObject:'GO',startGRais:true,startAIHP:true,spawnWitness:true,spawnOrdinal:1,slot:0};
  const owner={scene:1,round:1,slot:0,birth:1,epoch:1};
  const a=new Adapter();requireOk(a.open(ctx),'open');const actorKey=a.bind(actor);requireOk(actorKey,'bind');
  requireOk(a.targetBind({pointer:'E',serial:1,validWitness:true,epoch:1}),'target bind');
  requireOk(a.targetBind({pointer:'Other',serial:2,validWitness:true,epoch:1}),'other bind');
  const targetMap=new Map([[a.lifeRegistry.get('E').key,{scene:1,round:1,slot:1,birth:1}],
                           [a.lifeRegistry.get('Other').key,{scene:1,round:1,slot:2,birth:1}]]);
  const tracked={pointer:'E',key:a.lifeRegistry.get('E').key};
  // These are only the user-authored Adapter's synthetic trace labels. No original instructions loaded.
  const terminal={acceptBot:0x9fda70,acceptPlayer:0x9fda84,none:0x9fda34};
  const callsite={bot:0x9fd948,player:0x9fd9c8};
  const resolveCue=pos=>[1,2,3].includes(pos[0])?{id:pos[0],surface:1,verified:true}:null;
  function produce(now,scenario,cue=2){
    const begin=a.begin(actor,now);requireOk(begin,'begin');
    const pointer=scenario==='other'?'Other':'E',empty=scenario==='empty',player=scenario==='player';
    const key=a.lifeRegistry.get(pointer).key,roster=empty?[]:[pointer],n=roster.length,
      accepted=scenario==='seen'||player, arr='fixture-roster',sd=player;
    const loops=Array.from({length:accepted?1:n+1},(_,index)=>({array:arr,length:n,index}));
    const bot={kind:'bot',index:0,array:arr,ptr:pointer,life:key,callsite:callsite.bot,policy:sd,
              stamp:now,visible:scenario==='seen',rayExecuted:scenario!=='pre-ray'};
    const playerQ={kind:'player',index:0,array:arr,ptr:'ephemeral',life:null,callsite:callsite.player,
                   policy:sd,stamp:now,visible:true,rayExecuted:true};
    const calls=empty?[]:player?[bot,playerQ]:[bot],pos=accepted?[{...calls.at(-1),pos:[cue,0,0]}]:[];
    const trace={token:begin,initial:arr,initialIds:roster,initialLifetimes:empty?[]:[key],initialPlayer:'ephemeral',sd,
      loops,calls,positiveSamples:pos,abort:scenario==='partial',exit:{rva:scenario==='seen'?terminal.acceptBot:player?terminal.acceptPlayer:terminal.none,
      array:arr,length:n,index:accepted?0:n,rawR5:arr},flags:scenario==='seen'?[1,0]:player?[0,1]:empty?[1,0]:[0,0],
      accepted:scenario==='seen'?pointer:player?'ephemeral':null};
    const classification=classify(trace,{handle:tracked.pointer,life:tracked.key},true);
    const event=a.completeTrace(begin,actor,now,trace,tracked);
    const envelope={token:begin,actorKey,deliveredAt:now};
    requireOk(a.completeTrace(begin,actor,now,trace,tracked)===null,'duplicate adapter completion');
    if(scenario==='partial')requireOk(!event,'partial became accepted');
    else if(scenario==='seen')requireOk(event?.kind==='accepted-bot','positive missing '+JSON.stringify(classification));
    else if(scenario==='negative')requireOk(event?.kind==='native-no-match','negative missing');
    else if(player)requireOk(event?.kind==='ephemeral-player','ephemeral missing');
    else requireOk(event?.kind==='unknown-no-update','unknown missing '+JSON.stringify(classification));
    return {wire:encode(event,envelope,owner,targetMap,resolveCue,scenario==='partial'?'aborted-fixture':classification.scan),
      event,envelope};
  }
  if(mode==='--trace'||mode==='--hidden'){
    // Scripted upstream evidence schedule matching the prior independent Python fixture.
    // Hidden truth/receipts remain in the C fixture; producer never controls the policy.
    for(let t=0;t<6000;t+=100){
      const blue=t<=400||(t>=800&&t<=1200)||(t>=1600&&t<=2000);
      const amber=mode==='--trace'&&t>=3100&&t<=3500;
      const k=blue||amber?'seen':'negative';
      process.stdout.write(produce(t,k,amber?1:2).wire);
    }
  }else if(mode==='--mixed'){
    const cases=['seen','empty','other','partial','player','seen','pre-ray','negative'];
    cases.forEach((k,i)=>process.stdout.write(produce(i*100,k,i===5?1:2).wire));
  }else{
    const {event,envelope}=produce(0,'seen');let checks=0;
    function reject(fn){let failed=false;try{fn();}catch(_){failed=true;}requireOk(failed,'invalid export accepted');checks++;}
    for(const bad of [[NaN,0,0],[Infinity,0,0],[100000000,0,0],[2,3],['2',0,0]]){
      reject(()=>encode({...event,position:bad},envelope,owner,targetMap,resolveCue,'accepted-bot'));
    }
    reject(()=>encode({...event,key:'old'},envelope,owner,targetMap,resolveCue,'accepted-bot'));
    reject(()=>encode({...event,origin:1},envelope,owner,targetMap,resolveCue,'accepted-bot'));
    reject(()=>encode({...event,scanSeq:event.scanSeq+1},envelope,owner,targetMap,resolveCue,'accepted-bot'));
    reject(()=>encode({...event,pointer:'private'},envelope,owner,targetMap,resolveCue,'accepted-bot'));
    reject(()=>encode(event,envelope,owner,targetMap,()=>null,'accepted-bot'));
    reject(()=>encode({...event,kind:'native-no-match'},envelope,owner,targetMap,resolveCue,'complete-no-acceptance'));
    console.log('PASS '+checks+' encoder rejection cases from actual authored Adapter');
  }
}
