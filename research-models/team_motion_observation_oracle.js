// Read-only synthetic evidence classifier. No game interface or data collection.
"use strict";
const canon=x=>x && typeof x==="object" ? Array.isArray(x)?x.map(canon):
  Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])) : x;
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const has=(o,keys)=>o&&keys.every(k=>o[k]!==undefined&&o[k]!==null&&o[k]!=="");
const own=(e,keys)=>has(e,keys);
const fields=["build","sceneEpoch","managerEpoch","roundEpoch","mode","rule"];
const sources=["decision","scheduler","engine","motion","pose"];
const unknown="UNKNOWN", absent="NO_REQUEST_IN_CLOSED_WINDOW";
function analyze(receipt) {
  const out={admission:unknown,requests:{motor:unknown,anim:unknown,route:unknown,wait:unknown},
    results:{motor:unknown,anim:unknown,route:unknown,wait:unknown},
    actualMotion:unknown,actualPose:unknown,diagnostics:[]};
  function finish(verdict){return {verdict,tier:receipt?.tier||"unknown",...out};}
  if(!receipt||!has(receipt.scope,fields)||receipt.scope.mode!=="sa1"||receipt.scope.rule!=="TD.jm=false"||
    !has(receipt.life,["side","slot","birthEpoch","objectRef"])||
    !has(receipt.owners,["controller","motor","animator","scheduler"])||
    !has(receipt.route,["generation","goalRef"])||!has(receipt.callback,["id"])||
    receipt.authority!=="qualified-fixture"||receipt.tier!=="synthetic"||
    !Array.isArray(receipt.events)||!Array.isArray(receipt.coverage)){
    out.diagnostics.push("missing-qualified-fixture-scope");return finish("INCONCLUSIVE");
  }
  const ids=new Set();
  for (const e of receipt.events) {
    if(!has(e,["id","source"])||ids.has(e.id)||!sources.includes(e.source)){
      out.diagnostics.push("duplicate/malformed/unknown-source-event");return finish("INVALID");
    }
    ids.add(e.id);
  }
  const covered={};
  const bySource={};
  const validKind={decision:["admission","callback-close","motor-request","anim-request","route-request","wait-request"],
    scheduler:["wait-terminal"],engine:["motor-ack","anim-ack","route-result"],motion:["motion-sample"],pose:["pose-sample"]};
  for(const s of sources){
    const es=receipt.events.filter(e=>e.source===s), cs=receipt.coverage.filter(c=>c.source===s);
    bySource[s]=es;
    const c=cs[0];
    const complete=cs.length===1&&c.authority==="qualified-fixture"&&c.closed===true&&c.lost===0&&
      Number.isSafeInteger(c.first)&&c.first>=0&&Number.isSafeInteger(c.last)&&c.last>=c.first-1&&
      es.length===c.last-c.first+1&&
      es.every((e,i)=>e.seq===c.first+i&&validKind[s].includes(e.kind)&&eq(e.scope,receipt.scope)&&eq(e.life,receipt.life)&&
        eq(e.route,receipt.route)&&eq(e.callback,receipt.callback));
    covered[s]=complete;
    if(!complete)out.diagnostics.push(s+": coverage/scope/order unqualified");
  }
  const reqKind={motor:"motor-request",anim:"anim-request",route:"route-request",wait:"wait-request"};
  const sinkOf={motor:receipt.owners.motor,anim:receipt.owners.animator,route:receipt.owners.motor,wait:receipt.owners.scheduler};
  const dec=bySource.decision;
  const first=dec[0],last=dec[dec.length-1];
  let kinds=Object.keys(reqKind), requestEvents={};
  if (covered.decision&&first?.kind==="admission"&&["admitted","skipped"].includes(first.status)&&
      last?.kind==="callback-close"&&dec.length>=2&&dec.every(e=>e.owner===receipt.owners.controller)&&
      dec.slice(1,-1).every(e=>Object.values(reqKind).includes(e.kind))){
    const middle=dec.slice(1,-1);
    let opIds=new Set(middle.map(e=>e.operation));
    if(opIds.size!==middle.length||middle.some(e=>!has(e,["operation","value"])||
      e.sink!==sinkOf[kinds.find(k=>reqKind[k]===e.kind)])||(first.status==="skipped"&&middle.length)){
      out.diagnostics.push("contradictory admission, duplicate operation or wrong request sink");
    } else {
      out.admission=first.status.toUpperCase();
      for(const k of kinds){
        const es=middle.filter(e=>e.kind===reqKind[k]);
        requestEvents[k]=es;
        out.requests[k]=es.length===0?absent:es.map(e=>({id:e.id,operation:e.operation,value:e.value}));
      }
    }
  } else out.diagnostics.push("decision: complete admission/body/close not established");
  const resultKind={motor:"motor-ack",anim:"anim-ack",route:"route-result",wait:"wait-terminal"};
  const resultStatus={motor:["accepted","rejected","partial","applied"],anim:["accepted","rejected","partial","applied"],
    route:["arrived","unreachable","aborted"],wait:["completed","canceled","no-start"]};
  for(const k of kinds){
    const requests=requestEvents[k];
    if(!requests)continue;
    const s=k==="wait"?"scheduler":"engine", es=bySource[s];
    const matches=es.filter(e=>e.kind===resultKind[k]);
    if(!requests.length){
      if(matches.length)out.diagnostics.push(k+": unpaired result carrying current callback context");
      else if(covered[s])out.results[k]="UNEXERCISED_THIS_CALLBACK";
      continue;
    }
    if(!covered[s])continue;
    if(matches.some(e=>!requests.some(q=>q.operation===e.operation)))
      out.diagnostics.push(k+": unpaired result operation");
    // It is not a cross-source timestamp ordering claim. 'after' requires
    // independently verified causal relation to the exact request event.
    const outcomes=[];
    for(const q of requests) {
      const expectedOrigin={scope:q.scope,life:q.life,route:q.route,callback:q.callback,
        requestId:q.id,operation:q.operation};
      const rs=matches.filter(e=>e.operation===q.operation);
      if(rs.length!==1||rs[0].owner!==q.sink||
         rs[0].after!==q.id||!eq(rs[0].origin,expectedOrigin)||
         !resultStatus[k].includes(rs[0].status)||rs[0].proof!=="fixture-positive"){
        outcomes.push({operation:q.operation,status:unknown});
      } else outcomes.push({operation:q.operation,status:rs[0].status.toUpperCase()});
    }
    out.results[k]=outcomes;
  }
  // Actual net displacement (never causal attribution or continuous stillness)
  // requires a closed qualified pair in an explicitly shared spatial frame.
  const m=bySource.motion;
  if(covered.motion&&m.length===2&&m.every(e=>e.kind==="motion-sample"&&
    e.owner===receipt.owners.motor&&e.proof==="fixture-measured"&&
    Number.isFinite(e.sampleTime)&&Array.isArray(e.position)&&e.position.length===3&&
    e.position.every(Number.isFinite)&&has(e,["coordinateFrame","units","clock"]))) {
    if(m[1].sampleTime>m[0].sampleTime&&m[0].coordinateFrame===m[1].coordinateFrame&&
      m[0].clock===m[1].clock&&m[0].units===m[1].units) {
      const delta=Math.hypot(...m[1].position.map((v,i)=>v-m[0].position[i]));
      if(Number.isFinite(delta))out.actualMotion={netDelta:delta,
        units:m[0].units,interval:m[1].sampleTime-m[0].sampleTime,clock:m[0].clock,
        causalAttribution:"NOT_ESTABLISHED",continuousMotion:"NOT_ESTABLISHED"};
    }
  }
  // Distinct positive sampled animation state; no inference from bool/trigger.
  const p=bySource.pose;
  if(covered.pose&&p.length===1&&p[0].kind==="pose-sample"&&p[0].owner===receipt.owners.animator&&
    p[0].proof==="fixture-measured"&&has(p[0],["state","sampleTime","clock"])&&Number.isFinite(p[0].sampleTime)){
    out.actualPose={state:p[0].state,causalAttribution:"NOT_ESTABLISHED"};
  }
  return finish(out.diagnostics.length||out.admission===unknown||
    Object.values(out.results).some(v=>v===unknown||Array.isArray(v)&&v.some(x=>x.status===unknown))||
    out.actualMotion===unknown||out.actualPose===unknown?"INCONCLUSIVE":"PASS");
}
const S={build:"synthetic-build",sceneEpoch:1,managerEpoch:2,roundEpoch:3,mode:"sa1",rule:"TD.jm=false"};
const life={side:"side-a",slot:0,birthEpoch:4,objectRef:"object-a"};
const owners={controller:"controller-a",motor:"agent-a",animator:"animator-a",scheduler:"scheduler-a"};
const route={generation:5,goalRef:"marker-a"},callback={id:"admission-9"};
const eqScope={scope:S,life,route,callback};
function event(source,seq,kind,fields={}){return {id:source+"-"+seq,source,seq,kind,...eqScope,...fields};}
function request(seq,k,sink,value){return event("decision",seq,k+"-request",{owner:owners.controller,sink,operation:k+"-op",value});}
function positive(source,seq,k,q,status){return event(source,seq,k,{owner:q.sink,operation:q.operation,status,after:q.id,
  origin:{scope:q.scope,life:q.life,route:q.route,callback:q.callback,requestId:q.id,operation:q.operation},
  proof:"fixture-positive"});}
function good() {
  const motor=request(2,"motor",owners.motor,6),anim=request(3,"anim",owners.animator,true),
    routeReq=request(4,"route",owners.motor,"marker-a"),wait=request(5,"wait",owners.scheduler,"wait-duration");
  const all=[event("decision",1,"admission",{status:"admitted",owner:owners.controller}),motor,anim,routeReq,wait,
    event("decision",6,"callback-close",{owner:owners.controller}),
    positive("engine",20,"motor-ack",motor,"accepted"),positive("engine",21,"anim-ack",anim,"applied"),
    positive("engine",22,"route-result",routeReq,"arrived"),positive("scheduler",2,"wait-terminal",wait,"completed"),
    event("motion",101,"motion-sample",{owner:owners.motor,proof:"fixture-measured",sampleTime:1,position:[0,0,0],coordinateFrame:"world",units:"u",clock:"measurement"}),
    event("motion",102,"motion-sample",{owner:owners.motor,proof:"fixture-measured",sampleTime:3,position:[3,4,0],coordinateFrame:"world",units:"u",clock:"measurement"}),
    event("pose",9,"pose-sample",{owner:owners.animator,proof:"fixture-measured",state:"observed-run-pose",sampleTime:3,clock:"measurement"})];
  const coverage=sources.map(source=>{let seq=all.filter(e=>e.source===source).map(e=>e.seq);
    return {source,first:seq[0],last:seq[seq.length-1],closed:true,lost:0,authority:"qualified-fixture"};});
  return JSON.parse(JSON.stringify({scope:S,life,owners,route,callback,tier:"synthetic",authority:"qualified-fixture",events:all,coverage}));
}
function drop(r,id){r.events=r.events.filter(e=>e.id!==id);}
function el(r,id){return r.events.find(e=>e.id===id);}
function cov(r,s){return r.coverage.find(e=>e.source===s);}
function assert(b,s){if(!b)throw Error(s);}
const cases={
 complete(r,o) {assert(o.verdict==="PASS"&&o.admission==="ADMITTED"&&o.results.motor[0].status==="ACCEPTED"&&
   o.results.wait[0].status==="COMPLETED"&&o.actualMotion.netDelta===5&&o.actualPose.state==="observed-run-pose","complete evidence");},
 decision_gap(r){drop(r,"decision-3");return o=>assert(o.admission===unknown&&o.requests.motor===unknown&&o.results.wait===unknown,"dropped command cannot certify absence");},
 reorder(r){let a=r.events.findIndex(e=>e.id==="decision-2"),b=r.events.findIndex(e=>e.id==="decision-3");[r.events[a],r.events[b]]=[r.events[b],r.events[a]];return o=>assert(o.admission===unknown&&o.requests.anim===unknown,"out of order");},
 source_open(r){cov(r,"decision").closed=false;return o=>assert(o.admission===unknown,"open callback");},
 explicit_loss(r){cov(r,"scheduler").lost=1;return o=>assert(o.results.wait===unknown,"declared loss");},
 foreign_birth(r){el(r,"scheduler-2").life.birthEpoch=1;return o=>assert(o.results.wait===unknown&&o.results.motor[0].status==="ACCEPTED","foreign birth not matched");},
 old_route_origin(r){el(r,"scheduler-2").origin.route.generation=4;return o=>assert(o.results.wait[0].status===unknown,"old origin");},
 wrong_owner(r){el(r,"engine-20").owner="different-agent";return o=>assert(o.results.motor[0].status===unknown,"wrong owner");},
 mismatched_cause(r){el(r,"engine-22").after="decision-2";return o=>assert(o.results.route[0].status===unknown,"route result wrong causal parent");},
 removed_motion(r){drop(r,"motion-102");return o=>assert(o.results.motor[0].status==="ACCEPTED"&&o.actualMotion===unknown,"request acceptance not motion");},
 wrong_spatial_frame(r){el(r,"motion-102").coordinateFrame="camera";return o=>assert(o.actualMotion===unknown,"different measurement frame");},
 zero_delta(r){el(r,"motion-102").position=[0,0,0];return o=>assert(o.actualMotion.netDelta===0&&o.actualMotion.continuousMotion==="NOT_ESTABLISHED","zero net delta not continuous stop");},
 missing_pose(r){drop(r,"pose-9");return o=>assert(o.results.anim[0].status==="APPLIED"&&o.actualPose===unknown,"setter proof not pose");},
 wrong_source_kind(r){el(r,"scheduler-2").kind="motor-ack";return o=>assert(o.results.wait===unknown,"source role mismatch");},
 wrong_pose_evidence(r){el(r,"pose-9").proof="setter-only";return o=>assert(o.actualPose===unknown,"setter not sampled pose");},
 duplicate_event(r){r.events.push(JSON.parse(JSON.stringify(el(r,"scheduler-2"))));return o=>assert(o.verdict==="INVALID"&&o.results.wait===unknown,"duplicate event");},
 skip_with_events(r){el(r,"decision-1").status="skipped";return o=>assert(o.admission===unknown&&o.requests.wait===unknown,"skip contradicts commands");},
 skip_complete(r){r.events=r.events.filter(e=>e.source!=="decision"||["admission","callback-close"].includes(e.kind));
   el(r,"decision-1").status="skipped";el(r,"decision-6").seq=2;cov(r,"decision").last=2;
   // Orphan results deliberately retained; no current request gets credit.
   return o=>assert(o.admission==="SKIPPED"&&o.requests.wait===absent&&o.results.wait===unknown&&o.verdict==="INCONCLUSIVE","orphan result cannot be explained");},
 skip_complete(r){r.events=r.events.filter(e=>["motion","pose"].includes(e.source)||["admission","callback-close"].includes(e.kind));
   el(r,"decision-1").status="skipped";el(r,"decision-6").seq=2;cov(r,"decision").last=2;
   for(const s of ["engine","scheduler"]){cov(r,s).last=cov(r,s).first-1;}
   return o=>assert(o.admission==="SKIPPED"&&o.requests.wait===absent&&o.results.wait==="UNEXERCISED_THIS_CALLBACK","no new scoped request, not no old pending work");},
 cross_source_delivery(r){r.events.sort((a,b)=>a.source.localeCompare(b.source));
   return o=>assert(o.verdict==="PASS"&&o.results.wait[0].status==="COMPLETED","cross-source delivery order not temporal sequence");},
 duplicate_terminal_ticket(r){let e=JSON.parse(JSON.stringify(el(r,"scheduler-2")));e.id="scheduler-3";e.seq=3;r.events.push(e);cov(r,"scheduler").last=3;
   return o=>assert(o.results.wait[0].status===unknown&&o.verdict==="INCONCLUSIVE","two terminal records for same ticket");},
 partial_ack(r){el(r,"engine-20").status="partial";return o=>assert(o.results.motor[0].status==="PARTIAL"&&o.actualMotion.causalAttribution==="NOT_ESTABLISHED","partial receipt not inferred effect");},
 fake_device_promotion(r){r.tier="device";return o=>assert(o.verdict==="INCONCLUSIVE"&&o.admission===unknown,"synthetic checker cannot certify device");},
 foreign_rule(r){el(r,"decision-2").scope.rule="TD.jm=true";return o=>assert(o.requests.motor===unknown,"wrong rule");},
 unproved_terminal(r){el(r,"scheduler-2").proof="timer-expired";return o=>assert(o.results.wait[0].status===unknown,"deadline not terminal");}
};
let results={};
for(const [name,test] of Object.entries(cases)){const r=good();
 try{if(name==="complete")test(r,analyze(r));else test(r)(analyze(r));results[name]="PASS";}
 catch(e){results[name]=e.message;}}
assert(Object.values(results).every(v=>v==="PASS"),JSON.stringify(results));
console.log(JSON.stringify({schema:"synthetic-tdm-observation-oracle-v1",cases:results,
  count:Object.keys(results).length,originalRuns:0,androidRuns:0,gameplayChanges:false},null,2));
