import unittest
from urllib.parse import urlparse,parse_qs
from ztf_archive import query_url,normalize,parse_metadata
class ArchiveTests(unittest.TestCase):
    def test_documented_path(self):
        row=dict(filefracday="20180411467847",field="535",filtercode="zr",ccdid="11",imgtypecode="o",qid="3",obsjd="2458219.967847",exptime="30",infobits="0")
        d=normalize(row)
        self.assertTrue(d["difference_url"].endswith("/2018/0411/467847/ztf_20180411467847_000535_zr_c11_o_q3_scimrefdiffimg.fits.fz"))
        self.assertAlmostEqual(d["mjd_mid"],2458219.967847-2400000.5+15/86400)
    def test_query(self):
        q=parse_qs(urlparse(query_url(255.5,12.2,2458630,2458660,"zr")).query)
        self.assertEqual(q["ct"],["csv"]); self.assertIn("infobits=0",q["WHERE"][0])
        with self.assertRaises(ValueError): query_url(0,0,1,100,"zr")
    def test_invalid_response(self):
        with self.assertRaises(ValueError): parse_metadata(b"<html>error</html>")
    def test_deduplicate(self):
        header="filefracday,field,filtercode,ccdid,imgtypecode,qid,obsjd,exptime,infobits\n"
        line="20180411467847,535,zr,11,o,3,2458219.967847,30,0\n"
        rows,rejected=parse_metadata((header+line+line+line.replace(",30,0",",30,1")).encode())
        self.assertEqual(len(rows),1); self.assertEqual(rejected,1)
