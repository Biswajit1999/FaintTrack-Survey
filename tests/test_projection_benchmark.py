import unittest
import numpy as np
from projection_benchmark import templates,scan
class ProjectionTests(unittest.TestCase):
    def test_template_norm(self):
        k,tracks=templates(np.arange(4.))
        self.assertEqual(len(tracks),48)
        self.assertTrue(all(0<t[4]<=t[3] for t in tracks))
    def test_constant_nuisance(self):
        rng=np.random.default_rng(1)
        a=np.broadcast_to(rng.normal(size=(40,40)),(4,40,40)).copy()
        valid=np.zeros((40,40),bool); valid[11:-11,11:-11]=True
        k,t=templates(np.arange(4.))
        self.assertAlmostEqual(scan(a,k,t,valid)[1][0],0.,places=10)
    def test_direct_dot(self):
        rng=np.random.default_rng(7); a=rng.normal(size=(4,40,40))
        valid=np.zeros((40,40),bool);valid[20,20]=True
        k,t=templates(np.arange(4.));tr=t[3]; p=np.zeros((4,23,23))
        for j,(y,x) in enumerate(tr[2]):p[j,6+y:17+y,6+x:17+x]=k
        q=p-p.mean(axis=0);r=scan(a,k,[tr],valid)
        self.assertAlmostEqual(r[0][0],float(np.sum(p*a[:,9:32,9:32])/np.linalg.norm(p)),places=10)
        self.assertAlmostEqual(r[1][0],float(np.sum(q*a[:,9:32,9:32])/np.linalg.norm(q)),places=10)
