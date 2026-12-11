import unittest
import numpy as np
from artifact_mask_benchmark import supports,templates,scan
class ArtifactMaskTests(unittest.TestCase):
    def test_mask_and_support(self):
        a=np.zeros((4,80,80));a[1,40,40]=-100
        base,safe=supports(a)
        self.assertTrue(base[40,40]);self.assertFalse(safe[40,40])
        self.assertLess(safe.sum(),base.sum())
        self.assertTrue(np.all(~safe|base))
    def test_static_projection(self):
        a=np.broadcast_to(np.random.default_rng(1).normal(size=(40,40)),(4,40,40)).copy()
        k,t=templates(np.arange(4.));base,safe=supports(a)
        s=scan(a,k,t,{'projected_masked':safe})
        self.assertAlmostEqual(s['projected_masked'][0],0,places=10)
