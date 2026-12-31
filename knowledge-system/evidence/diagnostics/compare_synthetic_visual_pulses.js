/* Test-only finite visual event contract comparison. No engine, game, I/O or assets. */
function run() {
  const B=(actor,life,binding,target,capability='restart',known=true,isolatedAvailable=true)=>({actor,life,binding,target,capability,known,isolatedAvailable});
  const P=(b,serial)=>({...b,serial});
  const ev=(kind,b)=>({kind,...b});
  const eq=(a,b,omit=[])=>(!!a&&!!b&&['actor','life','binding','target','serial'].filter(f=>!omit.includes(f)).every(f=>a[f]===b[f]));
  const sameBinding=(a,b)=>eq(a,b,['serial']);
  const A=B('A',1,1,'x'), Ai=B('A',1,2,'x'), Am=B('A',1,2,'y'), Al=B('A',2,1,'x'), Other=B('B',1,1,'x');
  const bind=b=>ev('bind',b), close=b=>ev('close',b), request=(b,n)=>ev('request',P(b,n)), done=(b,n)=>ev('complete',P(b,n)), cancel=(b,n)=>ev('cancel_notice',P(b,n));
  // These are stipulated abstract policies, not native/engine replicas. A 'start' is only a command.
  function sim(kind, omit=[]) {
    const strict=kind==='latest'||kind==='isolated';
    const owners=new Map(), history=new Map(), visuals=new Map(), log=[];
    let starts=0, refusals=0, maxActive=0;
    const reject=(reason,e)=>{refusals++;log.push(['refused',reason,e.kind]);};
    const count=()=>{maxActive=Math.max(maxActive,[...visuals.values()].length);};
    const release=b=>{
      for(const [key,v] of visuals) if(strict?sameBinding(v,b):v.target===b.target) {visuals.delete(key);log.push(['release',key]);}
    };
    const stop=(key,e)=>{if(visuals.has(key)){visuals.delete(key);log.push(['stop',key]);}};
    const play=(key,e)=>{visuals.set(key,{actor:e.actor,life:e.life,binding:e.binding,target:e.target,serial:e.serial});starts++;log.push(['start_command',key]);count();};
    const snapshot=()=>({active:[...visuals.values()].map(v=>[v.actor,v.life,v.binding,v.target,v.serial]).sort(),starts,maxActive,refusals,visibility:'unobserved'});
    function handle(e) {
      const current=owners.get(e.actor);
      switch(e.kind) {
        case 'bind': {
          const previous=history.get(e.actor);
          if(strict) {
            if(!e.known || !['restart','edge','isolated'].includes(e.capability)) return reject('binding/adapter unknown',e);
            if(previous&&(e.life<previous.life||(e.life===previous.life&&e.binding<=previous.binding)))return reject('replayed binding',e);
            if([...owners.values()].some(v=>v.actor!==e.actor&&v.target===e.target))return reject('unproven exclusivity',e);
            if(kind==='isolated'&&!e.isolatedAvailable)return reject('isolation unavailable in fixture',e);
          }
          if(current)release(current);
          owners.set(e.actor,{...e,lastSerial:0});history.set(e.actor,e);return;
        }
        case 'close':
          if(strict&&(!e.known||!sameBinding(current,e)))return reject('stale/nonexistent close',e);
          if(current){release(current);owners.delete(e.actor);}return;
        case 'request': {
          if(!current)return reject('no binding',e);
          if(strict){
            if(!e.known||!sameBinding(current,e)||!Number.isInteger(e.serial)||e.serial<=current.lastSerial)return reject('unqualified/replayed request',e);
            // Mark the arrival seen even when insufficient capacity/capability; do not silently re-admit repeats.
            current.lastSerial=e.serial;
            const token={...current,serial:e.serial};
            if(kind==='isolated'){
              // Abstract isolated lease; capacity 2 globally. No claim assets/pool exist in game.
              if(visuals.size>=2)return reject('fixture pool exhausted',e);
              return play([e.actor,e.life,e.binding,e.target,e.serial].join(':'),token);
            }
            if(current.capability!=='restart'&&visuals.has(current.target))return reject('fresh retrigger unsupported',e);
            return play(current.target,token);
          }
          // Boolean enable: if already true, this toy records a request but not a fresh start-command.
          const token={...current,serial:e.serial};
          if(visuals.has(current.target)){log.push(['enable_no_edge',current.target]);return;}
          return play(current.target,token);
        }
        case 'complete': {
          if(kind==='current_boolean') {if(current)stop(current.target,e);return;}
          if(kind==='captured_boolean') {stop(e.target,e);return;}
          if(kind==='latest'){
            const active=visuals.get(e.target);
            if(!e.known||!eq(active,e,omit))return reject('stale/nonexistent pulse completion',e);
            stop(e.target,e);return;
          }
          if(kind==='isolated'){
            const key=[e.actor,e.life,e.binding,e.target,e.serial].join(':');
            const active=visuals.get(key);
            if(!e.known||!eq(active,e))return reject('stale/nonexistent pulse completion',e);
            stop(key,e);return;
          }
          break;
        }
        // Notice isn't corroboration that the renderer stopped. The model makes no delivery or visibility claim.
        case 'cancel_notice': log.push(['unconfirmed_cancellation']);return;
        default: throw Error('bad kind '+e.kind);
      }
    }
    return {handle,snapshot,log};
  }
  const actual=(kind,events,omit=[])=>{const s=sim(kind,omit);events.forEach(s.handle);return s;};
  const has=(s,b,n)=>s.active.some(v=>JSON.stringify(v)===JSON.stringify([b.actor,b.life,b.binding,b.target,n]));
  const absent=s=>s.active.length===0;
  const E=B('A',1,1,'x','edge',true,false), U=B('A',1,1,'x','restart',false), K=B('A',1,1,'x','unknown'), Independent=B('B',1,1,'y'), NoIsolation=B('A',1,1,'x','restart',true,false);
  // Visual lifecycle classes are not semantics of footage; all input identities are fabricated.
  // Predicates define contractual tests before outcomes; named scenarios intentionally discriminate policies.
  const tests=[
    ['first_request',[bind(A),request(A,1)],s=>has(s,A,1)&&s.starts===1],
    ['repeat_fresh_command',[bind(A),request(A,1),request(A,2)],s=>has(s,A,2)&&s.starts===2],
    ['overlap_old_completion',[bind(A),request(A,1),request(A,2),done(A,1)],s=>has(s,A,2)&&s.starts===2],
    ['latest_completion_and_old_again',[bind(A),request(A,1),request(A,2),done(A,1),done(A,2),done(A,1)],s=>absent(s)&&s.starts===2],
    ['swap_current_reference',[bind(A),request(A,1),bind(Am),request(Am,1),done(A,1)],s=>has(s,Am,1)&&s.active.length===1],
    ['same_reference_new_binding',[bind(A),request(A,1),bind(Ai),request(Ai,1),done(A,1)],s=>has(s,Ai,1)&&s.active.length===1],
    ['same_reference_new_life',[bind(A),request(A,1),close(A),bind(Al),request(Al,1),done(A,1)],s=>has(s,Al,1)&&s.active.length===1],
    ['handoff_reference_to_other_owner',[bind(A),request(A,1),close(A),bind(Other),request(Other,1),done(A,1)],s=>has(s,Other,1)&&s.active.length===1],
    ['late_old_request',[bind(A),request(A,1),bind(Ai),request(Ai,1),done(Ai,1),request(A,99)],s=>absent(s)&&s.starts===2],
    ['late_old_close',[bind(A),request(A,1),bind(Ai),request(Ai,1),close(A)],s=>has(s,Ai,1)&&s.active.length===1],
    ['replayed_bind_after_close',[bind(A),request(A,1),close(A),bind(A),request(A,2)],s=>absent(s)&&s.starts===1],
    ['duplicate_after_completion',[bind(A),request(A,1),done(A,1),request(A,1)],s=>absent(s)&&s.starts===1],
    ['out_of_order_after_completion',[bind(A),request(A,2),done(A,2),request(A,1)],s=>absent(s)&&s.starts===1],
    ['replayed_completion',[bind(A),request(A,1),done(A,1),done(A,1)],s=>absent(s)&&s.starts===1],
    ['teardown_late_completion',[bind(A),request(A,1),close(A),done(A,1)],s=>absent(s)&&s.starts===1],
    ['cancellation_notice_is_not_stop',[bind(A),request(A,1),cancel(A,1)],s=>has(s,A,1)&&s.visibility==='unobserved'],
    ['unknown_binding_refuses',[bind(U),request(U,1)],s=>absent(s)&&s.starts===0],
    ['unknown_adapter_refuses',[bind(K),request(K,1)],s=>absent(s)&&s.starts===0],
    ['two_owners_same_target_refuse_alias',[bind(A),request(A,1),bind(Other),request(Other,1),close(Other)],s=>has(s,A,1)&&s.active.length===1&&s.starts===1],
    ['distinct_owners_close_one',[bind(A),request(A,1),bind(Independent),request(Independent,1),close(A)],s=>has(s,Independent,1)&&s.active.length===1&&s.starts===2],
    ['unconfirmed_request_refuses',[bind(A),request(U,1)],s=>absent(s)&&s.starts===0],
    ['unconfirmed_completion_refuses',[bind(A),request(A,1),done(U,1)],s=>has(s,A,1)&&s.starts===1],
    ['unconfirmed_closure_refuses',[bind(A),request(A,1),close(U)],s=>has(s,A,1)&&s.starts===1],
    ['visibility_never_inferred_from_command',[bind(A),request(A,1)],s=>s.visibility==='unobserved'],
  ];
  const kinds=['current_boolean','captured_boolean','latest','isolated'];
  const suite={};
  for(const kind of kinds) {
    suite[kind]={passes:[],fails:[],maxSimultaneous:0};
    for(const [name,events,expect] of tests) {
      const snap=actual(kind,events).snapshot();
      suite[kind][expect(snap)?'passes':'fails'].push(name);
      suite[kind].maxSimultaneous=Math.max(suite[kind].maxSimultaneous,snap.maxActive);
    }
  }
  // Edge-only adapter: don't fake a retrigger. Isolated model explicitly declines this adapter.
  const extra={};
  for(const kind of kinds){
    const edge=actual(kind,[bind(E),request(E,1),request(E,2)]).snapshot();
    const burst=actual(kind,[bind(A),request(A,1),request(A,2),request(A,3)]).snapshot();
    const closure=actual(kind,[bind(A),request(A,1),request(A,2),close(A)]).snapshot();
    const reverse=actual(kind,[bind(A),request(A,1),request(A,2),done(A,2)]).snapshot();
    const noIsolation=actual(kind,[bind(NoIsolation),request(NoIsolation,1)]).snapshot();
    extra[kind]={edge,burst,closure,reverse,noIsolation};
  }
  // Metamorphic tests: injecting stale old requests, completions, closures and bindings after
  // a valid new pulse must not alter accepted command count or active lease in the qualified model.
  // Keep the current scene/life fixed for same-binding old serial histories.
  const comparisons=[
    {name:'same-binding-old-serial',old:A,next:A,nOld:1,nNew:2,base:[bind(A),request(A,1),done(A,1),request(A,2)],allowed:['complete','request','cancel_notice']},
    {name:'same-life-new-binding',old:A,next:Ai,nOld:1,nNew:1,base:[bind(A),request(A,1),bind(Ai),request(Ai,1)],allowed:['complete','request','close','bind','cancel_notice']},
    {name:'same-life-new-reference',old:A,next:Am,nOld:1,nNew:1,base:[bind(A),request(A,1),bind(Am),request(Am,1)],allowed:['complete','request','close','bind','cancel_notice']},
    {name:'new-life-reused-reference',old:A,next:Al,nOld:1,nNew:1,base:[bind(A),request(A,1),close(A),bind(Al),request(Al,1)],allowed:['complete','request','close','bind','cancel_notice']},
    // The old actor has closed, but it can legitimately bind with a NEW life; this case tests only the replayed old lease.
    {name:'new-owner-reused-reference',old:A,next:Other,nOld:1,nNew:1,base:[bind(A),request(A,1),close(A),bind(Other),request(Other,1)],allowed:['complete','request','close','bind','cancel_notice']}
  ];
  const sequences=(alphabet,length)=>length===0?[[]]:alphabet.flatMap(x=>sequences(alphabet,length-1).map(rest=>[x,...rest]));
  const view=s=>JSON.stringify([s.active,s.starts,s.visibility]);
  const metamorphic={};
  for(const kind of kinds){
    const verdict={comparisons:0,passed:0,failed:0,firstCounterexample:null};
    for(const c of comparisons){
      const mk=k=>ev(k,P(c.old,c.nOld));
      const reference=actual(kind,c.base).snapshot();
      for(let n=1;n<=3;n++)for(const s of sequences(c.allowed,n)){
        const observed=actual(kind,c.base.concat(s.map(mk))).snapshot();
        const ok=view(reference)===view(observed);
        verdict.comparisons++;verdict[ok?'passed':'failed']++;
        if(!ok&&!verdict.firstCounterexample)verdict.firstCounterexample={group:c.name,sequence:s,reference:view(reference),observed:view(observed)};
      }
    }
    metamorphic[kind]=verdict;
  }
  const mutants={};
  for(const [omit,name] of [['serial','overlap_old_completion'],['binding','same_reference_new_binding'],['life','same_reference_new_life'],['actor','handoff_reference_to_other_owner']]){
    const [n,events,expect]=tests.find(t=>t[0]===name);
    const snap=actual('latest',events,[omit]).snapshot();
    mutants[omit]={case:n,detected:!expect(snap),observed:snap};
  }
  // Required assertions for the independently authored model outcomes. Total checks mixed by category.
  if(suite.latest.fails.length||suite.isolated.fails.length)throw Error('candidate fixture failure');
  if(!suite.current_boolean.fails.length||!suite.captured_boolean.fails.length)throw Error('weak test discrimination');
  if(metamorphic.latest.failed||metamorphic.isolated.failed)throw Error('stale event can change qualified lease');
  if(Object.values(mutants).some(v=>!v.detected))throw Error('mutant survived');
  if(extra.latest.edge.starts!==1||extra.latest.edge.refusals!==1||extra.latest.edge.visibility!=='unobserved')throw Error('false edge retrigger claim');
  if(extra.isolated.burst.starts!==2||extra.isolated.burst.maxActive!==2||extra.isolated.burst.refusals!==1)throw Error('capacity handling');
  if(!absent(extra.latest.reverse)||!has(extra.isolated.reverse,A,1))throw Error('latest versus separate pulse tradeoff disappeared');
  if(extra.latest.noIsolation.starts!==1||extra.isolated.noIsolation.starts!==0)throw Error('isolation is an independent prerequisite');
  if(kinds.some(k=>!absent(extra[k].closure)))throw Error('ordinary closure did not release');
  return {schema:'cf-synthetic-visual-pulse-contract-v1',scope:'abstract visual leases and request acknowledgements only; no renderer/device/game/native execution',directCases:tests.length,suite,metamorphic,mutants,extra,limitations:['Synthetic monotonic actor life/binding and per-binding serial supplied by fixture, not observed in Unity','Exclusive reference/access or separate isolated lease is a prerequisite, not inferred from object address. The isolated policy additionally demands independently supplied isolation capability and models capacity only, not actual allocate/free or particle behavior.','start_command not confirmation of visible rendering; no display or source assets','No real time progression or eventual delivery; missing completion cannot guarantee stop','Current/captured boolean contracts are deliberately partial analogues, not an assertion about original game behavior']};
}
if(typeof module!=='undefined'&&typeof require!=='undefined'&&require.main===module)console.log(JSON.stringify(run(),null,2));
