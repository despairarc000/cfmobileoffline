#!/usr/bin/env node
'use strict';
// Read-only catalog join. No asset rewriting or inferred rig compatibility.
const fs=require('node:fs');
const EXPECTED_BUNDLE='3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530';
const EXPECTED_METADATA='cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36';

function build(data){
  if(data.bundle_sha256!==EXPECTED_BUNDLE || data.metadata_sha256!==EXPECTED_METADATA)
    throw new Error('Refusing unknown original catalog build');
  const manager=name=>{
    const v=data.manager_wiring.filter(x=>x.manager===name);
    if(v.length!==1 || v[0].scene_records<1)throw new Error('Missing or duplicate '+name+' mode manager');
    return v[0].prefab_registries;
  };
  const team=manager('TD'),melee=manager('dz');
  const chars=reg=>(reg.grs||[]).concat(reg.bls||[]);
  const teamChars=chars(team),knifeChars=chars(melee);
  const unique=(arr,label)=>{const keys=arr.map(x=>x.name);if(keys.length!==new Set(keys).size)throw new Error('Ambiguous '+label+' names');};
  unique(teamChars,'team');unique(knifeChars,'melee');
  const meleeByName=new Map(knifeChars.map(x=>[x.name,x]));
  const animatorById=new Map();
  for(const item of data.team_agent_and_animator_settings){
    const anim=item.components.filter(c=>c.type==='Animator');
    if(anim.length!==1)throw new Error('Ambiguous team Animator for '+item.game_object_name);
    animatorById.set(item.game_object_id,{
      component_id:anim[0].id,
      controller_file_id:anim[0].fields.m_Controller.m_FileID,
      controller_path_id:anim[0].fields.m_Controller.m_PathID,
      apply_root_motion:anim[0].fields.m_ApplyRootMotion
    });
  }
  const has=(v,name)=>v.application_components.some(c=>c.class===name && c.enabled===true);
  const candidates=teamChars.filter(x=>meleeByName.has(x.name)).map(x=>{
    const match=meleeByName.get(x.name),anim=animatorById.get(x.path_id);
    if(!has(x,'GRais') || !has(match,'dai') || !anim)throw new Error('Missing controllers/Animator for '+x.name);
    if(x.path_id===match.path_id)throw new Error('Unexpected same prefab identity for '+x.name);
    return {
      character_name:x.name,asset_file:x.file,
      team_prefab_path_id:x.path_id,
      melee_prefab_path_id:match.path_id,
      team_animator:anim,
      melee_animator: null,
      classification:'matching-name-distinct-prefabs-only',
      actual_avatar_and_hand_compatibility:'unverified'
    };
  });
  const keys=['knif1','knif2','knif3','knif4'];
  const groups=Object.fromEntries(keys.map(k=>{
    if(!Array.isArray(melee[k]) || !melee[k].length)throw new Error('Missing melee group '+k);
    return [k,melee[k].map(x=>({
      asset_name:x.name,file:x.file,path_id:x.path_id,
      ite3p_audio_component_id:(x.application_components.find(c=>c.class==='ite3p'&&c.enabled===true)||{}).component_id||null
    }))];
  }));
  const triggers=melee.anis;
  if(!Array.isArray(triggers) || triggers.length!==4 || triggers.some(t=>typeof t!=='string'))throw new Error('Missing melee animation parameter names');
  const focus=candidates.find(x=>x.character_name==='樱-GR'),knife=groups.knif2.find(x=>x.asset_name==='屠龙');
  if(!focus || !knife)throw new Error('Chosen research exemplar absent from original catalog');
  return {
    scope:'original serialized UnityFS nodes that decoded without synthetic data; name match is not rig compatibility',
    source:'knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json',
    original_bundle_sha256:EXPECTED_BUNDLE,original_metadata_sha256:EXPECTED_METADATA,
    source_scene_registry_count:{team:data.manager_wiring.find(x=>x.manager==='TD').scene_records,melee:data.manager_wiring.find(x=>x.manager==='dz').scene_records},
    team_character_count:teamChars.length,melee_character_count:knifeChars.length,
    exact_name_matches:candidates.length,
    candidates,melee_weapon_groups:groups,
    melee_animation_parameter_names:triggers,
    example_visual_only_research_pair:{
      character_name:focus.character_name,
      team_prefab_path_id:focus.team_prefab_path_id,
      melee_prefab_path_id:focus.melee_prefab_path_id,
      team_controller_path_id:focus.team_animator.controller_path_id,
      model_name:knife.asset_name,
      model_file:knife.file,model_path_id:knife.path_id,
      parameter_to_knife_group_mapping:'unknown',
      compatible_avatar:'not tested',compatible_hand_attachment:'not tested',
      status:'candidate to inspect, not approved for runtime equip'
    },
    missing_proof:[
      'melee prefab Animator and Avatar component references',
      'skeleton Transform hierarchy and bone binding equivalence for both prefab IDs',
      'knife model pivot/parent scale and compatible GRais hand Transform',
      'AnimatorOverrideController clips and parameter/transition compatibility',
      'runtime spawn and reversible gun/knife/gun visual behavior'
    ],
    caveat:'names k3/k2/k4/k6 are strings, not proof of animation clip or controller compatibility'
  };
}
if(require.main===module){
  try{
    if(process.argv.length!==3)throw new Error('Usage: node audit_team_melee_candidates.cjs OFFLINE_AI_MODE_WIRING.json');
    const catalog=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
    process.stdout.write(JSON.stringify(build(catalog),null,2)+'\n');
  }catch(e){console.error(e.message);process.exitCode=1;}
}
module.exports={build};

