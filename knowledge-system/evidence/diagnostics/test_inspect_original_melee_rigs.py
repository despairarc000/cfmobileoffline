import copy
import unittest
from types import SimpleNamespace
from inspect_original_melee_rigs import ObjectGraph, EvidenceError, compare, ptr_id

class FakeReader:
    def __init__(self, path_id, kind, fields):
        self.path_id=path_id
        self.type=SimpleNamespace(name=kind)
        self.fields=fields
    def read_typetree(self):
        return copy.deepcopy(self.fields)

def p(x):return {'m_FileID':0,'m_PathID':x}
def create_graph(melee_avatar=10, extra_melee_bone=None):
    objects=[]
    def add(id,type,fields):objects.append(FakeReader(id,type,fields))
    for root, pid, animator, avatar in [(10463,100,200,10),(24789,300,400,melee_avatar),(25852,500,None,None)]:
        c=[{'component':p(pid)}]
        if animator:
            c.append({'component':p(animator)})
            c.append({'component':p(54961 if root == 10463 else 54597)})
        add(root,'GameObject',{'m_Name':'屠龙' if root==25852 else '樱-GR','m_Component':c})
        child=pid+1
        add(pid,'Transform',{'m_GameObject':p(root),'m_Children':[p(child)] if animator else [],
                            'm_LocalPosition':{'x':0,'y':0,'z':0},'m_LocalScale':{'x':1,'y':1,'z':1}})
        if animator:
            c2=[{'component':p(pid+1)},{'component':p(pid+1000)}]
            add(root+1,'GameObject',{'m_Name':'RightHand','m_Component':c2})
            add(pid+1,'Transform',{'m_GameObject':p(root+1),'m_Children':[],'m_LocalPosition':{'x':1,'y':2,'z':3}})
            add(pid+1000,'SkinnedMeshRenderer',{'m_RootBone':p(pid+1),'m_Bones':[p(pid+1)],'m_Mesh':p(1100)})
            add(animator,'Animator',{'m_Controller':p(7434),'m_Avatar':p(avatar),'m_ApplyRootMotion':False})
            mono_id=54961 if root == 10463 else 54597
            mount=p(root+1 if root == 10463 else pid+1)
            add(mono_id,'MonoBehaviour',{'m_GameObject':p(root),'shou':mount})
    return ObjectGraph(objects)

class TestOriginalObjectGraph(unittest.TestCase):
    def test_strict_local_pointer(self):
        self.assertEqual(ptr_id(p(123)),123)
        self.assertEqual(ptr_id({'component':p(11)}),11)
        self.assertIsNone(ptr_id({'m_FileID':1,'m_PathID':11}))
        self.assertIsNone(ptr_id({'m_FileID':0,'m_PathID':0}))
    def test_full_static_report_still_refuses_compatibility_claim(self):
        result=compare(create_graph())
        self.assertTrue(result['comparison']['identical_named_transform_paths'])
        self.assertTrue(result['comparison']['same_avatar_local_path_id'])
        self.assertEqual(result['comparison']['team_animator_controller_id'],7434)
        self.assertEqual(result['knife']['name'],'屠龙')
        self.assertEqual(len(result['team']['skinned_mesh_renderers']),1)
        self.assertEqual(result['status'],'STATIC_COMPARISON_ONLY_NO_EQUIP_APPROVAL')
        self.assertEqual(result['comparison']['GRais_shou_pointer_correspondence'],'LOCAL_SHOU_POINTER_RESOLVED')
        self.assertTrue(result['team_weapon_hand']['inside_character_hierarchy'])
        self.assertTrue(result['melee_weapon_hand']['inside_character_hierarchy'])
        self.assertEqual(result['team_weapon_hand']['mount_field_kind'],'GameObject')
        self.assertEqual(result['melee_weapon_hand']['mount_field_kind'],'Transform')
        self.assertEqual(result['team']['skinned_mesh_renderers'][0]['ordered_bone_paths'],['/樱-GR/RightHand'])
    def test_distinct_avatar_detected_without_inventing_failure_or_success(self):
        result=compare(create_graph(melee_avatar=999))
        self.assertFalse(result['comparison']['same_avatar_local_path_id'])
        self.assertEqual(result['status'],'STATIC_COMPARISON_ONLY_NO_EQUIP_APPROVAL')
    def test_team_animator_catalog_identity_must_match(self):
        g=create_graph()
        g.index[200].fields['m_Controller']=p(8888)
        with self.assertRaisesRegex(EvidenceError,'contradicts original catalog 7434'):
            compare(g)
    def test_missing_component_ref_fails_closed(self):
        g=create_graph()
        g.index.pop(200)
        with self.assertRaisesRegex(EvidenceError,'missing component 200'):
            compare(g)
    def test_character_name_mismatch_fails_closed(self):
        g=create_graph()
        g.index[24789].fields['m_Name']='DifferentCharacter'
        with self.assertRaisesRegex(EvidenceError,'serialized name'):
            compare(g)
    def test_missing_transform_fails_closed(self):
        g=create_graph()
        g.index[10463].fields['m_Component']=[]
        with self.assertRaisesRegex(EvidenceError,'expected single Transform'):
            compare(g)
    def test_cycles_in_hierarchy_refused(self):
        g=create_graph()
        g.index[101].fields['m_Children']=[p(100)]
        with self.assertRaisesRegex(EvidenceError,'repeated Transform'):
            compare(g)
    def test_unavailable_external_transform_children_fail_closed(self):
        g=create_graph()
        g.index[100].fields['m_Children']=[{'m_FileID':2,'m_PathID':555}]
        with self.assertRaisesRegex(EvidenceError,'unresolved child PPtr'):
            compare(g)
    def test_different_parent_reference_is_rejected(self):
        g=create_graph()
        g.index[101].fields['m_Father']=p(333)
        with self.assertRaisesRegex(EvidenceError,'parent ref differs'):
            compare(g)
    def test_unreadable_script_component_does_not_block_native_animator(self):
        g=create_graph()
        class Unreadable(FakeReader):
            def read_typetree(self):raise ValueError('IL2CPP script type tree unavailable')
        g.index[99999]=Unreadable(99999,'MonoBehaviour',{})
        g.index[10463].fields['m_Component'].append({'component':p(99999)})
        self.assertEqual(compare(g)['status'],'STATIC_COMPARISON_ONLY_NO_EQUIP_APPROVAL')
    def test_duplicate_sibling_names_refused(self):
        g=create_graph()
        g.index[102]=FakeReader(102,'Transform',{'m_GameObject':p(10465),'m_Children':[]})
        g.index[10465]=FakeReader(10465,'GameObject',{'m_Name':'RightHand','m_Component':[{'component':p(102)}]})
        g.index[100].fields['m_Children'].append(p(102))
        with self.assertRaisesRegex(EvidenceError,'duplicate named Transform path'):
            compare(g)
    def test_mismatched_controller_owner_rejected(self):
        g=create_graph()
        g.index[54961].fields['m_GameObject']=p(24789)
        with self.assertRaisesRegex(EvidenceError,'attached to 24789'):
            compare(g)
    def test_wrong_shou_reference_type_rejected(self):
        g=create_graph()
        g.index[54597].fields['shou']=p(24790)
        with self.assertRaisesRegex(EvidenceError,'is GameObject'):
            compare(g)
    def test_unavailable_script_type_tree_does_not_fabricate_mount(self):
        g=create_graph()
        class Unreadable(FakeReader):
            def read_typetree(self):raise ValueError('no managed fields')
        g.index[54961]=Unreadable(54961,'MonoBehaviour',{})
        result=compare(g)
        self.assertEqual(result['team_weapon_hand']['status'],'MANAGED_TYPE_TREE_UNAVAILABLE')
        self.assertIsNone(result['team_weapon_hand'].get('mount_object_id'))
    def test_unresolved_shou_reported_not_as_compatibility(self):
        g=create_graph()
        g.index[54597].fields['shou']={'m_FileID':1,'m_PathID':19}
        result=compare(g)
        self.assertEqual(result['melee_weapon_hand']['status'],'SHOU_POINTER_NULL_OR_EXTERNAL')
        self.assertEqual(result['status'],'STATIC_COMPARISON_ONLY_NO_EQUIP_APPROVAL')
    def test_missing_expected_script_component_refused(self):
        g=create_graph()
        g.index.pop(54597)
        with self.assertRaisesRegex(EvidenceError,'missing component 54597'):
            compare(g)
    def test_repeated_path_id_rejected(self):
        x=FakeReader(10,'GameObject',{})
        with self.assertRaisesRegex(EvidenceError,'duplicate path ID'):
            ObjectGraph([x,x])

if __name__=='__main__':unittest.main()
