const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const crypto=require('node:crypto');
const src=fs.readFileSync(__dirname+'/../../knowledge-system/evidence/diagnostics/observe_team_controller.js','utf8');
const original='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e';
function digest(data){return crypto.createHash('sha256').update(data).digest('hex');}
function setup({buffer=Buffer.from('abc'),arch='arm',expected=digest(buffer),path='/virtual/libil2cpp.so',onLoad=true}={}) {
  const hooks=new Map(),logs=[]; let rpcExports=null,observer=null, timers=[];
  const module={name:'libil2cpp.so',path,size:0x107fa00,base:{add(rva){return {rva}}}};
  class FakeFile {
    constructor(p,mode){assert.equal(p,path);assert.equal(mode,'rb');this.pos=0;this.closed=false;}
    readBytes(size){const data=buffer.subarray(this.pos,this.pos+size);this.pos+=data.length;return Uint8Array.from(data).buffer;}
    close(){this.closed=true;}
  }
  const context={
    Process:{arch,pointerSize:arch==='arm'?4:8,
      attachModuleObserver(obj){observer=obj;if(onLoad)obj.onAdded(module);return {detach(){}};},
      findRangeByAddress(){return {protection:'r-x'}}},
    Interceptor:{attach(ptr,callbacks){const current=hooks.get(ptr.rva)||[];current.push(callbacks);hooks.set(ptr.rva,current);return {detach(){const at=current.indexOf(callbacks);if(at>=0)current.splice(at,1);}}}},
    File:FakeFile,
    console:{log(msg){logs.push(msg);}},
    setInterval(cb,ms){timers.push(cb);return 1;},
    rpc:{set exports(v){rpcExports=v;},get exports(){return rpcExports;}},
  };
  // Override the digest constant only in tests, to generate a synthetic known build.
  vm.runInNewContext(src.replace(original,expected),context,{filename:'observe_team_controller.js'});
  const self={toString(){return 'self0'},isNull(){return false;},add(offset){assert.equal(offset,0xC);return {readPointer(){return {isNull(){return false;},add(off){assert.equal(off,0x10);return {readS32(){return 1;}}}}}}}};
  function call(rva){for(const c of hooks.get(rva)||[]){const th={};if(c.onEnter)c.onEnter.call(th,[self]);if(c.onLeave)c.onLeave.call(th);}}
  return {hooks,logs,call,status(){return JSON.parse(JSON.stringify(rpcExports.status()));},module,timers,get observer(){return observer;}};
}
test('real SHA256 algorithm matches known abc and supports streamed 64 KiB chunks',()=>{
  const x=setup({buffer:Buffer.from('abc')});assert.equal(x.status().guard,'verified-native');assert.equal(x.hooks.size,8);
  const data=Buffer.alloc(200017);for(let i=0;i<data.length;i++)data[i]=i%251;
  const y=setup({buffer:data});assert.equal(y.status().guard,'verified-native');
});
test('rejects unmatched native hash without installing any hooks',()=>{
  const x=setup({expected:original});assert.equal(x.status().guard,'wrong-native-hash');assert.equal(x.hooks.size,0);
});
test('rejects non-ARM32 and module paths that cannot be hashed',()=>{
  const x=setup({arch:'arm64'});assert.equal(x.status().guard,'wrong-ABI');assert.equal(x.hooks.size,0);
  const y=setup({path:'/data/app/com.gz.cfm/base.apk'});assert.equal(y.status().guard,'module-file-unavailable');assert.equal(y.hooks.size,0);
});
test('positive proof requires both TD.Start and GRais.Updates and a verified mode',()=>{
  const x=setup();assert.equal(x.status().verdict,'UNCONFIRMED');
  x.call(0xD187B0);assert.equal(x.status().verdict,'GRAIS_EXECUTED_MODE_NOT_YET_CONFIRMED');
  x.call(0x4F9694);assert.equal(x.status().verdict,'GRAIS_EXECUTED_MODE_NOT_YET_CONFIRMED');
  x.call(0x95E318);assert.equal(x.status().verdict,'TD_AND_GRAIS_RUNTIME_CONFIRMED');
  x.call(0x4FAFE0);x.call(0x4FB298);x.call(0xCC90F0);
  const s=x.status();assert.equal(s.counts.tdSpawnGR,1);assert.equal(s.counts.tdSpawnBL,1);assert.equal(s.counts.ffaUpdates,1);
  assert.equal(s.distinctTeamBots,1);assert.deepEqual(s.observedModes,[1]);
});
test('module cannot be hooked if its loaded address is outside executable pages',()=>{
  const s=src.replace(original,digest(Buffer.from('abc')));
  let listener={detach(){}},count=0,status;
  const context={Process:{arch:'arm',pointerSize:4,attachModuleObserver(o){o.onAdded({name:'libil2cpp.so',path:'/virtual/libil2cpp.so',size:0x107fa00,base:{add(rva){return {rva}}}});return listener;},findRangeByAddress(){return {protection:'rw-'}}},
  File:class{constructor(){}readBytes(){if(count++)return new ArrayBuffer(0);return Uint8Array.from([97,98,99]).buffer;}close(){}},Interceptor:{attach(){throw Error('should not attach')}},console:{log(){}},setInterval(){},rpc:{set exports(x){status=x}}};
  vm.runInNewContext(s,context);assert.equal(status.status().guard,'hook-error');
});


test('unload revokes confirmation and a new module starts without stale proof',()=>{
  const x=setup();x.call(0x95E318);x.call(0x4F9694);x.call(0xD187B0);
  assert.equal(x.status().verdict,'TD_AND_GRAIS_RUNTIME_CONFIRMED');
  x.observer.onRemoved(x.module);
  assert.equal(x.status().guard,'module-unloaded');
  assert.equal(x.status().verdict,'UNCONFIRMED');
  assert.equal(x.status().counts.teamUpdates,0);
  assert.deepEqual(x.status().observedModes,[]);
  x.observer.onAdded(x.module);
  assert.equal(x.status().guard,'verified-native');
  x.call(0xD187B0);
  assert.equal(x.status().verdict,'GRAIS_EXECUTED_MODE_NOT_YET_CONFIRMED');
  assert.equal(x.status().counts.tdStart,0);
});
