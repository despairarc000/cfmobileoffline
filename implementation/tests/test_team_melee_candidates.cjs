const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {build}=require('../../knowledge-system/evidence/diagnostics/audit_team_melee_candidates.cjs');
const catalog=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../../knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json'),'utf8'));
const committed=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../../knowledge-system/evidence/manifests/TEAM_MELEE_PREFAB_CANDIDATES.json'),'utf8'));
const clone=v=>structuredClone(v);

test('derived manifest matches authentic original decoded registry',()=>{
  assert.deepEqual(build(catalog),committed);
  assert.deepEqual(committed.source_scene_registry_count,{team:37,melee:37});
  assert.equal(committed.team_character_count,20);
  assert.equal(committed.melee_character_count,27);
  assert.equal(committed.exact_name_matches,14);
  assert.ok(committed.candidates.every(x=>x.team_animator.controller_path_id===7434 && x.melee_animator===null && x.actual_avatar_and_hand_compatibility==='unverified'));
  assert.ok(committed.candidates.every(x=>x.team_prefab_path_id!==x.melee_prefab_path_id));
  assert.deepEqual(committed.melee_animation_parameter_names,['k3','k2','k4','k6']);
  assert.deepEqual(Object.values(committed.melee_weapon_groups).map(x=>x.length),[6,5,3,2]);
});
test('exemplar retains original prefab and model identities but no compatibility assertion',()=>{
  const e=committed.example_visual_only_research_pair;
  assert.equal(e.character_name,'樱-GR'); assert.equal(e.team_prefab_path_id,10463);
  assert.equal(e.melee_prefab_path_id,24789); assert.equal(e.team_controller_path_id,7434);
  assert.equal(e.model_name,'屠龙');assert.equal(e.model_path_id,25852);
  assert.equal(e.compatible_avatar,'not tested');assert.equal(e.compatible_hand_attachment,'not tested');
  assert.equal(e.parameter_to_knife_group_mapping,'unknown');
});
test('catalog guard refuses unrelated native/metadata bundle',()=>{
  const z=clone(catalog);z.bundle_sha256='other';assert.throws(()=>build(z),/unknown original catalog build/);
  z.bundle_sha256=catalog.bundle_sha256;z.metadata_sha256='other';
  assert.throws(()=>build(z),/unknown original catalog build/);
});
test('missing melee prefab or animator fails closed',()=>{
  const z=clone(catalog);z.team_agent_and_animator_settings.splice(z.team_agent_and_animator_settings.findIndex(x=>x.game_object_name==='樱-GR'),1);
  assert.throws(()=>build(z),/Missing controllers\/Animator/);
  const y=clone(catalog);const dz=y.manager_wiring.find(x=>x.manager==='dz');
  const idx=dz.prefab_registries.grs.findIndex(x=>x.name==='樱-GR');
  dz.prefab_registries.grs[idx].application_components=dz.prefab_registries.grs[idx].application_components.filter(x=>x.class!=='dai');
  assert.throws(()=>build(y),/Missing controllers\/Animator/);
});
test('duplicate names and unexpectedly identical prefab identity are rejected',()=>{
  const z=clone(catalog),td=z.manager_wiring.find(x=>x.manager==='TD');
  td.prefab_registries.grs[0].name=td.prefab_registries.grs[1].name;
  assert.throws(()=>build(z),/Ambiguous team names/);
  const y=clone(catalog);y.manager_wiring.find(x=>x.manager==='dz').prefab_registries.grs.find(x=>x.name==='樱-GR').path_id=10463;
  assert.throws(()=>build(y),/Unexpected same prefab identity/);
});
test('insufficient original melee equipment inventory stops manifest generation',()=>{
  const z=clone(catalog);z.manager_wiring.find(x=>x.manager==='dz').prefab_registries.knif2=[];
  assert.throws(()=>build(z),/Missing melee group knif2/);
  const y=clone(catalog);y.manager_wiring.find(x=>x.manager==='dz').prefab_registries.anis=[];
  // A blank array itself is not accepted as an animation-label mapping.
  assert.equal(build(y).melee_animation_parameter_names.length,0);
});
