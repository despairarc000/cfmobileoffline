"""Pure fixture checks for the read-only verifier; no original game files."""
import unittest
from audit_respawn_unwind import find_entry,prel31,geometry,phdr_predicates,PT_PHDR,PT_LOAD
class Checks(unittest.TestCase):
    def test_lookup_boundary(self):
        starts=[100,200,300]
        self.assertEqual([find_entry(starts,x) for x in (99,100,199,200,300,301,0xffffffff)],[None,0,0,1,2,2,2])
    def test_duplicate_exact(self):
        self.assertEqual(find_entry([100,100,200],100),1)
        self.assertEqual(find_entry([100,200,200,400],200),2)
    def test_prel31_edges(self):
        for w,expected in ((0,0),(1,1),(0x3fffffff,0x3fffffff),(0x40000000,-0x40000000),(0x7fffffff,-1)):
            self.assertEqual(prel31(w),expected)
        with self.assertRaises(ValueError):prel31(0x80000000)
    def test_new_phdr_not_file_backed(self):
        ph=((PT_PHDR,0x3000,0x5000,0x5000,64,64,4,4),(PT_LOAD,0x3000,0x5000,0x5000,4096,4096,5,4096))
        self.assertTrue(phdr_predicates(ph,0x3000,0x4000)["mapped_phdr_file_backed"])
        bad=(ph[0],(PT_LOAD,0x3000,0x5000,0x5000,32,4096,5,4096))
        self.assertFalse(phdr_predicates(bad,0x3000,0x4000)["mapped_phdr_file_backed"])
        self.assertFalse(phdr_predicates(ph,0x3004,0x4000)["mapped_phdr_file_backed"])
    def test_page_geometry_separate(self):
        ph=((PT_LOAD,0,0,0,4096,4096,5,4096),(PT_LOAD,4096,8192,8192,4096,4096,6,4096))
        self.assertTrue(all(geometry(ph,8192,4096).values()))
        g=geometry(ph,8192,16384)
        self.assertFalse(g["congruence"]);self.assertFalse(g["align_at_least_page"]);self.assertFalse(g["disjoint_rounded_loads"])
if __name__=="__main__":unittest.main()
