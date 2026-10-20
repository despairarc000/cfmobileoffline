/*
 * Stage 1: exact-original-native, observation-only telemetry for the user's team mode.
 * Frida 17+ compatible. No game-state writes, no call replacements.
 * Runtime Frida attachment is a prerequisite and is NOT provided by this file.
 */
'use strict';
const TARGET = 'libil2cpp.so';
const EXPECTED_SHA256 = 'ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e';
const RVA = Object.freeze({
  mode_start: 0x95E318,
  td_start: 0x4F9694,
  td_spawn_gr: 0x4FAFE0,
  td_spawn_bl: 0x4FB298,
  team_bot_start: 0xD17F88,
  team_bot_updates: 0xD187B0,
  freeforall_bot_update: 0xCC90F0,
  melee_bot_update: 0x9F1F34,
});

// Incremental SHA-256, deliberately local to the script: no Java bridge, shell,
// filesystem writes, or dynamically loaded hashing library is used.
function sha256OfFile(path) {
  const K = [
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2,
  ];
  const H = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
  const block = new Uint8Array(64), W = new Int32Array(64);
  let used=0, bytes=0;
  const rotate=(x,n)=>(x>>>n)|(x<<(32-n));
  function digestBlock() {
    for(let i=0;i<16;i++) W[i]=(block[4*i]<<24)|(block[4*i+1]<<16)|(block[4*i+2]<<8)|block[4*i+3];
    for(let i=16;i<64;i++) {
      const x=W[i-15],y=W[i-2];
      W[i]=(((rotate(y,17)^rotate(y,19)^(y>>>10))+W[i-7])|0)+(((rotate(x,7)^rotate(x,18)^(x>>>3))+W[i-16])|0);
    }
    let [a,b,c,d,e,f,g,h]=H;
    for(let i=0;i<64;i++) {
      const s1=rotate(e,6)^rotate(e,11)^rotate(e,25), ch=(e&f)^(~e&g);
      const t1=((((h+s1)|0)+ch)|0)+(((K[i]+W[i])|0));
      const s0=rotate(a,2)^rotate(a,13)^rotate(a,22),maj=(a&b)^(a&c)^(b&c);
      const t2=(s0+maj)|0;
      h=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a;a=(t1+t2)|0;
    }
    const next=[a,b,c,d,e,f,g,h];
    for(let i=0;i<8;i++) H[i]=(H[i]+next[i])|0;
    used=0;
  }
  function feed(v) {for(let j=0;j<v.length;j++){block[used++]=v[j];bytes++;if(used===64)digestBlock();}}
  const f = new File(path,'rb');
  try {for(;;){const buf=new Uint8Array(f.readBytes(65536));if(buf.length===0) break; feed(buf);}}
  finally {f.close();}
  const total=bytes;
  block[used++]=0x80;
  if(used>56){while(used<64)block[used++]=0;digestBlock();}
  while(used<56)block[used++]=0;
  const high=Math.floor(total/0x20000000),low=(total*8)>>>0;
  for(let i=0;i<4;i++)block[56+i]=(high>>>(24-8*i))&255;
  for(let i=0;i<4;i++)block[60+i]=(low>>>(24-8*i))&255;
  digestBlock();
  return H.map(v=>(v>>>0).toString(16).padStart(8,'0')).join('');
}

const count = {modeStart:0, tdStart:0, tdSpawnGR:0, tdSpawnBL:0, teamStart:0, teamUpdates:0, ffaUpdates:0, meleeUpdates:0};
const instances = new Set();
const knownModes = new Set();
let enabled=false, guard='not-loaded';
let observer=null, listeners=[];
function clearEvidence(){
  for(const key of Object.keys(count))count[key]=0;
  instances.clear();knownModes.clear();
}
const log=m=>console.log('[team-controller] '+m);
function snapshot(){
  const active=enabled && guard==='verified-native';
  const isTeam=active && (knownModes.has(1)||knownModes.has(7)) && count.tdStart>0 && count.teamUpdates>0;
  return {guard,observedModes:[...knownModes].sort(),counts:{...count},distinctTeamBots:instances.size,
    verdict:isTeam?'TD_AND_GRAIS_RUNTIME_CONFIRMED':active && count.teamUpdates>0?'GRAIS_EXECUTED_MODE_NOT_YET_CONFIRMED':'UNCONFIRMED'};
}
function addHook(mod,label,rva,fn){
  const address=mod.base.add(rva);
  const range=Process.findRangeByAddress(address);
  if (!range || !range.protection.includes('x')) throw new Error(label+' address is not executable');
  listeners.push(Interceptor.attach(address,{onEnter:fn}));
}
function setMode(self){
  try {
    if (self.isNull()) return;
    const modeState=self.add(0xC).readPointer();
    if(modeState.isNull())return;
    const mode=modeState.add(0x10).readS32();
    if (mode>=0 && mode<=9)knownModes.add(mode);
  } catch(e) {log('mode-state unreadable; mode not inferred');}
}
function start(mod){
  if(enabled)return;
  if(Process.arch!=='arm' || Process.pointerSize!==4){guard='wrong-ABI';log('REFUSED: original ARM32 required');return;}
  if(!mod.path || !mod.path.endsWith('/'+TARGET)){
    guard='module-file-unavailable';log('REFUSED: native module is not an independent readable .so file; '+String(mod.path));return;
  }
  const max=Math.max(...Object.values(RVA));
  if(mod.size<max+32){guard='module-too-small';log('REFUSED: native image too small for exact-build RVAs');return;}
  let got;
  try {got=sha256OfFile(mod.path);}catch(e){guard='hash-read-failed';log('REFUSED: cannot hash native module file: '+e);return;}
  if(got!==EXPECTED_SHA256){guard='wrong-native-hash';log('REFUSED: original native SHA mismatch; got '+got);return;}
  guard='verified-native';
  try {
    addHook(mod,'moskket.Start',RVA.mode_start,function(args){count.modeStart++;});
    addHook(mod,'TD.Start',RVA.td_start,function(args){count.tdStart++;});
    addHook(mod,'TD.grss',RVA.td_spawn_gr,function(args){count.tdSpawnGR++;});
    addHook(mod,'TD.blss',RVA.td_spawn_bl,function(args){count.tdSpawnBL++;});
    addHook(mod,'GRais.Start',RVA.team_bot_start,function(args){count.teamStart++;if(instances.size<128)instances.add(args[0].toString());});
    addHook(mod,'GRais.Updates',RVA.team_bot_updates,function(args){count.teamUpdates++;if(instances.size<128)instances.add(args[0].toString());});
    addHook(mod,'grAI.Update',RVA.freeforall_bot_update,function(args){count.ffaUpdates++;});
    addHook(mod,'dai.Update',RVA.melee_bot_update,function(args){count.meleeUpdates++;});
    enabled=true;log('ARM32 original hash verified; tracking TD/GRais plus controls; no game-state writes');
  }catch(e){for(const hook of listeners)hook.detach();listeners=[];guard='hook-error';log('REFUSED: attaching hook failed: '+e);}
}
// Count selected mode on successful return, after moskket's initial stt binding.
// A separate onLeave hook avoids assuming it already exists on method entry.
function attachModeReturn(mod){
  const p=mod.base.add(RVA.mode_start);
  listeners.push(Interceptor.attach(p,{onEnter(args){this.bot=args[0];},onLeave(){setMode(this.bot);}}));
}
function prepare(mod){
  if(mod.name!==TARGET)return;
  start(mod);
  if(enabled){try{attachModeReturn(mod);}catch(e){log('mode onLeave observer unavailable: '+e);}}
}
if(Process.arch==='arm'&&Process.pointerSize===4){
  observer=Process.attachModuleObserver({onAdded:prepare,onRemoved(mod){if(mod.name===TARGET){guard='module-unloaded';enabled=false;for(const h of listeners)h.detach();listeners=[];clearEvidence();}}});
}else{guard='wrong-ABI';log('REFUSED: ARM32 process required');}
setInterval(()=>{if(enabled)log(JSON.stringify(snapshot()));},5000);
rpc.exports={status(){return snapshot();}};

