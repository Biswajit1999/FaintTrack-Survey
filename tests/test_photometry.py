import unittest
import numpy as np
from photometry import gaussian_template, trajectory_flux, wilson_interval

class PhotometryTests(unittest.TestCase):
    def test_noiseless_track(self):
        t=np.arange(5,dtype=float)
        d=np.array([123*gaussian_template((48,48),20+i,22-.5*i,1.5)+3 for i in t])
        v=np.ones_like(d)*4
        out=trajectory_flux(d,v,t,20,22,1,-.5,backgrounds=3)
        self.assertAlmostEqual(out["flux"],123)
        self.assertEqual(out["valid_epochs"],5)
        self.assertGreater(out["formal_error"],0)
    def test_masked_epoch(self):
        t=np.arange(4.)
        d=np.array([gaussian_template((40,40),20+i,20,1.5)*20 for i in t])
        v=np.ones_like(d); v[1]=np.nan
        self.assertAlmostEqual(trajectory_flux(d,v,t,20,20,1,0)["flux"],20)
    def test_wilson(self):
        lo,hi=wilson_interval(0,20)
        self.assertAlmostEqual(lo,0); self.assertGreater(hi,0)
        lo,hi=wilson_interval(10,20)
        self.assertLess(lo,.5); self.assertGreater(hi,.5)
