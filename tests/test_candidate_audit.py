import unittest
from candidate_audit import edge_distance
class CandidateAuditTests(unittest.TestCase):
    def test_edge(self):
        self.assertAlmostEqual(edge_distance(4,4,0,2,[0,1],(100,99)),4)
    def test_moving_out(self):
        self.assertAlmostEqual(edge_distance(20,20,-22,0,[0,1],(100,99)),-2)
    def test_invalid_time(self):
        with self.assertRaises(ValueError): edge_distance(4,4,0,2,[0,0],(100,99))
