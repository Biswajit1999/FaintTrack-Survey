import unittest
from independent_field_nights import calibration,FIELDS,METHODS
class ExternalFieldsTests(unittest.TestCase):
    def test_distinct_nights_and_fields(self):
        self.assertEqual(len({r[1] for r in FIELDS}),len(FIELDS))
        self.assertEqual(len({r[2] for r in FIELDS}),len(FIELDS))
        self.assertNotIn(535,[r[2] for r in FIELDS])
    def test_calibration_excludes_holdout(self):
        def row(s,v):return {'split':s,'status':'ACQUIRED','maxima':dict.fromkeys(METHODS,v)}
        c=calibration([row('cal',3),row('cal',5),row('test',99)])
        self.assertEqual(c['thresholds']['raw_full'],5)
        self.assertAlmostEqual(c['min_rank_p'],1/3)
        self.assertIsNone(calibration([row('cal',2),row('test',5)]))
