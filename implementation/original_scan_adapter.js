'use strict';
// Host-only readback consumer. No process reads, writes, hooks, downloads or game calls.
// Both the original instruction collector and lifetime witnesses are future separate integrations.
function classify(trace,tracked=null,knownLife=true,cap=32){
 const U=reason=>({scan:"unknown",reason,target:null,negative:"unknown"});const equal=(a,b)=>a===b;
 if(trace.abort||!trace.exit)return U("aborted/no-terminal");
 if(trace.initialIds.length>cap||new Set(trace.initialIds).size!==trace.initialIds.length)return U("unbounded or duplicate roster");
 const n=trace.initialIds.length,ret=trace.exit,kind={0x9fda34:"none",0x9fda70:"bot",0x9fda84:"player"}[ret.rva];if(!kind)return U("unrecognized terminal");
 if(ret.array!==trace.initial||ret.length!==n||trace.loops.some((q,i)=>q.array!==trace.initial||q.length!==n||q.index!==i))return U("roster changed");
 if(!Array.isArray(trace.calls)||!Array.isArray(trace.positiveSamples)||trace.positiveSamples.length>2*cap)return U("bounded positive samples");
 if(trace.calls.some(q=>('position' in q)||('pos' in q)))return U("raw query carried position payload");
 const keys=new Set();
 for(const sample of trace.positiveSamples){
    const k=JSON.stringify([sample.kind,sample.index,sample.stamp]);
    if(keys.has(k)||!trace.calls.some(q=>q.kind===sample.kind&&q.index===sample.index&&q.ptr===sample.ptr&&q.life===sample.life&&q.stamp===sample.stamp&&q.visible===true&&q.rayExecuted===true))return U("position not tied to original positive query");
    keys.add(k);
 }
 const expected=kind==="none"?n+1:ret.index+1;if(trace.loops.length!==expected)return U("incomplete ordered loop");
 if(kind==="none"&&(ret.index!==n||ret.rawR5!==trace.initial))return U("terminal index mismatch");
 if(kind!=="none"&&(ret.index<0||ret.index>=n))return U("bad acceptance index");
 const botQ=trace.calls.filter(q=>q.kind==="bot");
 if(botQ.length!==(kind==="none"?n:ret.index+1)||botQ.some((q,i)=>q.callsite!==0x9fd948||q.index!==i||q.array!==trace.initial||q.ptr!==trace.initialIds[i]||q.life!==trace.initialLifetimes[i]))return U("candidate identity/order changed");
 const ps=trace.calls.filter(q=>q.kind==="player");
 if(ps.some(q=>q.callsite!==0x9fd9c8||q.ptr!==trace.initialPlayer||q.array!==trace.initial||q.policy!==trace.sd))return U("player ref changed");
 
 let off=0,lastTime=-Infinity;
 const visited=kind==="none"?n:ret.index+1;
 for(let i=0;i<visited;i++){
    const q=trace.calls[off++];if(!q||q.kind!=="bot"||q.index!==i||q.policy!==trace.sd||!Number.isFinite(q.stamp)||q.stamp<lastTime)return U("interleaved or incomplete query");
    lastTime=q.stamp;
    if(trace.sd&&!(kind==="bot"&&i===ret.index)){
       const k=trace.calls[off++];if(!k||k.kind!=="player"||k.index!==i||!Number.isFinite(k.stamp)||k.stamp<lastTime)return U("missing ordered player query");
       lastTime=k.stamp;
    }
 }
 if(off!==trace.calls.length)return U("extra query");

 if(kind==="none"){
   if(!n){if(trace.calls.length!==0)return U("empty with queries");return {scan:"empty-not-evidence",target:null,negative:"unknown"};}
   if(trace.flags[0]||trace.flags[1])return U("nonempty miss flag mismatch");
   // One prior observed target must have a known lifetime, not just an address.
   const hit=tracked&&knownLife&&tracked.life!==null&&tracked.life!==undefined?trace.calls.filter(q=>q.ptr===tracked.handle&&q.life===tracked.life):[];
   const negative=hit.length?hit.some(q=>q.visible)?"visible-but-not-accepted":hit.every(q=>q.rayExecuted===true)?"native-no-match":"unknown":"unknown";
   return {scan:"complete-no-acceptance",target:null,negative};
 }
 const last=trace.calls.at(-1),p=trace.positiveSamples.at(-1);
 if(!last||last.kind!==kind||!last.visible||last.rayExecuted!==true||last.index!==ret.index||last.ptr!==trace.accepted||!p||p.ptr!==last.ptr||p.kind!==last.kind||p.life!==last.life||p.index!==ret.index||p.stamp!==last.stamp)return U("accepted target not same queried positive");
 const expectedFlags=kind==="bot"?[1,0]:[0,1];if(!trace.flags.every((v,i)=>v===expectedFlags[i]))return U("acceptance flags differ");
 if(!Array.isArray(p.pos)||p.pos.length!==3||!p.pos.every(Number.isFinite)||!Number.isFinite(p.stamp))return U("unsupported accepted position");
 const target=kind==="bot"&&knownLife&&p.life!==null&&p.life!==undefined?{kind,life:p.life,position:p.pos,observedAt:p.stamp,persistent:true}:{kind,position:p.pos,observedAt:p.stamp,persistent:false};
 return {scan:"accepted-"+kind,target,negative:"unknown"};
}
class Adapter {
 constructor(){this.context=null;this.actor=null;this.lastWitness=0;this.generation=0;this.serial=0;this.lastTime=0;this.pending=null;this.lifeRegistry=new Map;this.lastTargetSerial=0;}
 open(ctx){if(!ctx||ctx.epoch<=this.lastWitness||!Number.isInteger(ctx.epoch))return false;this.lastWitness=ctx.epoch;this.context=null;this.actor=null;this.pending=null;this.lifeRegistry.clear();this.lastTargetSerial=0;this.lastTime=0;if(ctx.mode!==1||!ctx.boot||!ctx.round||ctx.coverage!==true)return false;this.context={...ctx};return true;}
 scopeValid(s){return !!(this.context&&s&&s.boot===this.context.boot&&s.mode===1&&s.epoch===this.context.epoch&&s.round===this.context.round&&s.coverage===true&&s.td&&s.td===s.currentTD&&s.typeinfoInitialized===true&&(s.jm===0||s.jm===false)&&(s.cleanup===0||s.cleanup===false)&&(s.ending===0||s.ending===false)&&Number.isInteger(s.hp)&&s.hp>=1&&s.over===false&&s.actor&&s.health&&s.sensor&&s.spawnObject&&s.spawnObject===s.controllerObject&&s.spawnObject===s.healthObject&&s.spawnObject===s.sensorObject&&s.sensor===s.healthSensor&&s.ownerTD===s.td&&s.startGRais===true&&s.startAIHP===true&&s.spawnWitness===true&&Number.isInteger(s.spawnOrdinal)&&s.spawnOrdinal>0&&Number.isInteger(s.slot)&&s.slot>=0);}
 bind(s){if(!this.scopeValid(s)||this.actor&&!this.actor.fenced)return null;
   let key=JSON.stringify([this.context.boot,this.context.epoch,this.context.round,s.slot,s.spawnOrdinal,++this.generation]);
   if(this.actor&&s.spawnOrdinal<=this.actor.spawnOrdinal)return null;
   this.actor={...s,key,fenced:false};this.pending=null;return key;}
 // A witness is observational, not a pointer-derived life. Never expose pointer to policy.
 targetBind(w){if(!this.actor||this.actor.fenced||!w||!w.pointer||!Number.isInteger(w.serial)||w.serial<1||w.validWitness!==true||w.epoch!==this.context.epoch)return false;const prior=this.lifeRegistry.get(w.pointer);if((prior&&prior.live)||w.serial<=this.lastTargetSerial)return false;for(const[p,v]of this.lifeRegistry)if(!v.live)this.lifeRegistry.delete(p);if(this.lifeRegistry.size>=64)return false;this.lastTargetSerial=w.serial;this.lifeRegistry.set(w.pointer,{serial:w.serial,key:JSON.stringify([this.context.boot,this.context.round,w.epoch,w.serial]),live:true});return true;}
 targetDeath(pointer,key){let q=this.lifeRegistry.get(pointer);if(!q||q.key!==key||!q.live)return false;q.live=false;return true;}
 same(s){const a=this.actor;return !!(a&&!a.fenced&&this.scopeValid(s)&&['boot','epoch','round','slot','spawnOrdinal','actor','health','sensor','td','spawnObject'].every(k=>a[k]===s[k]));}
 fence(){if(this.actor)this.actor.fenced=true;this.pending=null;}
 begin(s,now){if(!this.same(s)){this.fence();return null;}if(!Number.isFinite(now)||now<this.lastTime){this.fence();return null;}if(this.pending){this.fence();return null;}this.lastTime=now;
  const t=Object.freeze({actorKey:this.actor.key,life:this.actor.spawnOrdinal,seq:++this.serial,sensor:s.sensor,epoch:s.epoch,started:now});
  this.pending=t;return t;}
 complete(tok,s,now,result){
   if(!this.pending||!tok||!['actorKey','life','seq','sensor','epoch','started'].every(k=>tok[k]===this.pending[k]))return null;
   this.pending=null;if(!this.same(s)||!Number.isFinite(now)||now<this.lastTime||now<tok.started){this.fence();return null;}this.lastTime=now;
   // No outside caller may use 'result' unless it came from the validated
   // original scan classifier. Reject missing race/timing/position evidence.
   if(!result||result.validScan!==true)return null;
   if(result.kind==='unknown-no-update')return{scanSeq:tok.seq,origin:null,kind:'unknown-no-update'};
   if(result.observedAt<tok.started||result.observedAt>now||!Number.isFinite(result.observedAt))return null;
   if(result.kind==='accepted-bot'){
     const q=this.lifeRegistry.get(result.pointer);
     if(!q||!q.live||q.key!==result.targetEpoch||!Array.isArray(result.pos)||result.pos.length!==3||!result.pos.every(Number.isFinite))return null;
     return {scanSeq:tok.seq,origin:result.observedAt,key:q.key,position:result.pos.slice(),kind:result.kind};
   }
   if(result.kind==='accepted-player'){
     if(!Array.isArray(result.pos)||result.pos.length!==3||!result.pos.every(Number.isFinite))return null;
     return{scanSeq:tok.seq,origin:result.observedAt,key:null,position:result.pos.slice(),kind:"ephemeral-player"};
   }
   if(result.kind==='native-no-match'){
      const q=this.lifeRegistry.get(result.pointer);if(!q||!q.live||q.key!==result.targetEpoch||!result.completedOriginalRay||!result.exactQueriedLifetime)return null;
      return{scanSeq:tok.seq,origin:result.observedAt,key:q.key,kind:"native-no-match"};
   }
   return null;
 }

 // The future producer must attach this original invocation token at entry,
 // not associate an unlabelled native exit with the latest bot. Raw pointers
 // remain private to the adapter and never leave this result.
 completeTrace(tok,s,now,trace,tracked=null) {
   let r=null;
   try {
     if(!tok||!trace||!trace.token||!['actorKey','life','seq','sensor','epoch','started'].every(k=>trace.token[k]===tok[k])) return null;
     const t=tracked&&this.lifeRegistry.get(tracked.pointer);
     const validTrack=t&&t.live&&t.key===tracked.key?{handle:tracked.pointer,life:t.key}:null;
     const o=classify(trace,validTrack,true);
     if(o.scan==='accepted-bot'||o.scan==='accepted-player'){
        const q=trace.calls.at(-1), pos=o.target;
        r={kind:o.scan,validScan:true,pointer:trace.accepted,targetEpoch:q.life,
           observedAt:pos.observedAt,pos:pos.position};
     }else if(o.negative==='native-no-match'&&validTrack){
        const q=trace.calls.filter(x=>x.ptr===validTrack.handle&&x.life===validTrack.life&&x.rayExecuted===true&&!x.visible).at(-1);
        if(q)r={kind:'native-no-match',validScan:true,pointer:q.ptr,targetEpoch:q.life,
                observedAt:q.stamp,completedOriginalRay:true,exactQueriedLifetime:true};
     }else if(o.scan!=='unknown'){
        r={kind:'unknown-no-update',validScan:true};
     }
   }catch(_) { r=null; }
   return this.complete(tok,s,now,r);
 }
}

module.exports={classify,Adapter};
