/*
 * Read-only movement trace for the analyzed ARM32 Unity/IL2CPP build.
 *
 * Usage on a compatible test device:
 *   frida -U -f <package.name> -l frida_trace_grai_movement.js --no-pause
 *
 * The script logs method entry/exit only. It does not alter registers, fields,
 * movement, targeting, or firing. Addresses are RVAs for the analyzed build
 * and must not be reused against another libil2cpp.so.
 */
'use strict';

const MODULE = 'libil2cpp.so';
const RVA = {
  grAI_Update: 0xCC90F0,
  grAI_NewDestination: 0xCC9CEC,
  NavMesh_SetDestination: 0xCC55D4,
  NavMesh_get_velocity: 0xCC56DC,
  NavMesh_get_remainingDistance: 0xCC57B4,
  NavMesh_get_hasPath: 0xCC5854,
  NavMesh_get_pathPending: 0xCC58A4,
  NavMesh_set_isStopped: 0xCC59CC,
};

const base = Module.findBaseAddress(MODULE);
if (base === null) {
  throw new Error(`Could not find ${MODULE}`);
}

function address(rva) { return base.add(rva); }
function hex(p) { return p ? p.toString() : 'NULL'; }
function log(msg) { console.log(`[grAI-trace] ${msg}`); }

log(`module=${MODULE} base=${base}`);
log('read-only trace active; no game state is modified');

function hook(name, rva, callbacks) {
  const ptr = address(rva);
  log(`hook ${name} @ ${ptr} (RVA 0x${rva.toString(16)})`);
  Interceptor.attach(ptr, callbacks);
}

hook('grAI.Update', RVA.grAI_Update, {
  onEnter(args) {
    this.self = args[0];
    this.start = Date.now();
    log(`Update enter self=${hex(this.self)}`);
  },
  onLeave(retval) {
    log(`Update leave self=${hex(this.self)} elapsed_ms=${Date.now() - this.start}`);
  },
});

hook('grAI.NewDestination', RVA.grAI_NewDestination, {
  onEnter(args) {
    this.self = args[0];
    log(`NewDestination enter self=${hex(this.self)}`);
  },
  onLeave(retval) {
    log(`NewDestination leave self=${hex(this.self)}`);
  },
});

hook('NavMeshAgent.SetDestination', RVA.NavMesh_SetDestination, {
  onEnter(args) {
    this.agent = args[0];
    // Vector3 ABI details vary by compiler; record raw argument registers first.
    log(`SetDestination enter agent=${hex(this.agent)} r1=${hex(args[1])} r2=${hex(args[2])} r3=${hex(args[3])}`);
  },
  onLeave(retval) {
    log(`SetDestination leave agent=${hex(this.agent)} accepted=${retval.toInt32()}`);
  },
});

function hookGetter(name, rva) {
  hook(name, rva, {
    onEnter(args) { this.agent = args[0]; },
    onLeave(retval) {
      log(`${name} agent=${hex(this.agent)} return=${retval}`);
    },
  });
}

hookGetter('NavMeshAgent.get_hasPath', RVA.NavMesh_get_hasPath);
hookGetter('NavMeshAgent.get_pathPending', RVA.NavMesh_get_pathPending);
hookGetter('NavMeshAgent.get_remainingDistance', RVA.NavMesh_get_remainingDistance);
hookGetter('NavMeshAgent.get_velocity', RVA.NavMesh_get_velocity);

hook('NavMeshAgent.set_isStopped', RVA.NavMesh_set_isStopped, {
  onEnter(args) {
    log(`set_isStopped agent=${hex(args[0])} value=${args[1].toInt32()}`);
  },
});

rpc.exports = {
  status() { return 'read-only grAI movement trace active'; },
};
