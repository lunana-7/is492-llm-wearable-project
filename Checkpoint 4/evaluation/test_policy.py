import unittest
import numpy as np
from policy import Variant,first_confirmation,identity_scores,normalize

class PolicyTests(unittest.TestCase):
    def test_normalization(self):
        np.testing.assert_allclose(normalize([[3,4]]),[[.6,.8]])
    def test_zero_rejected(self):
        with self.assertRaises(ValueError):normalize([[0,0]])
    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):normalize([[float('nan'),1]])
    def test_max_over_templates(self):
        scores=identity_scores(np.array([[1,0]]),np.array([[1,0],[.8,.6],[0,1]]),np.array([0,0,1]),2)
        np.testing.assert_allclose(scores,[[1,0]])
    def test_threshold_inclusive(self):
        self.assertEqual(first_confirmation([[.6,.2]],[True],Variant('one',streak=1)),(0,0))
    def test_abstention(self):
        self.assertEqual(first_confirmation([[.59,.1]]*4,[True]*4,Variant('two')),(None,None))
    def test_two_frame_confirmation(self):
        self.assertEqual(first_confirmation([[.8,.2]]*2,[True]*2,Variant('two')),(0,1))
    def test_identity_switch_resets(self):
        self.assertEqual(first_confirmation([[.8,.2],[.1,.9],[.1,.9]],[True]*3,Variant('two')),(1,2))
    def test_invalid_frame_resets(self):
        self.assertEqual(first_confirmation([[.8,.1]]*3,[True,False,True],Variant('strict')),(None,None))
    def test_source_gap_counterexample(self):
        self.assertEqual(first_confirmation([[.8,.1]]*3,[True,False,True],Variant('source',reset_invalid=False)),(0,2))
    def test_below_threshold_resets(self):
        self.assertEqual(first_confirmation([[.8,.1],[.3,.1],[.8,.1]],[True]*3,Variant('two')),(None,None))
    def test_margin_rejection(self):
        self.assertEqual(first_confirmation([[.8,.76]]*3,[True]*3,Variant('margin',margin=.08)),(None,None))

if __name__=='__main__':unittest.main(verbosity=2)
