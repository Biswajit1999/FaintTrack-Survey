import unittest
import numpy as np
from real_image_pilot import select_windows, inject, read_cutout
from astropy.io import fits
from astropy.wcs import WCS
import io
class RealPilotTests(unittest.TestCase):
    def test_window(self):
        rows=[dict(field=1,ccdid=2,qid=3,filter="zr",product_id=str(i),mjd_mid=60000+i*.1) for i in range(5)]
        self.assertEqual(len(select_windows(rows)),2)
        self.assertEqual(select_windows(rows,max_span=.15),[])
    def test_injection_endpoints(self):
        cube=np.zeros((4,40,40)); t=np.arange(4.)
        z=inject(cube,t,(15,20,4,-2),3)
        self.assertEqual(np.unravel_index(np.argmax(z[0]),z[0].shape),(20,15))
        self.assertEqual(np.unravel_index(np.argmax(z[-1]),z[-1].shape),(18,19))
        self.assertAlmostEqual(float(z[-1].max()),3)
    def test_cutout(self):
        w=WCS(naxis=2); w.wcs.crpix=[32,32]; w.wcs.cdelt=[-1/3600,1/3600]
        w.wcs.crval=[120,10]; w.wcs.ctype=["RA---TAN","DEC--TAN"]
        b=io.BytesIO(); fits.PrimaryHDU(np.ones((64,64)),w.to_header()).writeto(b)
        a,w2=read_cutout(b.getvalue()); self.assertEqual(a.shape,(64,64)); self.assertTrue(w2.has_celestial)
