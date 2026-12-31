"use strict";
// Synthetic receipt-shape validation only. No game APIs, native bytes, devices or gameplay execution.
// A literal attestation field cannot authenticate itself. Fixture shape PASS never certifies a real game.
const CLAIMS={TDM_REPLACE:"TDM",TDM_CLOSED_NO_REPLACE:"TDM",ELIM_INTERMEDIATE:"ELIM",ELIM_TERMINAL:"ELIM",FFA_REACTIVATE:"FFA",MELEE_REACTIVATE:"MELEE"};
const RULES={TDM:"individual_replacement",ELIM:"survivor_round",FFA:"retained_ffa",MELEE:"retained_melee"};
const STREAMS=["scope","birth","health","death","score","presentation","retirement","disposition","round","scene","late_effect"];
const nonempty=x=>typeof x==="string"&&x.length>0;
const tuple=(...x)=>JSON.stringify(x);
const scopeKey=s=>tuple(s.build,s.sceneEpoch,s.managerEpoch,s.roundEpoch,s.mode,s.rule);
const lifeKey=(a,s)=>tuple(scopeKey(s),a.side,a.slot,a.birthId);
const result=(shapeVerdict,reason)=>({shapeVerdict,reason,
  actualGameVerdict:"INCONCLUSIVE",runtimeCertified:false});
function judge(r){
  const invalid=x=>result("INVALID",x), unclear=x=>result("INCONCLUSIVE",x), fail=x=>result("FAIL",x);
  if(!r||r.schema!=="character-lifetime-observation-v1"||!(r.claim in CLAIMS)
    ||!Array.isArray(r.scopes)||!Array.isArray(r.actors)||!Array.isArray(r.events))return invalid("malformed envelope");
  const mode=CLAIMS[r.claim], scopeMap=new Map(),fullScopes=new Set();
  for(const s of r.scopes){
    if(!["ref","build","sceneEpoch","managerEpoch","roundEpoch","mode","rule"].every(k=>nonempty(s[k]))||RULES[s.mode]!==s.rule
      ||scopeMap.has(s.ref)||fullScopes.has(scopeKey(s)))return invalid("ambiguous scope/rule identity");
    scopeMap.set(s.ref,s);fullScopes.add(scopeKey(s));
  }
  if(!scopeMap.has(r.originScope)||scopeMap.get(r.originScope).mode!==mode)return invalid("claim/observed scope mode mismatch");
  const actors=new Map(),lifeKeys=new Set();
  for(const a of r.actors){
    if(!["ref","scope","side","slot","birthId","objectId","ownerComponent"].every(k=>nonempty(a[k]))||!scopeMap.has(a.scope)||actors.has(a.ref))return invalid("actor reference malformed");
    const k=lifeKey(a,scopeMap.get(a.scope));if(lifeKeys.has(k))return invalid("distinct actor records reuse full life key");
    lifeKeys.add(k);actors.set(a.ref,a);
  }
  const old=actors.get(r.oldActor), fresh=r.newActor?actors.get(r.newActor):null;
  if(!old||old.scope!==r.originScope||r.newActor&&!fresh)return invalid("expected actor reference not resolvable");
  // Deduplicate transport notices ONLY by producer + receipt ID, requiring exact same ordered payload.
  const seen=new Map(),order=new Map(),es=[];
  for(const e of r.events){
    if(!nonempty(e.id)||!nonempty(e.producer)||!nonempty(e.kind)||!scopeMap.has(e.scope)
      ||!Number.isSafeInteger(e.seq)||e.seq<0||e.actor&&!actors.has(e.actor)||e.receiver&&!actors.has(e.receiver))return invalid("event malformed or unresolved reference");
    const k=tuple(e.scope,e.producer,e.id),canonical=JSON.stringify(Object.keys(e).sort().map(n=>[n,e[n]]));
    if(seen.has(k)){if(seen.get(k)!==canonical)return invalid("conflicting same event receipt");continue;}
    seen.set(k,canonical);
    if(order.has(e.seq))return invalid("ambiguous authoritative occurrence ordering");
    order.set(e.seq,e);es.push(e);
  }
  es.sort((a,b)=>a.seq-b.seq); // ingestion order expressly not used.
  if(r.sourceTier!=="synthetic_fixture"||r.provenance!=="fixture-only-attested-order")return unclear("external provenance/order not independently authenticated by this checker");
  const by=(kind,actor=null,scope=null)=>es.filter(e=>e.kind===kind&&(!actor||e.actor===actor)&&(!scope||e.scope===scope));
  const first=(kind,actor=null,scope=null)=>by(kind,actor,scope)[0];
  const allStreams=STREAMS.every(stream=>r.coverage?.streams?.includes(stream));
  const covered=r.coverage?.complete===true&&r.coverage?.gaps===0&&r.coverage?.startSeq===es[0]?.seq&&r.coverage?.endSeq===es.at(-1)?.seq&&allStreams;
  // Logical producer roles are fixture stand-ins, not native class names; every actual role requires separate evidence.
  const requiredRoles={scope_observed:"scope",birth_confirmed:"birth",ready_confirmed:"lifeOwner",death_admitted:"lifeOwner",score_observed:"ledger",presentation_observed:"presentation",
    retirement_requested:"lifeOwner",retirement_completed:"engine",disposition_opportunity:"manager",disposition_requested:"manager",disposition_admitted:"manager",disposition_denied:"manager",disposition_committed:"manager",
    result_admitted:"manager",round_decision:"manager",result_committed:"ledger",scene_load_requested:"manager",scene_activated:"engine",late_effect_requested:"behavior",late_effect_committed:"effectOwner",late_effect_cancelled:"effectOwner"};
  for(const e of es){
    const expectedRole=(["retirement_completed","disposition_requested","disposition_admitted","disposition_denied","disposition_committed"].includes(e.kind)&&["FFA","MELEE"].includes(mode)&&
      (e.kind==="retirement_completed"||e.disposition==="retained_reactivation"))?"lifeOwner":requiredRoles[e.kind];
    if(!expectedRole||e.producer!==expectedRole)return invalid("unknown/mismatched semantic producer");
    if((e.kind==="birth_confirmed"||e.kind==="ready_confirmed"||e.kind==="death_admitted"||e.kind==="retirement_requested"||e.kind==="retirement_completed"||e.kind==="score_observed"||e.kind==="presentation_observed")
      &&(!e.actor||actors.get(e.actor).scope!==e.scope))return invalid("actor-specific scope inconsistent");
    if(["retirement_requested","retirement_completed","disposition_opportunity","disposition_requested","disposition_admitted","disposition_denied","disposition_committed","score_observed","presentation_observed",
      "result_admitted","result_committed","round_decision","scene_load_requested","scene_activated","late_effect_requested","late_effect_committed","late_effect_cancelled"].includes(e.kind)&&!nonempty(e.ticket))return invalid("operation identity absent");
    if(["score_observed","result_committed","disposition_committed","late_effect_committed","presentation_observed","retirement_completed"].includes(e.kind)&&!nonempty(e.effectId))return invalid("committed/observed effect identity absent");
    if(["birth_confirmed","ready_confirmed","death_admitted","score_observed","presentation_observed","retirement_completed","disposition_opportunity","disposition_admitted","disposition_denied","disposition_committed","result_admitted","result_committed","round_decision","scene_activated","late_effect_committed","late_effect_cancelled"].includes(e.kind)&&e.actual!==true)return unclear("event labeled observed/completed without positive observation");
    if(e.disposition==="whole_round_rollover"&&e.actor)return invalid("manager-only whole-round obligation must not use corpse identity");
  }
  const s=first("scope_observed",null,r.originScope);
  if(!s||s.attested!==true)return unclear("current mode/rule/scene/manager/round not independently attested in fixture");
  const b=first("birth_confirmed",old.ref,old.scope), ready=first("ready_confirmed",old.ref,old.scope), death=first("death_admitted",old.ref,old.scope);
  if(!death)return covered?result("UNEXERCISED","covered history contains no death-admission trigger"):unclear("death trigger absent and history incomplete");
  if(!b||!ready||b.seq>ready.seq||ready.seq>death.seq||b.birthId!==old.birthId||ready.component!==old.ownerComponent||ready.hpReady!==true||ready.controllerReady!==true)
    return unclear("old birth and independent pre-death readiness not established");
  if(death.component!==old.ownerComponent)return unclear("death creator/life owner not joined");
  if(new Set(by("death_admitted",old.ref,old.scope).map(e=>e.ticket)).size>1)return fail("distinct confirmed death admissions for one authenticated old life");
  for(const a of actors.values())if(by("birth_confirmed",a.ref,a.scope).some(e=>e.birthId!==a.birthId))return invalid("birth receipt conflicts with actor birth identity");
  // Group actual observed effect notices by FULL scope + producer + qualified effect identity, not local label.
  function effectRecords(kind,predicate){
    let m=new Map();
    for(const e of es.filter(e=>e.kind===kind&&predicate(e))){
      const k=tuple(scopeKey(scopeMap.get(e.scope)),e.producer,e.effectId);
      const signature=tuple(e.actor,e.receiver,e.ticket,e.disposition,e.ledger,e.applicable,e.amount,e.outcome,e.actual,e.receiverAuthenticated,e.observedGate,e.applied);
      if(m.has(k)&&m.get(k).signature!==signature)throw Error("effect identity contradicts payload");
      if(!m.has(k))m.set(k,{signature,e});
    }
    return [...m.values()].map(x=>x.e);
  }
  let scores,visuals,commits,terminalCommits,late,retireResults;
  try{
    scores=effectRecords("score_observed",e=>e.actor===old.ref&&e.scope===old.scope);
    visuals=effectRecords("presentation_observed",e=>e.actor===old.ref&&e.scope===old.scope);
    commits=effectRecords("disposition_committed",e=>e.scope===r.originScope&&(e.actor===old.ref||e.disposition==="whole_round_rollover"&&!e.actor));
    terminalCommits=effectRecords("result_committed",e=>e.scope===r.originScope);
    late=effectRecords("late_effect_committed",e=>e.actor===old.ref&&(!fresh||e.receiver===fresh.ref));
    retireResults=effectRecords("retirement_completed",e=>e.actor===old.ref&&e.scope===old.scope);
  }catch(e){return invalid(e.message);}
  const newBirth=fresh&&first("birth_confirmed",fresh.ref,fresh.scope);
  const newReady=fresh&&first("ready_confirmed",fresh.ref,fresh.scope);
  // Affirmative contradiction needs an authenticated receiver and confirmed effect, not mere request.
  if(fresh&&newBirth&&old.birthId!==fresh.birthId&&late.some(e=>e.receiver===fresh.ref&&e.seq>=newBirth.seq&&e.receiverAuthenticated===true))
    return fail("confirmed old-life effect applied to authenticated new life");
  if(late.some(e=>e.receiverAuthenticated!==true)||late.some(e=>fresh&&(!newBirth||e.seq<newBirth.seq)))return unclear("late effect's actual receiver lifetime/order not corroborated");
  if(scores.filter(e=>e.applicable==="applied").length>1)return fail("distinct committed fixture score effects for one old-life death obligation");
  if(!scores.length||!visuals.length)return unclear("independent score/ledger and presentation receipts missing");
  if(new Set(scores.map(e=>e.applicable)).size>1)return unclear("contradictory score applicability notices");
  const credit=scores[0];
  if(credit.ticket!==death.ticket||!nonempty(credit.ledger)||!["applied","not_applicable"].includes(credit.applicable))
    return unclear("original score applicability/ledger not bound to death");
  if(credit.applicable==="applied"&&(!Number.isFinite(credit.amount)||credit.amount<=0))return unclear("no actual committed score evidence");
  if(credit.applicable==="not_applicable"&&(mode!=="FFA"||credit.observedGate!=="was_false"||credit.applied!==false))return unclear("unproven non-scoring applicability");
  if(visuals.some(e=>e.ticket!==death.ticket||e.actual!==true))return unclear("actual death presentation not independently tied to episode");
  if(retireResults.length>1)return fail("distinct old-life retirement completion effects");
  const rr=first("retirement_requested",old.ref,old.scope), rc=retireResults[0];
  if(new Set(by("retirement_requested",old.ref,old.scope).map(e=>e.ticket)).size>1)return unclear("multiple retirement tickets lack separately reconciled outcomes");
  if(!rr||!rc||rr.seq<death.seq||rc.seq<rr.seq||rr.ticket!==rc.ticket)return unclear("retirement request or its observed completion missing");
  const retained=["FFA","MELEE"].includes(mode);
  if(rc.outcome!==(retained?"old_life_closed":"object_removed")||rc.actual!==true)return unclear("request is not proof of actual removal/retained closure");
  const matchResult=first("result_admitted",null,r.originScope);
  const individual=commits.filter(e=>e.disposition==="individual_replacement"),debits=commits.filter(e=>e.disposition==="survivor_debit"),
    revivals=commits.filter(e=>e.disposition==="retained_reactivation"),rollovers=commits.filter(e=>e.disposition==="whole_round_rollover");
  function reqFor(e){return by("disposition_requested",null,r.originScope).find(q=>q.actor===e.actor&&q.ticket===e.ticket&&q.disposition===e.disposition&&q.seq<=e.seq);}
  function admitted(e){return by("disposition_admitted",null,r.originScope).find(q=>q.actor===e.actor&&q.ticket===e.ticket&&q.disposition===e.disposition&&q.seq<=e.seq);}
  if(commits.some(e=>!reqFor(e)||!admitted(e)||reqFor(e).seq>admitted(e).seq))return unclear("actual disposition has no linked ordered original request and admission");
  if(individual.length>1||debits.length>1||revivals.length>1||rollovers.length>1)return fail("multiple distinct committed effects for one disposition obligation");
  const expectedType=r.claim==="TDM_REPLACE"?"individual_replacement":retained?"retained_reactivation":null;
  if(r.claim==="TDM_REPLACE"){
    if(matchResult&&by("disposition_admitted",old.ref,r.originScope).some(e=>e.disposition==="individual_replacement"&&e.seq>matchResult.seq))return fail("new individual admission after ordinary result admission");
    if(!individual.length)return unclear("no linked individual replacement commit observed");
    if(debits.length||revivals.length||rollovers.length)return fail("wrong mode disposition committed");
  }else if(r.claim==="TDM_CLOSED_NO_REPLACE"){
    if(!matchResult)return unclear("ordinary timed result admission absent");
    const opp=first("disposition_opportunity",old.ref,r.originScope);
    if(!opp||opp.seq<=matchResult.seq||opp.seq<rr.seq)return covered?result("UNEXERCISED","no observed late individual-disposition opportunity"):unclear("late opportunity missing");
    // A previously admitted request may finish later; the narrow claim concerns *new admission*, not late completion.
    if(by("disposition_admitted",old.ref,r.originScope).some(e=>e.disposition==="individual_replacement"&&e.seq>matchResult.seq))return fail("forbidden late individual admission observed after admitted result");
  }else if(mode==="ELIM"){
    if(individual.length||revivals.length||by("disposition_admitted",old.ref,r.originScope).some(e=>e.disposition==="individual_replacement"||e.disposition==="retained_reactivation"))return fail("ordinary individual/retained rebirth admitted in elimination");
    if(debits.length!==1||!matchResult)return unclear("original survivor debit/result admission incomplete");
    const branch=first("round_decision",null,r.originScope);
    if(!branch||branch.seq<matchResult.seq||branch.actual!==true)return unclear("original intermediate/terminal decision not observed");
    if(branch.outcome!==(r.claim==="ELIM_INTERMEDIATE"?"intermediate":"terminal"))return result("UNEXERCISED","different elimination branch observed");
    if(r.claim==="ELIM_INTERMEDIATE"){
      if(rollovers.length!==1||rollovers[0].seq<branch.seq)return unclear("whole-round disposition incomplete");
      if(!fresh||fresh.scope===old.scope)return unclear("next round scope not established");
      const a=scopeMap.get(old.scope),z=scopeMap.get(fresh.scope);
      if(a.managerEpoch!==z.managerEpoch||a.sceneEpoch!==z.sceneEpoch||a.build!==z.build||a.roundEpoch===z.roundEpoch||z.mode!=="ELIM")return unclear("next-round continuation not independently identified");
      if(first("scope_observed",null,fresh.scope)?.attested!==true)return unclear("new round scope receipt absent");
      if(terminalCommits.length)return fail("terminal persistence observed for intermediate branch");
    }else{
      if(rollovers.length)return fail("unexpected intermediate rollover committed in terminal branch");
      const t=terminalCommits[0],scene=first("scene_activated"),load=first("scene_load_requested",null,old.scope);
      if(terminalCommits.length>1)return fail("distinct terminal result commits");
      if(!t||!nonempty(t.ledger)||t.ticket!==matchResult.ticket||t.seq<branch.seq||!load||load.seq<t.seq||!scene||scene.seq<load.seq||scene.ticket!==load.ticket||load.destinationScope!==scene.scope||scene.scope===old.scope||first("scope_observed",null,scene.scope)?.attested!==true||scopeMap.get(scene.scope).sceneEpoch===scopeMap.get(old.scope).sceneEpoch||scopeMap.get(scene.scope).build!==scopeMap.get(old.scope).build)return unclear("terminal persistence, original scene request and actual destination activation not jointly observed");
    }
  }else {
    if(individual.length||debits.length||rollovers.length)return fail("wrong-mode disposition committed");
    if(!revivals.length)return unclear("retained reactivation commit missing");
  }
  for(const q of by("disposition_requested",null,r.originScope).filter(e=>e.actor===old.ref||e.disposition==="whole_round_rollover"&&!e.actor)){
    const matching=e=>e.actor===q.actor&&e.ticket===q.ticket&&e.disposition===q.disposition&&e.seq>=q.seq;
    if(!commits.some(matching)&&!by("disposition_denied",null,r.originScope).some(matching))return unclear("a disposition request lacks independent completed or denied outcome");
  }
  for(const d of ["individual_replacement","survivor_debit","retained_reactivation","whole_round_rollover"]){
    const tickets=new Set(by("disposition_requested",null,r.originScope).filter(e=>e.disposition===d&&(e.actor===old.ref||d==="whole_round_rollover"&&!e.actor)).map(e=>e.ticket));
    if(tickets.size>1)return unclear("distinct disposition tickets have unreconciled outcomes");
  }
  if(r.claim==="ELIM_TERMINAL"&&new Set(by("result_admitted",null,r.originScope).map(e=>e.ticket)).size!==1)return unclear("multiple terminal request tickets lack reconciled outcomes");
  if(r.claim==="TDM_REPLACE"||retained||r.claim==="ELIM_INTERMEDIATE"){
    if(!fresh||fresh.ref===old.ref||fresh.birthId===old.birthId||!newBirth||newBirth.birthId!==fresh.birthId||!newReady||newReady.seq<newBirth.seq||newReady.hpReady!==true||newReady.controllerReady!==true||newReady.component!==fresh.ownerComponent)
      return unclear("new birth occurrence and independent operational readiness not established");
    if(retained?(old.objectId!==fresh.objectId||old.scope!==fresh.scope):(old.objectId===fresh.objectId))return unclear("object continuity contradicts expected fresh/retained lifecycle; no authorized identity inference");
    if(r.claim==="TDM_REPLACE"&&(old.scope!==fresh.scope||old.side!==fresh.side||old.slot!==fresh.slot))return fail("confirmed individual replacement bound to wrong scope/side/slot");
    if(retained&&rc.seq>newBirth.seq)return unclear("old retained life closure must precede new birth");
    const selected=expectedType==="individual_replacement"?individual[0]:retained?revivals[0]:rollovers[0];
    if(selected.receiver!==fresh.ref)return unclear("disposition not joined to independently observed new life");
    // Separate confirmed removal can arrive after distinct-object birth in TDM; do NOT impose artificial inverse order.
    const req=reqFor(selected);
    if(!req||req.seq>newBirth.seq||rr.seq>req.seq)return unclear("original retirement/request/new birth ordering not corroborated");
  }
  if(by("late_effect_requested").some(e=>e.actor===old.ref&&e.receiver===fresh?.ref&&!late.some(q=>q.ticket===e.ticket&&q.receiver===e.receiver)&&!by("late_effect_cancelled",old.ref,e.scope).some(q=>q.ticket===e.ticket&&q.receiver===e.receiver&&q.seq>=e.seq&&q.actual===true)))return unclear("late cross-life action requested; outcome not observed");
  if(!covered)return unclear("incomplete observation coverage cannot prove no missing/duplicate event");
  return result("PASS","synthetic fixture meets declared scoped observation shape only");
}
function fixture(claim){
  const mode=CLAIMS[claim], retained=["FFA","MELEE"].includes(mode),terminal=claim==="ELIM_TERMINAL",closed=claim==="TDM_CLOSED_NO_REPLACE",intermediate=claim==="ELIM_INTERMEDIATE";
  const scope={ref:"s0",build:"fixture-build",sceneEpoch:"scene-1",managerEpoch:"manager-1",roundEpoch:"round-1",mode,rule:RULES[mode]};
  const next={...scope,ref:"s1",roundEpoch:"round-2"};
  if(terminal){next.sceneEpoch="scene-result";next.managerEpoch="result-manager";next.roundEpoch="result-round";}
  const old={ref:"a0",scope:"s0",side:"A",slot:"0",birthId:"birth-0",objectId:"object-0",pointerInformational:"p0",ownerComponent:"c0"};
  const fresh={...old,ref:"a1",scope:intermediate?"s1":"s0",birthId:"birth-1",objectId:retained?"object-0":"object-1",pointerInformational:retained?"p0":"p1",ownerComponent:retained?"c0":"c1"};
  const r={schema:"character-lifetime-observation-v1",sourceTier:"synthetic_fixture",provenance:"fixture-only-attested-order",claim,originScope:"s0",oldActor:"a0",
    ...(closed||terminal?{}:{newActor:"a1"}),scopes:intermediate||terminal?[scope,next]:[scope],actors:closed||terminal?[old]:[old,fresh],events:[],coverage:{complete:true,gaps:0,startSeq:0,endSeq:0,streams:[...STREAMS]}};
  const emit=(kind,producer,scope="s0",actor=null,extra={})=>{let seq=r.events.length*10;const e={kind,producer,id:"e-"+seq,seq,scope,...(actor?{actor}:{}),...extra};r.events.push(e);return e;};
  emit("scope_observed","scope","s0",null,{attested:true});
  emit("birth_confirmed","birth","s0","a0",{birthId:old.birthId,actual:true});
  emit("ready_confirmed","lifeOwner","s0","a0",{component:old.ownerComponent,hpReady:true,controllerReady:true,actual:true});
  emit("death_admitted","lifeOwner","s0","a0",{ticket:"death",component:old.ownerComponent,actual:true});
  emit("score_observed","ledger","s0","a0",{ticket:"death",effectId:"score",ledger:"ledger-A",applicable:"applied",amount:1,actual:true});
  emit("presentation_observed","presentation","s0","a0",{ticket:"death",effectId:"visual",actual:true});
  const retire=()=>emit("retirement_requested","lifeOwner","s0","a0",{ticket:"retire"});
  const removed=()=>emit("retirement_completed",retained?"lifeOwner":"engine","s0","a0",{ticket:"retire",effectId:"retire-complete",actual:true,outcome:retained?"old_life_closed":"object_removed"});
  const req=(d,t)=>{const role=d==="retained_reactivation"?"lifeOwner":"manager",actor=d==="whole_round_rollover"?null:"a0";
    emit("disposition_requested",role,"s0",actor,{ticket:t,disposition:d});emit("disposition_admitted",role,"s0",actor,{ticket:t,disposition:d,actual:true});};
  const commit=(d,t,receiver)=>emit("disposition_committed",d==="retained_reactivation"?"lifeOwner":"manager","s0",d==="whole_round_rollover"?null:"a0",{ticket:t,disposition:d,effectId:"effect-"+t,...(receiver?{receiver}:{}),actual:true});
  const birth=()=>emit("birth_confirmed","birth",fresh.scope,"a1",{birthId:fresh.birthId,actual:true});
  const newReady=()=>emit("ready_confirmed","lifeOwner",fresh.scope,"a1",{component:fresh.ownerComponent,hpReady:true,controllerReady:true,actual:true});
  const resultAdmit=()=>emit("result_admitted","manager","s0",null,{ticket:"result",actual:true});
  if(closed){
    resultAdmit();retire();emit("disposition_opportunity","manager","s0","a0",{ticket:"late-opp",actual:true});removed();
  }else if(intermediate||terminal){
    retire();req("survivor_debit","debit");commit("survivor_debit","debit");removed();resultAdmit();
    emit("round_decision","manager","s0",null,{ticket:"branch",actual:true,outcome:intermediate?"intermediate":"terminal"});
    if(intermediate){req("whole_round_rollover","round");emit("scope_observed","scope","s1",null,{attested:true});birth();commit("whole_round_rollover","round","a1");newReady();}
    else{emit("result_committed","ledger","s0",null,{ticket:"result",effectId:"persist",ledger:"result-ledger",actual:true});emit("scene_load_requested","manager","s0",null,{ticket:"scene",destinationScope:"s1"});emit("scope_observed","scope","s1",null,{attested:true});emit("scene_activated","engine","s1",null,{ticket:"scene",actual:true});}
  }else if(retained){
    retire();removed();req("retained_reactivation","revive");birth();commit("retained_reactivation","revive","a1");newReady();
  }else{
    retire();req("individual_replacement","replace");birth();commit("individual_replacement","replace","a1");newReady();removed();
  }
  r.coverage.endSeq=r.events.at(-1).seq;
  return r;
}
function run(){
  const cases=[];
  function check(name,claim,expected,alter=()=>{}){
    const r=fixture(claim);alter(r);
    if(r.coverage.complete){r.coverage.startSeq=Math.min(...r.events.map(e=>e.seq));r.coverage.endSeq=Math.max(...r.events.map(e=>e.seq));}
    const a=judge(r);if(a.shapeVerdict!==expected||a.runtimeCertified||a.actualGameVerdict==="PASS")throw Error(name+" "+JSON.stringify(a)+" expected "+expected);
    cases.push({case:name,claim,expected,...a});
  }
  const omit=(r,k)=>{r.events=r.events.filter(e=>e.kind!==k);};
  const latest=(r,e)=>{const seq=Math.max(...r.events.map(q=>q.seq))+10;r.events.push({...e,seq,id:"append-"+seq});};
  for(const c of Object.keys(CLAIMS))check("synthetic positive shape "+c,c,"PASS");
  check("not a runtime receipt","TDM_REPLACE","INCONCLUSIVE",r=>r.sourceTier="actual_game_claim_unverified");
  check("no old-life admission trigger in complete sampled episode","TDM_REPLACE","UNEXERCISED",r=>{r.events=r.events.slice(0,3);});
  check("duplicate retirement completion notice same effect remains one","TDM_REPLACE","PASS",r=>{const e=r.events.find(e=>e.kind==="retirement_completed");latest(r,{...e});});
  check("additional distinct retirement effect is not a notice","TDM_REPLACE","FAIL",r=>{const e=r.events.find(e=>e.kind==="retirement_completed");latest(r,{...e,effectId:"distinct-retirement"});});
  check("second manager request without outcome reconciliation","TDM_REPLACE","INCONCLUSIVE",r=>{const e=r.events.find(e=>e.kind==="disposition_requested");latest(r,{...e,ticket:"unresolved-second"});});
  check("late effect receiver identity not proved","FFA_REACTIVATE","INCONCLUSIVE",r=>latest(r,{kind:"late_effect_committed",producer:"effectOwner",scope:"s0",actor:"a0",receiver:"a1",ticket:"late",effectId:"late-effect",receiverAuthenticated:false,actual:true}));
  check("unknown absence is not unexercised","TDM_REPLACE","INCONCLUSIVE",r=>{r.events=r.events.slice(0,3);r.coverage.complete=false;});
  check("single retirement request is not removal","TDM_REPLACE","INCONCLUSIVE",r=>omit(r,"retirement_completed"));
  check("new birth not same as ready","FFA_REACTIVATE","INCONCLUSIVE",r=>r.events=r.events.filter(e=>!(e.kind==="ready_confirmed"&&e.actor==="a1")));
  check("fresh actor merely reuses object identity","TDM_REPLACE","INCONCLUSIVE",r=>r.actors[1].objectId=r.actors[0].objectId);
  check("changing pointer is not retained-object permission","MELEE_REACTIVATE","INCONCLUSIVE",r=>r.actors[1].objectId="other");
  check("retained pointer may be same and birth epoch distinct","MELEE_REACTIVATE","PASS");
  check("proven reused pointer only after old removal, still distinct birth/object","TDM_REPLACE","PASS",r=>{r.actors[1].pointerInformational="p0";r.events.find(e=>e.kind==="retirement_completed").seq=r.events.find(e=>e.kind==="retirement_requested").seq+1;});
  check("incomplete event stream cannot exclude duplicates","TDM_REPLACE","INCONCLUSIVE",r=>r.coverage.gaps=1);
  check("same notice repeated unchanged is not repeated commit","TDM_REPLACE","PASS",r=>r.events.push({...r.events.find(e=>e.kind==="disposition_committed")}));
  check("contradictory reuse of event receipt ID","TDM_REPLACE","INVALID",r=>r.events.push({...r.events.find(e=>e.kind==="disposition_committed"),receiver:"a0"}));
  check("actual duplicate distinct disposition effect","TDM_REPLACE","FAIL",r=>{let e=r.events.find(e=>e.kind==="disposition_committed");latest(r,{...e,effectId:"second-real-effect"});});
  check("two real score effects remain visible","MELEE_REACTIVATE","FAIL",r=>{let e=r.events.find(e=>e.kind==="score_observed");latest(r,{...e,effectId:"second-real-score"});});
  check("actual late old-life mutation on fresh object","FFA_REACTIVATE","FAIL",r=>latest(r,{kind:"late_effect_committed",producer:"effectOwner",scope:"s0",actor:"a0",receiver:"a1",ticket:"late",effectId:"late-effect",receiverAuthenticated:true,actual:true}));
  check("late work request without actual outcome","MELEE_REACTIVATE","INCONCLUSIVE",r=>latest(r,{kind:"late_effect_requested",producer:"behavior",scope:"s0",actor:"a0",receiver:"a1",ticket:"late"}));
  check("closed match no actual disposition opportunity","TDM_CLOSED_NO_REPLACE","UNEXERCISED",r=>omit(r,"disposition_opportunity"));
  check("actual new TDM admission after confirmed result admission","TDM_CLOSED_NO_REPLACE","FAIL",r=>latest(r,{kind:"disposition_admitted",producer:"manager",scope:"s0",actor:"a0",ticket:"unexpected",disposition:"individual_replacement",actual:true}));
  check("request alone after result is not admitted or proven denied","TDM_CLOSED_NO_REPLACE","INCONCLUSIVE",r=>latest(r,{kind:"disposition_requested",producer:"manager",scope:"s0",actor:"a0",ticket:"uncertain",disposition:"individual_replacement"}));
  check("request after result with actual denied admission","TDM_CLOSED_NO_REPLACE","PASS",r=>{latest(r,{kind:"disposition_requested",producer:"manager",scope:"s0",actor:"a0",ticket:"denied",disposition:"individual_replacement"});latest(r,{kind:"disposition_denied",producer:"manager",scope:"s0",actor:"a0",ticket:"denied",disposition:"individual_replacement",actual:true});});
  check("result request/panel not terminal scene","ELIM_TERMINAL","INCONCLUSIVE",r=>omit(r,"scene_activated"));
  check("intermediate cleanup not terminal evidence","ELIM_TERMINAL","UNEXERCISED",r=>r.events.find(e=>e.kind==="round_decision").outcome="intermediate");
  check("absence of score cannot establish non-scoring rule","FFA_REACTIVATE","INCONCLUSIVE",r=>omit(r,"score_observed"));
  check("explicit FFA non-applicable rule observed","FFA_REACTIVATE","PASS",r=>{let e=r.events.find(e=>e.kind==="score_observed");e.applicable="not_applicable";e.observedGate="was_false";e.applied=false;delete e.amount;});
  check("unproven gate not a non-scoring receipt","FFA_REACTIVATE","INCONCLUSIVE",r=>{let e=r.events.find(e=>e.kind==="score_observed");e.applicable="not_applicable";e.applied=false;});
  check("late ingest reordered but authoritative seq unchanged","TDM_REPLACE","PASS",r=>r.events.reverse());
  check("missing qualified new round receipt","ELIM_INTERMEDIATE","INCONCLUSIVE",r=>r.events=r.events.filter(e=>!(e.kind==="scope_observed"&&e.scope==="s1")));
  check("same full birth key on distinct actor records","TDM_REPLACE","INVALID",r=>r.actors[1].birthId=r.actors[0].birthId);
  check("scope absent from actual attested observation","TDM_REPLACE","INCONCLUSIVE",r=>r.events[0].attested=false);
  check("typed committed event without actual positive observation","TDM_REPLACE","INCONCLUSIVE",r=>r.events.find(e=>e.kind==="disposition_committed").actual=false);
  check("new request not implied by pre-admitted request completing after result","TDM_REPLACE","PASS",r=>{const e=r.events.find(q=>q.kind==="disposition_admitted");r.events.push({kind:"result_admitted",producer:"manager",scope:"s0",id:"between",seq:e.seq+1,ticket:"end",actual:true});});
  check("whole-round operation incorrectly keyed to corpse","ELIM_INTERMEDIATE","INVALID",r=>r.events.find(e=>e.disposition==="whole_round_rollover").actor="a0");
  check("terminal scene request missing","ELIM_TERMINAL","INCONCLUSIVE",r=>omit(r,"scene_load_requested"));
  check("late work positively cancelled rather than inferred from silence","MELEE_REACTIVATE","PASS",r=>{latest(r,{kind:"late_effect_requested",producer:"behavior",scope:"s0",actor:"a0",receiver:"a1",ticket:"late"});latest(r,{kind:"late_effect_cancelled",producer:"effectOwner",scope:"s0",actor:"a0",receiver:"a1",ticket:"late",actual:true});});
  const counts={};for(const x of cases)counts[x.shapeVerdict]=(counts[x.shapeVerdict]||0)+1;
  return {schema:"synthetic-character-lifetime-receipt-validation-v1",evidence:"synthetic receipts only; actual game not certified",cases:cases.length,counts,actualGamePasses:0,results:cases};
}
const receipt=run();
if(typeof module!=="undefined")module.exports={judge,fixture,run,receipt};
if(typeof module==="undefined"||(typeof require!=="undefined"&&require.main===module))console.log(JSON.stringify(receipt,null,2));

