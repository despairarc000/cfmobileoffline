/*
 * Phase 1 minimal grAI activity counter — a read-only RESEARCH probe.
 *
 * Generated locally by phase1_probe.py prepare from a known-SHA256 APK.
 * This script must not be committed after rendering; generated 16-byte
 * fingerprints derive from a third-party native game library.
 *
 * __GUARDS_PLACEHOLDER__ is replaced with exact entry byte signatures for:
 * BP.AddAI, grAI.Start, grAI.Update, grAI.NewDestination.
 *
 * This is NOT a full in-memory ELF SHA check, does NOT prove ABI, and can
 * still crash or affect performance if the runtime library differs.
 * Attach only on an explicitly authorized compatible test process.
 */
'use strict';

const GUARDS = __GUARDS_PLACEHOLDER__;
const LIMIT_BOTS = 20;
const REPORT_PERIOD_MS = 5000;
const LIBRARY = 'libil2cpp.so';

let alive = true;
let installed = false;
let observer = null;
let interval = null;
let hookHandles = [];
const bots = new Map();
const counters = Object.create(null);
const errors = [];
let anonymousNext = 1;

function validRuntime(module) {
  if (Process.arch !== 'arm' || Process.pointerSize !== 4) {
    console.log('[phase1] refusing: expected ARM32 process');
    return false;
  }
  for (const g of GUARDS) {
    if (!Number.isInteger(g.rva) || g.rva < 0 ||
        g.rva + g.bytes.length > module.size) {
      console.log('[phase1] refusing: method address outside module: ' + g.name);
      return false;
    }
    try {
      const memory = module.base.add(g.rva).readByteArray(g.bytes.length);
      if (memory === null) throw new Error('unreadable memory');
      const data = new Uint8Array(memory);
      if (data.length !== g.bytes.length ||
          g.bytes.some((value, i) => value !== data[i])) {
        console.log('[phase1] refusing: entry prologue mismatches local file: ' + g.name);
        return false;
      }
    } catch (error) {
      console.log('[phase1] refusing: cannot verify method prologue: ' + g.name);
      return false;
    }
  }
  return true;
}

function anonymousKey(pointer) {
  const raw = pointer.toString();
  if (!bots.has(raw) && bots.size < LIMIT_BOTS) {
    bots.set(raw, { id: 'bot' + (anonymousNext++), Start: 0, Update: 0,
                     NewDestination: 0 });
  }
  return bots.get(raw);
}

function counter(module, guard, phase) {
  const entry = module.base.add(guard.rva);
  try {
    const handle = Interceptor.attach(entry, {
      onEnter(args) {
        // No dereference; this assumes first parameter is an instance pointer.
        counters[guard.name] = (counters[guard.name] || 0) + 1;
        if (phase) {
          const bot = anonymousKey(args[0]);
          if (bot) bot[phase]++;
        }
      },
    });
    hookHandles.push(handle);
  } catch (error) {
    errors.push('hook-unavailable:' + guard.name);
  }
}

function install(module) {
  if (installed || !alive || module.name !== LIBRARY) return;
  if (!validRuntime(module)) {
    alive = false;
    console.log('[phase1] NO HOOKS INSTALLED — build/ABI verification failed');
    return;
  }
  // Attach smallest necessary set. No setters, no read of health/enemies,
  // no logging raw pointers or position values, no writes/replacements.
  installed = true;
  for (const g of GUARDS) {
    const phase = g.name.startsWith('grAI.') ? g.name.slice(5) : null;
    counter(module, g, phase);
  }
  console.log('[phase1] installed ' + hookHandles.length +
              ' guarded observation-only hooks; open an OFFLINE match');
}

observer = Process.attachModuleObserver({
  onAdded(module) {
    if (module.name === LIBRARY) install(module);
  },
  onRemoved(module) {
    if (module.name === LIBRARY) {
      console.log('[phase1] library unloaded; stopping observation');
      stop();
    }
  },
});

interval = setInterval(() => {
  if (!alive || !installed) return;
  const summary = [];
  for (const record of bots.values()) {
    summary.push({ id: record.id, starts: record.Start,
                   updates: record.Update,
                   new_destinations: record.NewDestination });
  }
  console.log('[phase1] ' + JSON.stringify({
    event_counts: counters,
    approximate_instances: summary,
    hook_failures: errors,
    caveat: 'Anonymous pointer grouping, not verified grAI player identity; '
           + 'no path, aim, projectile, or weapon data decoded',
  }));
}, REPORT_PERIOD_MS);

function stop() {
  if (!alive && !installed) return;
  alive = false;
  if (interval !== null) clearInterval(interval);
  for (const h of hookHandles) {
    try { h.detach(); } catch (_) {}
  }
  hookHandles = [];
  if (observer !== null) observer.detach();
}

rpc.exports = {
  status() {
    return {
      active: alive, installed, counts: counters, bot_count: bots.size,
      hook_failures: errors,
      note: 'read-only instrumentation, not a native AI integration',
    };
  },
  stop() {
    stop();
    return 'detached';
  },
};
