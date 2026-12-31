// Pure synthetic state ownership model. No game interfaces, original code, assets,
// clocks, native addresses, packages, hooks, targeting, or Unity types.
// This tests a proposal's event contract, not the original offline game.
"use strict";
function key(x) { return JSON.stringify(x); }
class Lane {
  constructor(variant="qualified") {
    this.variant=variant; this.scope=null; this.alive=false; this.round="closed";
    this.generation=0; this.serial=0; this.route=null; this.nextRoute=false;
    this.wait=null; this.lastAdmission=-1; this.reconciliation=false;
    this.output=[]; this.physical=new Map(); this.maxPhysical=0; this.birthEpoch=-1;
  }
  record(kind, detail={}) { this.output.push({kind,...detail}); }
  is(scope) { return !!this.scope && key(scope)===key(this.scope); }
  invalidate(reason) {
    this.generation++; this.nextRoute=false;
    if (this.wait) this.wait.valid=false;
    if (this.variant==="flag_clear") this.wait=null;
    this.record("invalidate",{reason});
  }
  bind(scope, cleaned) {
    if (!cleaned || !Array.isArray(scope) || !Number.isSafeInteger(scope[3]) ||
        (scope[3]<=this.birthEpoch&&this.variant!=="old_birth_rebind") || this.alive || this.wait || this.physical.size || this.is(scope)) {
      this.record("defer-bind"); return false;
    }
    this.scope=scope.slice(); this.birthEpoch=scope[3]; this.alive=true; this.round="active"; this.route=null;
    this.lastAdmission=-1; this.reconciliation=false; this.generation++;
    return true;
  }
  end(scope) {
    if (!this.is(scope)||!this.alive) return;
    this.alive=false; this.round="closed";
    this.invalidate("end"); this.route=null; this.record("delegate-teardown");
  }
  changeRoute(scope, route) {
    if (!this.is(scope)||!this.alive||this.round==="closed"||this.reconciliation) return false;
    if (this.route!==route || this.nextRoute) {
      this.invalidate("route"); this.route=route;
    }
    return true;
  }
  cancel(scope) {
    if (!this.is(scope)||!this.wait||this.reconciliation) return;
    this.invalidate("cancel-intent"); this.record("cancel-request");
    // Deliberately unsafe alternative: a request is treated as confirmation.
    if (this.variant==="cancel_assumed") this.wait=null;
  }
  expire(scope) {
    if (!this.is(scope)||!this.wait) return;
    this.record("needs-reconciliation");
    if (this.variant==="timeout_clear") this.wait=null;
  }
  issue() {
    if (this.wait) return;
    const token={scope:this.scope.slice(),generation:this.generation,serial:++this.serial};
    this.wait={token,valid:true}; this.physical.set(key(token), token);
    this.maxPhysical=Math.max(this.maxPhysical,this.physical.size);
    this.record("wait-request",{token});
  }
  event(token, status, proof=true) {
    // Only a proved terminal event for exactly this physical token may release it.
    if (!proof || !["completed","canceled","start-rejected"].includes(status)) {
      this.record("unproved-terminal",{status}); return;
    }
    if (this.physical.has(key(token))) this.physical.delete(key(token));
    if (!this.wait||key(this.wait.token)!==key(token)) {
      if (this.variant==="unqualified_completion" && this.wait && status==="completed")
        this.nextRoute=true;
      this.record("foreign-or-duplicate",{status}); return;
    }
    const current=this.wait.valid && this.is(token.scope) &&
      token.generation===this.generation && this.alive && !this.reconciliation;
    this.wait=null;
    if (status==="completed" && current) this.nextRoute=true;
    this.record("terminal",{status,current});
  }
  // Model-level output is an atomic description, not proof an engine can apply
  // several setters atomically. An ambiguous/partial application quarantines it.
  observe(scope,{admitted=true, sequence, phase="active", ownership="ground",
    path="unknown", nearHint=false, result="ack", receipt="fresh"}={}) {
    if(!this.is(scope)||!this.alive||!admitted||!Number.isSafeInteger(sequence)||sequence<0||sequence<=this.lastAdmission) {
      this.record("no-new-command"); return "NONE";
    }
    this.lastAdmission=sequence;
    if (phase==="closed" && receipt==="fresh") { this.end(scope); return "DELEGATE"; }
    if (this.reconciliation) { this.record("unknown-application"); return "PROTECTED"; }
    if (receipt!=="fresh"||!["active","hold"].includes(phase)||ownership!=="ground") {
      this.record("engine-owned-or-unknown"); return "DEFER";
    }
    if (phase==="hold" && this.variant!=="omit_hold") return this.commit(sequence,"HOLD",result);
    // No route progression from an unconfirmed distance or old geometry.
    if (this.nextRoute) { this.record("advance-ready"); return "ADVANCE_READY"; }
    if (this.route===null) return "DEFER";
    if (this.wait && this.wait.valid) {
      if (path==="confirmed-not-arrived") {
        this.record("contradictory-observation"); return "DEFER";
      }
      if (path!=="confirmed-arrived") return "DEFER";
      return this.commit(sequence,"HOLD",result);
    }
    if (path==="confirmed-arrived" || (this.variant==="near_means_arrived"&&nearHint)) {
      if(this.variant==="early_wait_admission") this.issue();
      const hold=this.commit(sequence,"HOLD",result);
      if(hold==="HOLD") this.issue();
      return hold;
    }
    if(path==="confirmed-not-arrived") return this.commit(sequence,"TRAVEL",result);
    return "DEFER";
  }
  commit(sequence, intent, result) {
    this.record("coherent-intent",{sequence,intent,
      presentation:intent==="HOLD"?"hold-intent":"travel-intent",
      actualMotion:"unobserved",actualPose:"unobserved",application:result});
    if(result!=="ack"){this.reconciliation=true; return "PROTECTED";}
    return intent;
  }
}
const S=["scene-1","round-1","actor-1",1], N=["scene-1","round-2","actor-2",2];
function fresh(v) { let m=new Lane(v); if(!m.bind(S,true)||!m.changeRoute(S,"A")) throw Error("setup"); return m; }
function observe(m,sequence,path="confirmed-arrived",attrs={}) {
  return m.observe(S,{sequence,path,...attrs});
}
function assert(c,s) { if(!c) throw Error(s); }
const tests={
 normal(m) {assert(observe(m,1,"confirmed-not-arrived")==="TRAVEL","ordinary far motion");
   assert(observe(m,2)==="HOLD","normal pause");let old=m.wait.token;
   assert(observe(m,3)==="HOLD"&&m.wait.token===old&&m.maxPhysical===1,"same wait");
   m.event(old,"completed");assert(observe(m,4)==="ADVANCE_READY","normal completion");
   m.changeRoute(S,"B");assert(observe(m,5,"confirmed-not-arrived")==="TRAVEL","next route");},
 old_reset(m) {observe(m,1);let old=m.wait.token;m.changeRoute(S,"B");observe(m,2);
   assert(m.physical.size<=1,"physical overlap after route reset");m.event(old,"completed");
   assert(!m.nextRoute,"old route must not advance B");observe(m,3);
   assert(m.wait&&m.wait.token.serial!==old.serial&&m.physical.size===1,"new route wait after terminal");},
 cancel_request(m) {observe(m,1);let old=m.wait.token;m.cancel(S);observe(m,2);
   assert(m.physical.size<=1,"cancel request released before terminal");m.event(old,"canceled");
   assert(!m.nextRoute,"cancel cannot progress");observe(m,3);
   assert(m.wait&&m.wait.token.serial!==old.serial,"resume only after terminal");},
 timeout(m) {observe(m,1);let old=m.wait.token;m.expire(S);observe(m,2);
   assert(m.wait&&m.wait.token.serial===old.serial&&m.physical.size===1,"timeout is not quiescence");
   m.event(old,"completed",false);assert(m.wait&&m.physical.size===1,"unproved terminal cannot release");},
 duplicate_old(m) {observe(m,1);let old=m.wait.token;m.event(old,"completed");
   m.changeRoute(S,"B");observe(m,2);let b=m.wait.token;m.event(old,"completed");
   assert(!m.nextRoute&&m.wait.token.serial===b.serial&&m.physical.size===1,"duplicate affected new route");},
 wrong_scope(m) {observe(m,1);let old=m.wait.token;
   for(const wrong of [["other-scene",S[1],S[2],S[3]],[S[0],"other-round",S[2],S[3]],[S[0],S[1],"other-actor",S[3]],[S[0],S[1],S[2],S[3]+1]]){
     m.event({...old,scope:wrong},"completed");
     assert(m.wait.token===old&&!m.nextRoute&&m.physical.size===1,"foreign scope");}
   m.event({...old,generation:old.generation+1},"canceled");
   assert(m.wait.token===old&&m.physical.size===1,"foreign generation");},
 round_hold(m) {assert(observe(m,1,"confirmed-not-arrived",{phase:"hold"})==="HOLD","hold not travel");
   assert(!m.wait,"hold cannot start wait");observe(m,2);let old=m.wait.token;
   m.event(old,"completed");
   assert(observe(m,3,"confirmed-arrived",{phase:"hold"})==="HOLD","hold defers progression");
   assert(observe(m,4)==="ADVANCE_READY","matured wait preserved");},
 death_round(m) {observe(m,1);let old=m.wait.token;m.end(S);
   assert(observe(m,2)==="NONE","dead no new commands");
   assert(!m.bind(N,true),"cannot reuse owner while old wait outstanding");
   m.event(old,"completed"); assert(!m.nextRoute,"old completion after closed scope");
   assert(m.bind(N,true)&&m.changeRoute(N,"new"),"clean new owner");
   assert(m.observe(N,{sequence:1,path:"confirmed-arrived"})==="HOLD","new life independently waits");
   let newer=m.wait.token;m.event(old,"completed");assert(m.wait.token===newer&&!m.nextRoute,"old scope replay");},
 link(m) {assert(observe(m,1,"confirmed-arrived",{phase:"hold",ownership:"engine-link"})==="DEFER","hold cannot force unknown link");
   assert(!m.wait&&!m.output.some(x=>x.kind==="coherent-intent"),"no ground command during engine ownership");},
 skipped_and_duplicate(m) {observe(m,1,"confirmed-not-arrived");let n=m.output.filter(x=>x.kind==="coherent-intent").length;
   assert(observe(m,2,"confirmed-not-arrived",{admitted:false})==="NONE","skip");
   assert(observe(m,1)==="NONE","duplicate sequence");
   assert(m.output.filter(x=>x.kind==="coherent-intent").length===n&&!m.wait,"retained snapshot is not new request");},
 proximity_unknown(m) {assert(observe(m,1,"unknown",{nearHint:true})==="DEFER"&&!m.wait,"geometry alone not arrival");
   assert(observe(m,2,"confirmed-arrived",{receipt:"stale"})==="DEFER"&&!m.wait,"stale arrival");
   assert(observe(m,3)==="HOLD","fresh confirmed arrival");},
 partial_write(m) {assert(observe(m,1,"confirmed-not-arrived",{result:"partial"})==="PROTECTED","ambiguous motor commit");
   let n=m.output.filter(x=>x.kind==="coherent-intent").length;
   assert(observe(m,2)==="PROTECTED","no silent retry or second writer");
   assert(m.output.filter(x=>x.kind==="coherent-intent").length===n,"quarantine applied");},
 invalidated_rebind(m) {m.end(S); assert(m.bind(N,true),"second confirmed birth");m.end(N);
   assert(!m.bind(S,true),"old authoritative birth sequence cannot reenter");
   assert(!m.bind(["scene-1","round-3","actor-x"],true),"missing birth sequence");},
 partial_hold(m) {assert(observe(m,1,"confirmed-arrived",{result:"partial"})==="PROTECTED","partial hold");
   assert(!m.wait&&!m.physical.size,"wait admission cannot precede acknowledged hold");
   assert(observe(m,2,"confirmed-arrived",{phase:"closed"})==="DELEGATE"&&!m.alive,"terminal round ownership survives quarantine");},
 rejected_start(m) {observe(m,1);let old=m.wait.token;m.event(old,"start-rejected");
   assert(!m.nextRoute&&!m.wait&&m.physical.size===0,"rejected request not matured wait");
   assert(observe(m,2)==="HOLD"&&m.wait.token.serial!==old.serial,"future independently accepted wait");}
};
const variants=["qualified","flag_clear","cancel_assumed","timeout_clear",
 "unqualified_completion","omit_hold","near_means_arrived","old_birth_rebind","early_wait_admission"];
const cases={};
for(const v of variants){cases[v]={}; for(const [name,test] of Object.entries(tests)){
 try{test(fresh(v));cases[v][name]="pass";}catch(e){cases[v][name]=e.message;}
}}
assert(Object.values(cases.qualified).every(x=>x==="pass"),"candidate scenario failed");
assert(variants.slice(1).every(v=>Object.values(cases[v]).some(x=>x!=="pass")),"mutant survived");
// Independent product: old terminal before/after an invalidating interruption,
// 0..3 valid observations in between, acceptance outcome, delivery proof,
// and an exact duplicate. Each combination checks old work never advances a
// newer route; at most one physical pending request; eventual progress only
// after proved maturity on the correct current route.
let product=0;
for(const event of ["completed","canceled","start-rejected"])
for(const prove of [false,true])
for(const before of [false,true])
for(let n=0;n<4;n++){
  const m=fresh("qualified");observe(m,1);const old=m.wait.token;
  if(before)m.event(old,event,prove);
  m.changeRoute(S,"B");
  for(let i=0;i<n;i++)observe(m,2+i);
  if(!before)m.event(old,event,prove);
  m.event(old,event,prove);
  assert(!m.nextRoute&&m.maxPhysical<=1&&m.physical.size<=1,"invalidated old event leaked or overlap");
  if(!prove)assert(m.wait&&key(m.wait.token)===key(old),"unproved event released old wait");
  else {
    observe(m,8);
    assert(m.wait&&key(m.wait.token)!==key(old),"exact terminal should permit new wait");
    const b=m.wait.token; m.event(b,"completed");
    assert(observe(m,9)==="ADVANCE_READY","new wait maturates independently");
  }
  product++;
}
const report={schema:"synthetic-wait-motor-design-v1",namedScenarioFamilies:Object.keys(tests).length,
  variantComparisons:variants.length,results:cases,interleavingHistories:product,
  modelOriginalExecutions:0,modelAndroidExecutions:0};
console.log(JSON.stringify(report,null,2));
