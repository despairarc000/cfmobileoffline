"""Synthetic compact recipe and range boundary tests. No original files."""
import unittest
import compare_respawn_unwind_alternatives as a
class Checks(unittest.TestCase):
    def test_range_splits_and_gap(self):
        by,r,m=a.group_state({(4,0),(8,16),(12,16),(24,0)})
        self.assertEqual(r,[(4,8,0),(8,16,16),(24,28,0)])
        self.assertEqual(m,[(4,0),(8,16),(16,None),(24,0),(28,None)])
    def test_ambiguous_stack_at_pc_rejected(self):
        with self.assertRaises(ValueError):a.group_state({(4,0),(4,16)})
    def test_compact_sp_lr(self):
        base=list(range(16));base[13]=0x1000;base[14]=0x2000
        for recipe,increment in ((a.LEAF,0),(a.SAVE16,16)):
            r=a.synthetic_step(recipe,base)
            self.assertEqual((r[13],r[15],r[4:12]),(base[13]+increment,base[14],base[4:12]))
    def test_signed_relocation_limits(self):
        for d in (-(1<<30),-1,0,1,(1<<30)-1):
            self.assertEqual(a.pre.prel31(a.encode_prel31(d+0x10000,0x10000)),d)
        for d in (-(1<<30)-1,1<<30):
            with self.assertRaises(ValueError):a.encode_prel31(d+0x10000,0x10000)
if __name__=="__main__":unittest.main()
