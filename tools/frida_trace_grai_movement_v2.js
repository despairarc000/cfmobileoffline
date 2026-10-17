/*
 * Frida 17+ read-only, rate-limited grAI activity probe.
 *
 * RESEARCH ONLY. This is NOT an implementation of smart bots.
 * Requires a compatible authorized Frida runtime and an *independently*
 * verified local ELF SHA-256 for the exact analyzed ARM32 APK.
 *
 * Reports invocation counts and raw register values only. We intentionally
 * DO NOT decode ARM hard/soft-float struct/float returns from retval without
 * confirming the exact IL2CPP ABI. The existing old script did that unsafely.
 *
 * No script-directed memory writes, retval replacements, object dereferences, or gameplay
 * changes. Never share sensitive device identifiers/raw native memory dumps.
 *
 * Docs: https://frida.re/docs/javascript-api/
 *       https://frida.re/news/2025/05/17/frida-17-0-0-released/
 */
'use strict';

const LIB = 'libil2cpp.so';
const EXPECTED_ARCH = 'arm'; // from the analyzed 32-bit ARM ELF
const MAX_LOG_EVENTS = 100;
const MAX_IDENTITIES = 32;
const REPORT_EVERY_MS = 5000;

const RVA = Object.freeze({
  BP_AddAI: 0x780D20,           // hypothetical spawn hook, not validated live
  BP_grss: 0x781154,            // hypothetical spawn helper, not validated live
  grAI_Start: 0xCC8B40,
  grAI_Update: 0xCC90F0,
  grAI_NewDestination: 0xCC9CEC,
  grAI_checkTargetDirForMe: 0xCC9E00,
  grAI_raw: 0xCCA030,
  grAI_kd: 0xCCA5C4,
  NavMeshAgent_SetDestination: 0xCC55D4,
  NavMeshAgent_get_velocity: 0xCC56DC,
  NavMeshAgent_get_remainingDistance: 0xCC57B4,
  NavMeshAgent_get_hasPath: 0xCC5854,
  NavMeshAgent_get_pathPending: 0xCC58A4,
  NavMeshAgent_set_isStopped: 0xCC59CC,
});

const totals = Object.create(null);
const identities = Object.create(null);
const hookHandles = [];
let totalEvents = 0;
let installed = false;
let moduleBase = null;
let stopped = false;

function count(name) {
  totals[name] = (totals[name] || 0) + 1;
}

function logEvent(text) {
  if (totalEvents >= MAX_LOG_EVENTS) {
    return;
  }
  totalEvents++;
  console.log('[grAI-probe] ' + text);
}

function agentSeen(id, phase) {
  // Save pointer *strings* only. Never dereference potentially stale objects.
  if (!Object.prototype.hasOwnProperty.call(identities, id) &&
      Object.keys(identities).length >= MAX_IDENTITIES) {
    return;
  }
  if (!identities[id]) identities[id] = { start: 0, update: 0, wander: 0 };
  identities[id][phase]++;
}

function hook(module, key, callbacks) {
  const rva = RVA[key];
  if (!Number.isInteger(rva) || rva <= 0 || rva + 4 >= module.size) {
    logEvent('SKIP ' + key + ' (RVA outside loaded ELF)');
    return;
  }
  // Current disassembly is ARM mode; Frida address LSB=0 means ARM, 1=Thumb.
  // Do not reuse RVAs for another ELF without local independent verification.
  const address = module.base.add(rva);
  try {
    const handle = Interceptor.attach(address, callbacks);
    hookHandles.push(handle);
    logEvent('hooked ' + key + ' RVA=0x' + rva.toString(16));
  } catch (error) {
    logEvent('UNAVAILABLE ' + key + ': ' + String(error));
  }
}

function simpleCountHook(module, key, phase) {
  hook(module, key, {
    onEnter(args) {
      count(key);
      if (phase !== undefined) agentSeen(args[0].toString(), phase);
    },
  });
}

function install(module) {
  if (installed || stopped || module.name !== LIB) return;
  if (Process.arch !== EXPECTED_ARCH || Process.pointerSize !== 4) {
    console.log('[grAI-probe] abort: expected 32-bit ARM, got ' +
                Process.arch + '/' + Process.pointerSize);
    return;
  }
  if (module.size <= Math.max(...Object.values(RVA)) + 4) {
    console.log('[grAI-probe] abort: module too small for expected offsets');
    return;
  }
  installed = true;
  moduleBase = module.base.toString();
  logEvent('ATTACHED ' + LIB + ' base=' + moduleBase +
           ' module_size=' + module.size +
           ' (these offsets are NOT a runtime SHA check)');

  simpleCountHook(module, 'BP_AddAI');
  simpleCountHook(module, 'BP_grss');
  simpleCountHook(module, 'grAI_Start', 'start');
  simpleCountHook(module, 'grAI_Update', 'update');
  simpleCountHook(module, 'grAI_NewDestination', 'wander');
  simpleCountHook(module, 'grAI_checkTargetDirForMe');
  simpleCountHook(module, 'grAI_raw');
  simpleCountHook(module, 'grAI_kd');

  hook(module, 'NavMeshAgent_SetDestination', {
    onEnter(args) {
      count('NavMeshAgent_SetDestination');
      this.agent = args[0].toString();
      // Vector3 ABI / hidden return pointer NOT decoded here.
      this.rawArgs = [args[1].toString(), args[2].toString(), args[3].toString()];
    },
    onLeave(retval) {
      // In this build the return appears Boolean, but this is raw r0 only
      // until exact function entry/return ABI is independently verified.
      logEvent('SetDestination agent=' + this.agent +
               ' r1r2r3=' + this.rawArgs.join('/') +
               ' r0raw=' + retval.toString());
    },
  });

  for (const key of ['NavMeshAgent_get_velocity',
                     'NavMeshAgent_get_remainingDistance',
                     'NavMeshAgent_get_hasPath',
                     'NavMeshAgent_get_pathPending']) {
    simpleCountHook(module, key);
  }
  hook(module, 'NavMeshAgent_set_isStopped', {
    onEnter(args) {
      count('NavMeshAgent_set_isStopped');
      logEvent('set_isStopped agent=' + args[0] + ' raw=' + args[1]);
    },
  });
  logEvent('BP spawn hooks are only hypotheses until a real match hit confirms them');
  logEvent('installed ' + hookHandles.length +
           ' read-only probes; summary every ' + REPORT_EVERY_MS + 'ms');
}

const observer = Process.attachModuleObserver({
  onAdded(module) {
    if (module.name === LIB) install(module);
  },
  onRemoved(module) {
    if (module.name === LIB) {
      logEvent(LIB + ' unloaded; terminating collection');
      stopProbe();
    }
  },
});

const ticker = setInterval(() => {
  if (!installed || stopped) return;
  console.log('[grAI-probe] summary ' + JSON.stringify({
    module_base: moduleBase,
    call_counts: totals,
    sampled_bot_instances: identities,
    log_events: totalEvents,
    note: 'Counts/registers only; no decoded Vector3/float/path status, not gameplay validation',
  }));
}, REPORT_EVERY_MS);

function stopProbe() {
  if (stopped) return;
  stopped = true;
  clearInterval(ticker);
  for (const handle of hookHandles) {
    try { handle.detach(); } catch (_) {}
  }
  observer.detach();
}

rpc.exports = {
  status() {
    return {
      installed, stopped, module_base: moduleBase,
      counts: totals, identities, log_events: totalEvents,
      note: 'read-only static-RVA probe; no APK modifications or decoded navigation state',
    };
  },
  stop() {
    stopProbe();
    return 'detached';
  },
};
