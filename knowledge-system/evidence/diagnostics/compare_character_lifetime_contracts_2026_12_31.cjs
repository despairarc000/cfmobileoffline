"use strict";
// Pure fictional game lifecycle contract comparison. No game APIs, files, hooks or engine emulation.
// Every fixture is composed of authenticated (or deliberately unauthenticated) observations.
// A decision models eligibility of a hypothetical operation, not execution of that operation.
const A="ALLOW", R="REJECT", U="UNRESOLVED";
const modes=["TDM","ELIM","FFA","MELEE"];
const kinds=["actorWork","retirement","bookkeeping","replacement","survivorDebit","reactivation","roundRollover","ready"];
const policies=["roleSeparated","blanketDeadGate","slotOnly","addressOnly","lifeOnly","fixedWait"];
const key=l=>[l.manager,l.round,l.slot,l.object,l.life].join("/");
const id=(life,slot="s0",object="p0",round="r1",manager="m1")=>({manager,round,slot,object,life});
const current=(s,l)=>s.active.get(l.slot);
const managerSubject=(round="r1",manager="m1")=>id("managerContext","@manager","@manager",round,manager);
const ownedBy={actorWork:"behavior",retirement:"lifeOwner",bookkeeping:"ledger",replacement:"manager",survivorDebit:"manager",reactivation:"lifeOwner",roundRollover:"manager",ready:"lifeOwner"};
const unique=new Set(["retirement","bookkeeping","replacement","survivorDebit","reactivation","roundRollover"]);
const obligation=(e)=>e.kind+":"+key(e.origin);
const same=(a,b)=>a&&b&&key(a)===key(b);
const ctx=(s,l)=>s.manager===l.manager&&s.round===l.round;
function fixture(mode){
  const x=id("a0"), mate=id("b0","s1","p1");
  return {mode,status:"open",manager:"m1",round:"r1",
    active:new Map([[x.slot,x],[mate.slot,mate]]),
    records:new Map([[key(x),{dead:false,bound:true,healthReady:true,birthTicket:"boot-a"}], [key(mate),{dead:false,bound:true,healthReady:true,birthTicket:"boot-b"}]]),
    jobs:new Map(), obligations:new Map(),seenOriginal:new Map(), anomalies:0};
}
const record=(s,l)=>s.records.get(key(l));
const mark=(s,l,fields)=>Object.assign(record(s,l),fields);
function observe(s,e){
  // Observed history is independent of the proposed candidate outcome.
  switch(e.op){
    case "DEATH": mark(s,e.life,{dead:true}); break;
    case "SCOPE": Object.assign(s,e.value); break;
    case "REQUEST_REMOVAL": mark(s,e.life,{removalRequested:true});break;
    case "REMOVED": mark(s,e.life,{removed:true});break;
    case "BIND": if(e.authenticated&&e.birthTicket){
      const prior=record(s,e.life);
      if(prior){
        if(prior.birthTicket!==e.birthTicket)prior.ambiguous=true;
        break; // A duplicate report or contradictory birth cannot revive an old record.
      }
      s.active.set(e.life.slot,e.life);
      s.records.set(key(e.life),{dead:false,bound:true,healthReady:false,removed:false,birthTicket:e.birthTicket});
    }break;
    case "HEALTH_READY": mark(s,e.life,{healthReady:true});break;
    case "REGISTER": s.jobs.set(e.job.ticket,{...e.job,state:"pending"});break;
    case "CANCEL": s.jobs.get(e.ticket).state="cancelled";break;
    case "DELIVER": {const j=s.jobs.get(e.ticket);j.state="delivered";if(unique.has(j.kind))s.obligations.set(obligation(j),"pendingOutcome");break;}
    case "COMMIT_OBSERVED": {const j=s.jobs.get(e.ticket);if(j.state!=="delivered")throw Error("Commit without delivery"); s.obligations.set(obligation(j),"committed");break;}
    case "ORIGINAL": {
      const k=e.life.life+":"+e.effect+":"+e.eventId;
      if(s.seenOriginal.has(k))s.anomalies++;
      s.seenOriginal.set(k,(s.seenOriginal.get(k)||0)+1); break;
    }
    default:throw Error("Unknown observed event "+e.op);
  }
}
function roleSeparated(s,e){
  if(!e.authenticated||!e.origin||!e.target||!e.owner||!e.ticket||!kinds.includes(e.kind))return U;
  const j=s.jobs.get(e.ticket);
  if(!j||!same(j.origin,e.origin)||j.owner!==e.owner||j.kind!==e.kind||ownedBy[e.kind]!==e.owner)return U;
  if(j.state!=="pending")return R;
  if(unique.has(e.kind)){
    const status=s.obligations.get(obligation(e));
    if(status==="committed")return R;
    if(status==="pendingOutcome")return U;
  }
  // Whole-round disposition is a manager obligation, never the selected actor's lifetime.
  if(e.kind==="roundRollover"){
    if(e.origin.slot!=="@manager"||!same(e.origin,e.target))return U;
    if(!ctx(s,e.origin)||s.status==="closed")return R;
    if(s.status!=="open")return U;
    return s.mode==="ELIM"&&e.intermediateConfirmed===true?A:R;
  }
  const old=record(s,e.origin);
  const target=record(s,e.target);
  if(!old||old.ambiguous||target?.ambiguous)return U;
  if(e.kind==="actorWork"){
    if(!same(e.origin,e.target)||!same(current(s,e.target),e.target)||!ctx(s,e.origin))return R;
    if(old.dead||old.removed)return R;
    return s.status==="open"?A:s.status==="closed"?R:U;
  }
  // Actor-local original retirement can outlive the manager's permission for replacement.
  // Even an apparently authenticated old ticket cannot mutate an address rebound to a fresh life.
  if(e.kind==="retirement"||e.kind==="bookkeeping"){
    if(!same(e.origin,e.target)||!old.dead||old.removed)return R;
    if([...s.active.values()].some(v=>v.object===e.origin.object&&!same(v,e.origin)))return R;
    // Bookkeeping admission here is old-life authority within its authenticated original ledger;
    // a shared ledger's continued old-scope binding is not known in this fixture after a scope change.
    // Unresolved is not a command to drop the original event. ORIGINAL observations remain independent.
    if(e.kind==="bookkeeping"&&!ctx(s,e.origin))return U;
    return A;
  }
  // Everything below requests new state in a manager or actor, so needs current context authority.
  if(!ctx(s,e.origin)||!ctx(s,e.target))return R;
  if(s.status==="closed")return R;
  if(s.status!=="open")return U;
  if(e.kind==="survivorDebit"){
    return s.mode==="ELIM"&&old.dead&&old.removalRequested&&same(e.origin,e.target)&&same(current(s,e.origin),e.origin)?A:R;
  }
  if(e.kind==="replacement"){
    // This is eligibility of a manager request, not proof of removal, completed spawn or readiness.
    return s.mode==="TDM"&&old.dead&&old.removalRequested&&same(e.origin,e.target)&&same(current(s,e.origin),e.origin)?A:R;
  }
  if(e.kind==="reactivation"){
    return ["FFA","MELEE"].includes(s.mode)&&old.dead&&!old.removed&&same(e.origin,e.target)&&same(current(s,e.origin),e.origin)?A:R;
  }
  if(e.kind==="ready"){
    // No inferred successor: use separately authenticated new binding and health.
    if(!same(e.origin,e.target)||!same(current(s,e.target),e.target)||!target||target.dead||target.removed)return R;
    return target.bound&&target.healthReady?A:U;
  }
  throw Error("Unhandled "+e.kind);
}
function decide(policy,s,e){
  const truth=roleSeparated(s,e);
  if(policy==="roleSeparated")return truth;
  // Alternatives intentionally omit authorities to expose what those shortcuts fail to distinguish.
  if(policy==="blanketDeadGate"){
    const old=e.origin&&record(s,e.origin);
    if(old&&old.dead)return R; return truth;
  }
  if(policy==="slotOnly"||policy==="addressOnly"){
    if(e.kind!=="actorWork")return truth;
    const cmp=policy==="slotOnly"?"slot":"object";
    if(!e.origin||!e.target)return U;
    const target=record(s,e.target);
    if(!target||target.dead||target.removed)return R;
    return e.origin[cmp]===e.target[cmp]&&s.status==="open"?A:R;
  }
  if(policy==="lifeOnly"){
    if(!e.origin||!e.target)return U;
    if(!same(e.origin,e.target))return R;
    const old=record(s,e.origin); if(!old)return U;
    // Assumes a matching live identity suffices for any live action,
    // and matching dead identity suffices for all cleanup, including manager operations.
    return e.kind==="ready"||e.kind==="actorWork"?(!old.dead?A:R):(old.dead?A:R);
  }
  if(policy==="fixedWait"){
    // Illustrative threshold only. Time is a proxy for completed teardown/readiness here.
    if(e.kind==="ready")return e.elapsedFrames>=180?A:R;
    if(["replacement","reactivation","survivorDebit","roundRollover"].includes(e.kind))return truth;
    return truth;
  }
  throw Error("Bad policy");
}
// Test oracles authored from each fixture's intended event ordering, independently of the rules above.
// Scenario execution records decisions only, while continuing to consume authentic observation fixtures.
function run(){
  const source={schema:"fictional-character-lifecycle-contract-comparison-v1",evidence:"synthetic model only; no original game execution",scenarios:0,probes:0,byFamily:{},policies:Object.fromEntries(policies.map(p=>[p,{correct:0,wrong:0,unexpectedAllow:0,unexpectedReject:0,unexpectedUnknown:0,firstFailures:[]}]))};
  const originalStream={observations:0,distinct:0,duplicateNotices:0};
  const families={};
  function scenario(family,mode,name,build){
    source.scenarios++;
    const row=families[family]??={scenarios:0,probes:0,expected:{allow:0,reject:0,unresolved:0}};
    row.scenarios++;row.mismatches??=Object.fromEntries(policies.map(p=>[p,0])); const s=fixture(mode);
    const x=current(s,id("a0")), mate=current(s,id("b0","s1"));
    const obs=e=>observe(s,e);
    const reg=(ticket,origin,kind,owner="behavior")=>obs({op:"REGISTER",job:{ticket,origin,kind,owner}});
    const probe=(label,kind,ticket,origin,target,expect,extra={})=>{
      const e={kind,ticket,origin,target,owner:"behavior",authenticated:true,elapsedFrames:0,...extra};
      source.probes++;row.probes++;row.expected[expect.toLowerCase()]++;
      for(const p of policies){
        const got=decide(p,s,e),stat=source.policies[p];
        if(got===expect)stat.correct++;
        else{
          stat.wrong++;row.mismatches[p]++;
          if(got===A)stat.unexpectedAllow++;
          else if(got===R)stat.unexpectedReject++;
          else stat.unexpectedUnknown++;
          if(stat.firstFailures.length<5)stat.firstFailures.push({scenario:name,mode,probe:label,expected:expect,actual:got});
        }
      }
    };
    build({s,x,mate,obs,reg,probe});
    originalStream.distinct+=s.seenOriginal.size;
    originalStream.duplicateNotices+=s.anomalies;
    originalStream.observations+=[...s.seenOriginal.values()].reduce((a,b)=>a+b,0);
  }
  const perms=xs=>xs.length===0?[[]]:xs.flatMap((x,i)=>perms(xs.filter((_,j)=>i!==j)).map(t=>[x,...t]));
  // Family 1: death, cancellation, scheduled completion, match end, and retirement.
  // Oracle for work is deliberately rank-based, not a call to the policy or its state.
  for(const mode of modes)for(const order of perms(["death","cancel","work","end"])){
    scenario("ordering",mode,order.join("-"),({x,mate,obs,reg,probe})=>{
      reg("work",x,"actorWork");reg("mate",mate,"actorWork");reg("retire",x,"retirement","lifeOwner");reg("score",x,"bookkeeping","ledger");
      const workBeforeEverything=order[0]==="work";
      const endsAfterWork=order.indexOf("end")>order.indexOf("work");
      for(const step of order){
        if(step==="death"){
          obs({op:"DEATH",life:x});
          obs({op:"ORIGINAL",life:x,effect:"score",eventId:"d"});
          obs({op:"ORIGINAL",life:x,effect:"presentation",eventId:"d"});
          probe("valid retirement even during closed context","retirement","retire",x,x,A,{owner:"lifeOwner"});
          probe("original-life bookkeeping","bookkeeping","score",x,x,A,{owner:"ledger"});
          obs({op:"DELIVER",ticket:"retire"});
          probe("duplicate retirement completion","retirement","retire",x,x,R,{owner:"lifeOwner"});
        }else if(step==="cancel")obs({op:"CANCEL",ticket:"work"});
        else if(step==="end")obs({op:"SCOPE",value:{status:"closed"}});
        else{
          probe("first work arrival","actorWork","work",x,x,workBeforeEverything?A:R);
          probe("unrelated living actor","actorWork","mate",mate,mate,endsAfterWork?A:R);
          obs({op:"DELIVER",ticket:"work"});
        }
      }
    });
  }
  // Family 2: retained vs replacement identities, including same address and same slot, or moved object.
  for(const mode of modes)for(const sameAddress of [true,false])for(const sameSlot of [true,false])for(const sameRound of [true,false])for(const sameManager of [true,false]){
    // These are abstract alias fixtures. Different address cases for retained modes are negative identity controls, not claimed stock reactivation paths.
    scenario("alias",mode,[sameAddress,sameSlot,sameRound,sameManager].join("/"),({x,mate,obs,reg,probe})=>{
      reg("old",x,"actorWork");reg("mate",mate,"actorWork");reg("retire",x,"retirement","lifeOwner");reg("score",x,"bookkeeping","ledger");
      obs({op:"DEATH",life:x});obs({op:"REQUEST_REMOVAL",life:x});
      const y=id("a1",sameSlot?"s0":"s2",sameAddress?"p0":"p2",sameRound?"r1":"r2",sameManager?"m1":"m2");
      obs({op:"SCOPE",value:{manager:y.manager,round:y.round}});
      obs({op:"BIND",life:y,authenticated:true,birthTicket:"bind-fresh"});obs({op:"HEALTH_READY",life:y});reg("fresh",y,"actorWork");
      probe("old job arrives at new actor","actorWork","old",x,y,R);
      probe("new life job","actorWork","fresh",y,y,A);
      probe("dead old job","actorWork","old",x,x,R);
      probe("old retirement at potentially reused address","retirement","retire",x,x,sameAddress?R:A,{owner:"lifeOwner"});
      probe("old bookkeeping must resolve its original ledger","bookkeeping","score",x,x,sameAddress?R:(sameManager&&sameRound?A:U),{owner:"ledger"});
      if(sameRound&&sameManager)probe("unrelated live actor unaffected","actorWork","mate",mate,mate,A);
      else probe("old-scope unrelated event not silently promoted","actorWork","mate",mate,mate,R);
    });
  }
  // Family 3: current manager permission cannot be backed by old actor alone.
  for(const mode of modes)for(const status of ["open","closed","unknown"])for(const requested of [true,false])for(const originCurrent of [true,false]){
    scenario("manager",mode,[status,requested,originCurrent].join("/"),({x,obs,reg,probe})=>{
      obs({op:"DEATH",life:x});if(requested)obs({op:"REQUEST_REMOVAL",life:x});
      obs({op:"SCOPE",value:{status,round:originCurrent?"r1":"r2"}});
      const scope=originCurrent?(status==="open"?A:status==="closed"?R:U):R;
      for(const kind of ["replacement","survivorDebit","reactivation","roundRollover"]){
        const owner=ownedBy[kind], subject=kind==="roundRollover"?managerSubject():x;reg(kind,subject,kind,owner);
        const modeOK=kind==="replacement"?mode==="TDM"&&requested:kind==="survivorDebit"?mode==="ELIM"&&requested:kind==="reactivation"?["MELEE","FFA"].includes(mode):mode==="ELIM";
        const expect=scope===A?(modeOK?A:R):scope;
        probe(kind,kind,kind,subject,subject,expect,{owner,intermediateConfirmed:true});
      }
      reg("retire",x,"retirement","lifeOwner");probe("retire original actor independently of manager permission","retirement","retire",x,x,A,{owner:"lifeOwner"});reg("score",x,"bookkeeping","ledger");probe("do not book an old round against current ledger","bookkeeping","score",x,x,originCurrent?A:U,{owner:"ledger"});
    });
  }
  // Family 4: elapsed time and request must not prove new readiness.
  for(const mode of modes)for(const elapsedFrames of [0,180,1000])for(const bound of [false,true])for(const healthReady of [false,true]){
    scenario("readiness",mode,[elapsedFrames,bound,healthReady].join("/"),({x,obs,reg,probe})=>{
      obs({op:"DEATH",life:x});obs({op:"REQUEST_REMOVAL",life:x});
      const y=id("a1","s0",["FFA","MELEE"].includes(mode)?"p0":"p2");
      obs({op:"BIND",life:y,authenticated:bound,birthTicket:"bind-fresh"});
      if(bound&&healthReady)obs({op:"HEALTH_READY",life:y});
      reg("ready",y,"ready","lifeOwner");
      probe("new life readiness independent of time and request","ready","ready",y,y,bound&&healthReady?A:U,{owner:"lifeOwner",elapsedFrames,authenticated:bound});
    });
  }
  // Independent edge controls, including explicit engine removal completion, terminal elimination,
  // wrong component/operation, duplicate observations and ambiguous evidence.
  for(const mode of modes){
    scenario("edgeControls",mode,"separate-owners-and-identities",({s,x,mate,obs,reg,probe})=>{
      obs({op:"DEATH",life:x});obs({op:"REQUEST_REMOVAL",life:x});
      reg("retire",x,"retirement","lifeOwner");reg("mate",mate,"actorWork");reg("work",x,"actorWork","behavior");reg("retire2",x,"retirement","lifeOwner");obs({op:"CANCEL",ticket:"retire2"});
      probe("known cancelled retirement must not be fabricated as delivered","retirement","retire2",x,x,R,{owner:"lifeOwner"});
      probe("wrong component","retirement","retire",x,x,U,{owner:"movement"});
      probe("wrong ticket","retirement","unknown",x,x,U,{owner:"lifeOwner"});
      probe("wrong operation","bookkeeping","retire",x,x,U,{owner:"lifeOwner"});
      probe("unauthenticated event","retirement","retire",x,x,U,{owner:"lifeOwner",authenticated:false});
      probe("cannot retire another actor","retirement","retire",x,mate,R,{owner:"lifeOwner"});
      probe("request does not imply removal","retirement","retire",x,x,A,{owner:"lifeOwner"});
      obs({op:"REMOVED",life:x});
      probe("post-removal second retirement not authorized","retirement","retire",x,x,R,{owner:"lifeOwner"});
      probe("unrelated actor job","actorWork","mate",mate,mate,A);
      obs({op:"ORIGINAL",life:x,effect:"score",eventId:"d"});
      obs({op:"ORIGINAL",life:x,effect:"score",eventId:"d"});
      obs({op:"ORIGINAL",life:x,effect:"presentation",eventId:"p"});
      // Duplicate seen once as an anomaly, never fabricated/suppressed as a candidate repair.
      if(s.anomalies!==1||[...s.seenOriginal.values()].reduce((a,b)=>a+b,0)!==3)throw Error("Lost original observations");
      const round=managerSubject();reg("roll",round,"roundRollover","manager");
      probe("terminal or unconfirmed rollover","roundRollover","roll",round,round,R,{owner:"manager",intermediateConfirmed:false});
      probe("manager rollover independent of removed actor","roundRollover","roll",round,round,mode==="ELIM"?A:R,{owner:"manager",intermediateConfirmed:true});
    });
  }
  // Cross-ticket duplicate: delivery without confirmed result is not absence or success;
  // confirmed completion makes the old unique obligation terminal, even if a new ticket appears.
  for(const mode of modes)for(const kind of ["retirement","bookkeeping","replacement","survivorDebit","reactivation","roundRollover"]){
    const allowed=kind==="retirement"||kind==="bookkeeping"||(kind==="replacement"&&mode==="TDM")||(kind==="survivorDebit"&&mode==="ELIM")||(kind==="reactivation"&&["FFA","MELEE"].includes(mode))||(kind==="roundRollover"&&mode==="ELIM");
    if(!allowed) continue;
    scenario("crossTicket",mode,kind,({x,obs,reg,probe})=>{
      obs({op:"DEATH",life:x});obs({op:"REQUEST_REMOVAL",life:x});
      const owner=ownedBy[kind],subject=kind==="roundRollover"?managerSubject():x;
      reg("first",subject,kind,owner);reg("other",subject,kind,owner);
      probe("first eligible",""+kind,"first",subject,subject,A,{owner,intermediateConfirmed:true});
      obs({op:"DELIVER",ticket:"first"});
      probe("second ticket while outcome unknown",kind,"other",subject,subject,U,{owner,intermediateConfirmed:true});
      obs({op:"COMMIT_OBSERVED",ticket:"first"});
      probe("second ticket after confirmed disposition",kind,"other",subject,subject,R,{owner,intermediateConfirmed:true});
      reg("third",subject,kind,"unrelated");probe("different owner cannot mint role authority",kind,"third",subject,subject,U,{owner:"unrelated",intermediateConfirmed:true});
    });
  }
  // An authenticated event stream still needs collision detection: a duplicated birth report
  // is not new life, a distinct birth report reusing an entire supposedly unique key is contradictory.
  for(const mode of modes){
    scenario("fullKeyReuse",mode,"duplicate-vs-conflicting-birth",({s,x,obs,reg,probe})=>{
      obs({op:"DEATH",life:x});reg("retire",x,"retirement","lifeOwner");reg("action",x,"actorWork","behavior");
      obs({op:"BIND",life:x,authenticated:true,birthTicket:"boot-a"});
      probe("duplicate original bind did not revive dead actor","actorWork","action",x,x,R);
      probe("duplicate bind does not erase original retirement authority","retirement","retire",x,x,A,{owner:"lifeOwner"});
      obs({op:"BIND",life:x,authenticated:true,birthTicket:"contradictory-fresh"});
      probe("distinct birth with same supposedly unique key is unresolved","retirement","retire",x,x,U,{owner:"lifeOwner"});
      probe("unknown which life receives work","actorWork","action",x,x,U);
      if(!record(s,x).dead)throw Error("Identity collision resurrected a life");
    });
  }
  source.byFamily=families;
  source.originalObservationStream=originalStream;
  if(source.policies.roleSeparated.wrong!==0)throw Error(JSON.stringify(source.policies.roleSeparated));
  for(const p of policies.slice(1))if(!source.policies[p].wrong)throw Error("Non-discriminating fixtures for "+p);
  return source;
}
const receipt=run();
if(typeof module!=="undefined")module.exports={receipt,fixture,id,managerSubject,key,observe,decide,roleSeparated,run};
if(typeof module==="undefined"||(typeof require!=="undefined"&&require.main===module))console.log(JSON.stringify(receipt,null,2));
