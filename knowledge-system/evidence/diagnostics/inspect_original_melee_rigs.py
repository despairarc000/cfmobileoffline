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
        for node in bones['nodes']:
            _, parts = self.go_components(node['game_object_id'])
            for item in parts:
                if item['type']!='SkinnedMeshRenderer':
                    continue
                f=item['fields']
                renderers.append({'component_id':item['id'], 'at_path':node['path'],
                                  'root_bone_transform_id':ptr_id(f.get('m_RootBone')),
                                  'bone_transform_ids':[ptr_id(v) for v in f.get('m_Bones',[])],
                                  'mesh_id':ptr_id(f.get('m_Mesh'))})
        return {'game_object_id':go_id, 'name':go['fields'].get('m_Name'),
                'animator':{'id':a['id'], 'controller':ctrl, 'avatar':avatar,
                            'apply_root_motion':a['fields'].get('m_ApplyRootMotion')},
                'hierarchy':bones, 'skinned_mesh_renderers':renderers}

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
                          'GRais_shou_pointer_correspondence':'UNVERIFIED',
                          'actual_knife_while_roaming':'UNTESTED'},
            'status':'STATIC_COMPARISON_ONLY_NO_EQUIP_APPROVAL'}

def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for data in iter(lambda:f.read(2*1024*1024), b''):
            h.update(data)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original_sharedassets3',type=Path)
    p.add_argument('--output',type=Path,help='new report path, never overwritten')
    args=p.parse_args()
    if args.output and (args.output.exists() or args.output.resolve()==args.original_sharedassets3.resolve()):
        p.error('output must be new and distinct from original assets')
    try:
        import UnityPy
    except ImportError:
        p.error('UnityPy is required only for this offline read-only object-graph inspection')
    try:
        env=UnityPy.load(str(args.original_sharedassets3))
        graph=ObjectGraph(env.objects)
        report=compare(graph)
        report['original_asset_file_sha256']=digest(args.original_sharedassets3)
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
