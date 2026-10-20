#!/usr/bin/env python3
"""Read-only comparison of original TD, melee, and knife object identities.

Consumes intact serialized sharedassets3.assets bytes extracted from a hash-pinned
original APK. Uses UnityPy only for type-tree reads, never writes Unity assets.
Name agreement is not equivalent to Avatar, skeleton or attack compatibility.
"""
import argparse
import hashlib
import json
from pathlib import Path

TD_PATH = 10463       # 樱-GR, team GRais
MELEE_PATH = 24789    # 樱-GR, knife dai
KNIFE_PATH = 25852    # 屠龙 model in dz.knif2
MAX_OBJECTS = 5000
ORIGINAL_SHAREDASSETS3_SHA256 = '7cebb06bec5f8d34c2eae4912cd3c578749a4901a452b28c8180c9265c08f4bc'
ORIGINAL_NATIVE_SHA256 = 'ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
ORIGINAL_METADATA_SHA256 = 'cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36'
ORIGINAL_UNITY_VERSION = '2020.3.12f1c1'
TD_CONTROLLER_COMPONENT = 54961  # original GRais MonoBehaviour on GameObject 10463
MELEE_CONTROLLER_COMPONENT = 54597  # original dai MonoBehaviour on GameObject 24789

class EvidenceError(ValueError):
    pass

def ptr_id(value):
    """Accept only local serialized Unity PPtrs, reject external file references."""
    if isinstance(value, dict):
        if 'component' in value:
            return ptr_id(value['component'])
        if 'm_FileID' in value and 'm_PathID' in value:
            if int(value['m_FileID']) != 0:
                return None
            return int(value['m_PathID']) or None
    return None

class ObjectGraph:
    def __init__(self, readers):
        self.index = {}
        self.cache = {}
        for r in readers:
            ident = int(r.path_id)
            if ident in self.index:
                raise EvidenceError(f'duplicate path ID {ident}')
            self.index[ident] = r

    def read(self, ident, expected=None, optional=False):
        if ident not in self.index:
            if optional:
                return None
            raise EvidenceError(f'missing original object {ident}')
        reader = self.index[ident]
        actual = reader.type.name
        if expected and actual not in expected:
            raise EvidenceError(f'object {ident} is {actual}, expected {expected}')
        if ident not in self.cache:
            try:
                data = reader.read_typetree()
            except Exception as exc:
                raise EvidenceError(f'cannot decode authentic {actual} {ident}: {exc}') from exc
            if not isinstance(data, dict):
                raise EvidenceError(f'unexpected type tree {actual} {ident}')
            self.cache[ident] = data
        return {'id': ident, 'type': actual, 'fields': self.cache[ident]}

    def go_components(self, go_id):
        go = self.read(go_id, ('GameObject',))
        result = []
        for link in go['fields'].get('m_Component', []):
            cid = ptr_id(link)
            if cid is None:
                continue  # external ref is unknown, not evidence of absence
            reader = self.index.get(cid)
            if reader is None:
                raise EvidenceError(f'GameObject {go_id}: missing component {cid}')
            # Script components may lack a usable managed type tree. Their
            # reader type is enough to locate the native Unity components.
            kind = reader.type.name
            c = self.read(cid) if kind in ('Transform', 'RectTransform', 'Animator', 'SkinnedMeshRenderer') else {'id':cid, 'type':kind, 'fields':{}}
            result.append(c)
        return go, result

    def transform(self, go_id):
        go, components = self.go_components(go_id)
        transform = [c for c in components if c['type'] in ('Transform', 'RectTransform')]
        if len(transform) != 1:
            raise EvidenceError(f'GO {go_id}: expected single Transform, got {len(transform)}')
        return go, transform[0], components

    def hierarchy(self, go_id):
        root, start, _ = self.transform(go_id)
        nodes, stack, visited = [], [(start['id'], '')], set()
        while stack:
            tid, prefix = stack.pop()
            if tid in visited:
                raise EvidenceError(f'repeated Transform {tid} (cycle or shared child)')
            visited.add(tid)
            if len(visited) > MAX_OBJECTS:
                raise EvidenceError('hierarchy too large')
            transform = self.read(tid, ('Transform', 'RectTransform'))
            data = transform['fields']
            child_go = ptr_id(data.get('m_GameObject'))
            if child_go is None:
                raise EvidenceError(f'Transform {tid}: no local GameObject ref')
            child_name = self.read(child_go, ('GameObject',))['fields'].get('m_Name')
            if not isinstance(child_name, str):
                raise EvidenceError(f'GameObject {child_go}: missing name')
            path = prefix+'/'+child_name
            nodes.append({'transform_id':tid, 'game_object_id':child_go, 'name':child_name,
                          'path':path, 'local_position':data.get('m_LocalPosition'),
                          'local_rotation':data.get('m_LocalRotation'),
                          'local_scale':data.get('m_LocalScale')})
            for child in reversed(data.get('m_Children', [])):
                child_id=ptr_id(child)
                if child_id is None:
                    raise EvidenceError(f'Transform {tid}: unresolved child PPtr')
                child_obj = self.read(child_id, ('Transform', 'RectTransform'))
                recorded_parent = ptr_id(child_obj['fields'].get('m_Father'))
                if recorded_parent is not None and recorded_parent != tid:
                    raise EvidenceError(f'Transform {child_id}: parent ref differs from {tid}')
                stack.append((child_id, path))
        return {'root_game_object_id':go_id, 'root_transform_id':start['id'],
                'node_count':len(nodes), 'nodes':nodes}

    def character(self, go_id):
        go, root_transform, components = self.transform(go_id)
        anim = [c for c in components if c['type']=='Animator']
        if len(anim) != 1:
            raise EvidenceError(f'character {go_id}: expected 1 Animator; got {len(anim)}')
        a = anim[0]
        ctrl = a['fields'].get('m_Controller')
        avatar = a['fields'].get('m_Avatar')
        bones = self.hierarchy(go_id)
        renderers=[]
        transform_paths={node['transform_id']: node['path'] for node in bones['nodes']}
        for node in bones['nodes']:
            _, parts = self.go_components(node['game_object_id'])
            for item in parts:
                if item['type']!='SkinnedMeshRenderer':
                    continue
                f=item['fields']
                renderers.append({'component_id':item['id'], 'at_path':node['path'],
                                  'root_bone_transform_id':ptr_id(f.get('m_RootBone')),
                                  'root_bone_path':transform_paths.get(ptr_id(f.get('m_RootBone'))),
                                  'bone_transform_ids':[ptr_id(v) for v in f.get('m_Bones',[])],
                                  'ordered_bone_paths':[transform_paths.get(ptr_id(v)) for v in f.get('m_Bones',[])],
                                  'mesh_id':ptr_id(f.get('m_Mesh'))})
        return {'game_object_id':go_id, 'name':go['fields'].get('m_Name'),
                'animator':{'id':a['id'], 'controller':ctrl, 'avatar':avatar,
                            'apply_root_motion':a['fields'].get('m_ApplyRootMotion')},
                'hierarchy':bones, 'skinned_mesh_renderers':renderers}

    def controller_mount(self, root_id, component_id, expected_kind):
        """Inspect original public shou field; cannot infer a mount from the name."""
        reader = self.index.get(component_id)
        if reader is None or reader.type.name != 'MonoBehaviour':
            raise EvidenceError(f'controller MonoBehaviour {component_id} is missing or wrong type')
        try:
            data = reader.read_typetree()
        except Exception as exc:
            return {'controller_component_id':component_id,
                    'status':'MANAGED_TYPE_TREE_UNAVAILABLE', 'reason':str(exc)}
        if not isinstance(data, dict):
            raise EvidenceError(f'controller MonoBehaviour {component_id} has non-dict type tree')
        owner = ptr_id(data.get('m_GameObject'))
        if owner is not None and owner != root_id:
            raise EvidenceError(f'controller {component_id} is attached to {owner}, not {root_id}')
        if 'shou' not in data:
            return {'controller_component_id':component_id,
                    'status':'SHOU_NOT_DECODED_OR_ABSENT'}
        mount = ptr_id(data['shou'])
        if mount is None:
            return {'controller_component_id':component_id,
                    'status':'SHOU_POINTER_NULL_OR_EXTERNAL'}
        node = self.read(mount, (expected_kind,))
        if expected_kind == 'GameObject':
            _, transform, _ = self.transform(mount)
            mount_transform_id = transform['id']
            mount_go_id = mount
        else:
            mount_go_id = ptr_id(node['fields'].get('m_GameObject'))
            if mount_go_id is None:
                raise EvidenceError(f'controller mount Transform {mount} lacks GameObject')
            mount_transform_id = mount
        hierarchy = self.hierarchy(root_id)
        hits = [item for item in hierarchy['nodes']
                if item['transform_id'] == mount_transform_id and item['game_object_id'] == mount_go_id]
        return {'controller_component_id':component_id, 'status':'LOCAL_SHOU_POINTER_RESOLVED',
                'mount_field_kind':expected_kind, 'mount_object_id':mount,
                'mount_game_object_id':mount_go_id,
                'mount_transform_id':mount_transform_id,
                'inside_character_hierarchy':bool(hits),
                'mount_transform_path':hits[0]['path'] if hits else None}

    def knife(self, go_id):
        go, transform, components=self.transform(go_id)
        hier=self.hierarchy(go_id)
        return {'game_object_id':go_id, 'name':go['fields'].get('m_Name'),
                'root_transform_id':transform['id'],
                'local_position':transform['fields'].get('m_LocalPosition'),
                'local_rotation':transform['fields'].get('m_LocalRotation'),
                'local_scale':transform['fields'].get('m_LocalScale'),
                'component_types':[c['type'] for c in components], 'hierarchy':hier}

def compare(graph):
    team=graph.character(TD_PATH)
    melee=graph.character(MELEE_PATH)
    knife=graph.knife(KNIFE_PATH)
    team_mount=graph.controller_mount(TD_PATH, TD_CONTROLLER_COMPONENT, 'GameObject')
    melee_mount=graph.controller_mount(MELEE_PATH, MELEE_CONTROLLER_COMPONENT, 'Transform')
    if team['name'] != '樱-GR' or melee['name'] != '樱-GR' or knife['name'] != '屠龙':
        raise EvidenceError('serialized name does not match manifest target')
    team_paths={x['path'].split('/',2)[-1] for x in team['hierarchy']['nodes']}
    melee_paths={x['path'].split('/',2)[-1] for x in melee['hierarchy']['nodes']}
    if len(team_paths) != len(team['hierarchy']['nodes']) or len(melee_paths) != len(melee['hierarchy']['nodes']):
        raise EvidenceError('duplicate named Transform path in original character hierarchy')
    same=(team_paths==melee_paths)
    ta=ptr_id(team['animator']['avatar']); ma=ptr_id(melee['animator']['avatar'])
    tc=ptr_id(team['animator']['controller']); mc=ptr_id(melee['animator']['controller'])
    if tc != 7434:
        raise EvidenceError(f'team Animator controller {tc} contradicts original catalog 7434')
    # Avatar pointer equality is suggestive only; no visual equip claim.
    return {'evidence':'static original Unity serialized object graph; not phone/animation runtime',
            'team':team, 'melee':melee, 'knife':knife,
            'team_weapon_hand':team_mount, 'melee_weapon_hand':melee_mount,
            'comparison':{'same_avatar_local_path_id':(ta==ma if ta is not None and ma is not None else None),
                          'team_avatar_id':ta,'melee_avatar_id':ma,
                          'team_animator_controller_id':tc,'melee_animator_controller_id':mc,
                          'identical_named_transform_paths':same,
                          'shared_named_transform_paths':len(team_paths & melee_paths),
                          'team_named_transform_paths':len(team_paths),
                          'melee_named_transform_paths':len(melee_paths),
                          'hand_candidates_team':sorted(x['path'] for x in team['hierarchy']['nodes'] if 'hand' in x['name'].lower() or 'shou' in x['name'].lower()),
                          'hand_candidates_melee':sorted(x['path'] for x in melee['hierarchy']['nodes'] if 'hand' in x['name'].lower() or 'shou' in x['name'].lower()),
                          'weapon_group_animation_parameter_mapping':'UNVERIFIED',
                          'GRais_shou_pointer_correspondence':team_mount['status'],
                          'dai_shou_pointer_correspondence':melee_mount['status'],
                          'actual_knife_while_roaming':'UNTESTED'},
            'status':'STATIC_COMPARISON_ONLY_NO_EQUIP_APPROVAL'}

def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for data in iter(lambda:f.read(2*1024*1024), b''):
            h.update(data)
    return h.hexdigest()

def verify_original_asset(path):
    actual = digest(path)
    if actual != ORIGINAL_SHAREDASSETS3_SHA256:
        raise EvidenceError('unexpected original sharedassets3 hash: '+actual)
    return actual

def configure_original_il2cpp_generator(env, native, metadata):
    """Optionally recover missing managed MonoBehaviour type trees from exact raw evidence.

    Does not modify serialized assets or the original binary inputs. Installing
    TypeTreeGeneratorAPI is an explicit local opt-in and may still fail for a
    particular Unity version or original metadata build.
    """
    if native is None and metadata is None:
        return {'status':'NOT_CONFIGURED', 'managed_type_tree_evidence':'asset-native-only'}
    if native is None or metadata is None:
        raise EvidenceError('both --native and --metadata are required for managed type-tree recovery')
    native, metadata = Path(native), Path(metadata)
    if native.resolve() == metadata.resolve():
        raise EvidenceError('native and metadata inputs must be distinct')
    actual_native, actual_metadata = digest(native), digest(metadata)
    if actual_native != ORIGINAL_NATIVE_SHA256:
        raise EvidenceError('unexpected original native hash: '+actual_native)
    if actual_metadata != ORIGINAL_METADATA_SHA256:
        raise EvidenceError('unexpected original metadata hash: '+actual_metadata)
    try:
        from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
        generator = TypeTreeGenerator(ORIGINAL_UNITY_VERSION)
        generator.load_il2cpp(native.read_bytes(), metadata.read_bytes())
    except Exception as exc:
        raise EvidenceError('unable to load exact IL2CPP managed type tree: '+str(exc)) from exc
    env.typetree_generator = generator
    return {'status':'CONFIGURED_UNVERIFIED_DECODING',
            'unity_version':ORIGINAL_UNITY_VERSION,
            'native_sha256':actual_native, 'metadata_sha256':actual_metadata,
            'managed_type_tree_evidence':'original-native-and-metadata'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original_sharedassets3',type=Path)
    p.add_argument('--output',type=Path,help='new report path, never overwritten')
    p.add_argument('--native',type=Path,help='original libil2cpp.so for optional managed type tree recovery')
    p.add_argument('--metadata',type=Path,help='paired original global-metadata.dat for managed type trees')
    args=p.parse_args()
    if args.output and (args.output.exists() or args.output.resolve()==args.original_sharedassets3.resolve()):
        p.error('output must be new and distinct from original assets')
    try:
        asset_sha = verify_original_asset(args.original_sharedassets3)
    except (EvidenceError, OSError) as exc:
        p.error(str(exc))
    try:
        import UnityPy
    except ImportError:
        p.error('UnityPy is required only for this offline read-only object-graph inspection')
    try:
        env=UnityPy.load(str(args.original_sharedassets3))
        tree_setup=configure_original_il2cpp_generator(env, args.native, args.metadata)
        graph=ObjectGraph(env.objects)
        report=compare(graph)
        report['managed_type_tree_configuration']=tree_setup
        report['original_asset_file_sha256']=asset_sha
        data=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
        if args.output:
            with args.output.open('x',encoding='utf8') as f:
                f.write(data)
        else:
            print(data)
    except (EvidenceError,OSError,ValueError) as exc:
        p.error(str(exc))

if __name__=='__main__':
    main()

