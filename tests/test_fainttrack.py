import unittest
import numpy as np
from fainttrack import synthetic, normalize, stack, scan
class TestFaintTrack(unittest.TestCase):
    def test_motion_sign(self):
        cube,t,_,truth=synthetic(amplitude=12)
        a=normalize(cube)
        correct=stack(a,t,truth['vx'],truth['vy'])
        wrong=stack(a,t,-truth['vx'],-truth['vy'])
        x,y=truth['x'],truth['y']
        self.assertGreater(correct[y,x],wrong[y,x])
    def test_recovery(self):
        cube,t,_,truth=synthetic(amplitude=12)
        hits,_=scan(normalize(cube),t,3,1,5,limit=20)
        self.assertTrue(any(abs(x-truth['x'])<=1 and abs(y-truth['y'])<=1 and abs(vx-truth['vx'])<=1 and abs(vy-truth['vy'])<=1 for _,x,y,vx,vy in hits))
    def test_bad_noise(self):
        with self.assertRaises(ValueError): normalize(np.ones((4,20,20)))
if __name__=='__main__': unittest.main()
