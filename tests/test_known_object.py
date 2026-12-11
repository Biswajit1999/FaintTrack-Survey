import unittest
import numpy as np
from known_object import score_image,product
class KnownObjectTests(unittest.TestCase):
    def test_target_score(self):
        y,x=np.indices((72,72)); rng=np.random.default_rng(7)
        a=rng.normal(size=x.shape)+9*np.exp(-((x-36)**2+(y-36)**2)/(2*1.2**2))
        target,controls,_=score_image(a,36,36)
        self.assertGreater(target["score"],5); self.assertLessEqual(target["offset_px"],2)
        self.assertEqual(len(controls),8)
        self.assertGreater(target["score"],max(c["score"] for c in controls))
    def test_path(self):
        row=dict(filefracday="20180411467847",field=535,ccdid=11,qid=3,filtercode="zr",imgtypecode="o")
        pid,url=product(row)
        self.assertEqual(pid,"ztf_20180411467847_000535_zr_c11_o_q3")
        self.assertTrue(url.endswith(pid+"_scimrefdiffimg.fits.fz"))
