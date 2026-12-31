#!/usr/bin/env node
"use strict";
// Re-run only the four inspected authored synthetic models, exactly pinned.
// No game assets, network, device, APK or gameplay operations.
// Usage: node probe_sibling_contract_boundaries.cjs team.js life.cjs pointer.md visual.js
// Or provide JSON {team,lifetime,pointer,visual} on stdin, for a no-file transport.
const {readFileSync}=require("node:fs"), {createHash}=require("node:crypto"), {spawnSync}=require("node:child_process");
const specs=[
  {
    "name": "team",
    "ref": "8b5b612091295294f7342143bf54ea0a4034e614",
    "path": "research-models/team_state_ownership_contract.js",
    "blob": "0825e28f81170addd8f9ccbf5f6e1513d19dee82"
  },
  {
    "name": "lifetime",
    "ref": "f31f64d20cd015c2d9758bf65c93b995481f5cd5",
    "path": "knowledge-system/evidence/diagnostics/compare_character_lifetime_contracts_2026_12_31.cjs",
    "blob": "efe559e73d5051537cf812b422a565eb1bb159c8"
  },
  {
    "name": "pointer",
    "ref": "7b35ecbfff4f20a02b90f3a9285213c6adc1a3a4",
    "path": "knowledge-system/evidence/diagnostics/PLAYER_POINTER_OWNERSHIP_CONTRACT_2026-12-31.md",
    "blob": "67a22b5f4aafa39772aade25f2f9a6e97c6e1d92"
  },
  {
    "name": "visual",
    "ref": "c3e2241d5eea212e5ec3b0194428f2556ff7c4e0",
    "path": "knowledge-system/evidence/diagnostics/compare_synthetic_visual_pulses.js",
    "blob": "9ff2f9010939ade28ba618296a4af44cfda7e53b"
  }
];
function verify(src,expected){const b=Buffer.from(src,"utf8");const git=createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex"); if(git!==expected)throw Error("Wrong source blob "+git+" (expected "+expected+")");}
function run(input){
  for(const s of specs)verify(input[s.name],s.blob);
  const team=Function(input.team.split("const S=")[0]+"\n"+"const a=[\"scene\",\"round\",\"life\",1],m=new Lane();\nm.bind(a,true);m.changeRoute(a,\"A\");m.observe(a,{sequence:1,path:\"confirmed-arrived\"});\nconst old=m.wait.token;m.changeRoute(a,\"B\");m.event(old,\"completed\");m.observe(a,{sequence:2,path:\"confirmed-arrived\"});\nconst before={route:m.route,valid:m.wait.valid,serial:m.wait.token.serial};\nm.cancel(a); // delivery of an old route-A cancel; cancel(scope) cannot encode origin route / generation.\nconst after={route:m.route,valid:m.wait.valid,serial:m.wait.token.serial};\nm.event(m.wait.token,\"completed\");const follow={advanceReady:m.nextRoute,phase:m.observe(a,{sequence:3,path:\"confirmed-arrived\"})};\nconst c=new Lane();c.bind(a,true);c.changeRoute(a,\"A\");c.observe(a,{sequence:42,path:\"confirmed-not-arrived\"});\nlet report=c.observe(a,{sequence:1,phase:\"closed\",receipt:\"fresh\"});\nconst terminal={fromIndependentSequence:report,alive:c.alive,thenExplicitEnd:(c.end(a),c.alive)};\nreturn {sameLifeDelayedCancel:{before,after,follow},typedTerminalLane:terminal,boundary:\"requires current synchronous control-call authority; events are authored synthetic, not stock callbacks\"};")();
  const lifetime=Function(input.lifetime.split("const receipt=run();")[0]+"\n"+"const s=fixture(\"TDM\"), a=id(\"a0\");\nconst reg=(ticket,origin,kind,owner)=>observe(s,{op:\"REGISTER\",job:{ticket,origin,kind,owner}});\nconst el=(kind,ticket,origin,owner)=>roleSeparated(s,{kind,ticket,origin,target:origin,owner,authenticated:true});\nreg(\"work\",a,\"actorWork\",\"behavior\");const first=el(\"actorWork\",\"work\",a,\"behavior\");\nobserve(s,{op:\"DELIVER\",ticket:\"work\"});const duplicateBefore=el(\"actorWork\",\"work\",a,\"behavior\");\nreg(\"work\",a,\"actorWork\",\"behavior\");const duplicateRegister=el(\"actorWork\",\"work\",a,\"behavior\");\nobserve(s,{op:\"DEATH\",life:a});\nconst b=id(\"a1\",\"s0\",\"p2\");observe(s,{op:\"BIND\",life:b,authenticated:true,birthTicket:\"fresh\"});\nreg(\"ready\",b,\"ready\",\"lifeOwner\");reg(\"fresh\",b,\"actorWork\",\"behavior\");\nconst beforeHealth={readiness:el(\"ready\",\"ready\",b,\"lifeOwner\"),ordinaryWork:el(\"actorWork\",\"fresh\",b,\"behavior\")};\nobserve(s,{op:\"HEALTH_READY\",life:b});const afterHealth={readiness:el(\"ready\",\"ready\",b,\"lifeOwner\"),ordinaryWork:el(\"actorWork\",\"fresh\",b,\"behavior\")};\nconst aSameLabel=id(\"a0\",\"s8\",\"p8\",\"r2\",\"m0\");\nobserve(s,{op:\"ORIGINAL\",life:a,effect:\"score\",eventId:\"eventA\"});\nobserve(s,{op:\"ORIGINAL\",life:aSameLabel,effect:\"score\",eventId:\"eventA\"});\nreturn {repeatedRegistration:{first,duplicateBefore,duplicateRegister},beforeHealth,afterHealth,originalStreamDistinctFullKeys:{fullKeys:[key(a),key(aSameLabel)],distinctReported:s.seenOriginal.size,anomalies:s.anomalies}};")();
  const visual=Function(input.visual.split("  const actual=")[0]+"\n"+"  const out={};\n  for(const k of ['latest','isolated']){\n    const unequalScene={...A,scene:2};\n    const s=sim(k); [bind({...A,scene:1}),request({...A,scene:1},1),close({...A,scene:1}),bind(unequalScene),request(unequalScene,1)].forEach(s.handle);\n    const t=sim(k);[bind(A),done(A,1),request(A,1)].forEach(t.handle); \n    const u=sim(k);[bind(A),request(A,1),done(A,1)].forEach(u.handle);\n    out[k]={newSceneReusesLocalIdentity:s.snapshot(),authenticatedTerminalArrivesBeforeRequest:t.snapshot(),ordinaryOrderedControl:u.snapshot()};\n  }\n  return out;\n}\nreturn run();")();
  let python=input.pointer.match(/\x60\x60\x60python\n([\s\S]*?)\x60\x60\x60/)[1].replace(/if __name__[^]*$/,"");
  const pointerProcess=spawnSync("python3",["-c",python+"\n"+"\ndef observe(c): return {n:{\"held\":w.held,\"epoch\":w.epoch,\"pos\":list(w.pos)} for n,w in c.w.items()}\nc=Capture()\nc.event(make(\"down\",1,1,\"joystick\",(10,8)))\nc.disable(\"joystick\");c.enable(\"joystick\")\nc.event(make(\"down\",1,3,\"joystick\",(20,12),gen=2,binding=2))\nc.event(make(\"down\",2,4,\"look\",(40,30)))\nbefore=observe(c)\n# Caller reports the *same old lifecycle invalidation*; the API has no origin epoch.\nc.disable(\"joystick\")\nafter=observe(c)\nprint(json.dumps({\"duplicate_old_lifecycle_disable_no_origin_parameter\":{\"before\":before,\"after\":after},\n \"scope\":\"Unqualified model public lifecycle calls; not a replayed Unity callback.\"},sort_keys=True))\n"],{encoding:"utf8"});if(pointerProcess.status!==0)throw Error(pointerProcess.stderr);
  const pointer=JSON.parse(pointerProcess.stdout);
  // Explicit contrasts against ordinary controls; findings are uncovered caller-contract
  // prerequisites, not failures of Android or proofs that real callbacks can violate the assumptions.
  if(team.sameLifeDelayedCancel.before.valid!==true||team.sameLifeDelayedCancel.after.valid!==false||team.sameLifeDelayedCancel.follow.advanceReady!==false)throw Error("team cancellation boundary changed");
  if(team.typedTerminalLane.fromIndependentSequence!=="NONE"||team.typedTerminalLane.alive!==true||team.typedTerminalLane.thenExplicitEnd!==false)throw Error("team sequencing boundary changed");
  if(pointer.duplicate_old_lifecycle_disable_no_origin_parameter.before.joystick.held!==true||pointer.duplicate_old_lifecycle_disable_no_origin_parameter.after.joystick.held!==false||pointer.duplicate_old_lifecycle_disable_no_origin_parameter.after.look.held!==true)throw Error("pointer lifecycle boundary changed");
  if(lifetime.repeatedRegistration.duplicateBefore!=="REJECT"||lifetime.repeatedRegistration.duplicateRegister!=="ALLOW")throw Error("ticket monotonicity boundary changed");
  if(lifetime.beforeHealth.readiness!=="UNRESOLVED"||lifetime.beforeHealth.ordinaryWork!=="ALLOW"||lifetime.afterHealth.readiness!=="ALLOW")throw Error("readiness boundary changed");
  if(lifetime.originalStreamDistinctFullKeys.distinctReported!==1||lifetime.originalStreamDistinctFullKeys.fullKeys.length!==2||lifetime.originalStreamDistinctFullKeys.anomalies!==1)throw Error("local ID boundary changed");
  for(const k of ["latest","isolated"]) if(visual[k].newSceneReusesLocalIdentity.starts!==1||visual[k].newSceneReusesLocalIdentity.refusals!==2||visual[k].authenticatedTerminalArrivesBeforeRequest.active.length!==1||visual[k].ordinaryOrderedControl.active.length!==0)throw Error("visual scope/order boundary changed");
  return {specs, team,lifetime,pointer,visual,claim:"Synthetic interface-boundary probes; invocation ordering and caller proof assumptions out of scope for original runtime."};
}
const args=process.argv.slice(2);
if(args.length!==0&&args.length!==4)throw Error("expected four paths or JSON on stdin");
const input=args.length?Object.fromEntries(specs.map((s,i)=>[s.name,readFileSync(args[i],"utf8")])):JSON.parse(readFileSync(0,"utf8"));
console.log(JSON.stringify(run(input),null,2));
