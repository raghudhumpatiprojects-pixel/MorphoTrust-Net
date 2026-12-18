import unittest
from scripts.check_aggregates import confusion_metrics, run
from scripts.verify_release import verify
class TestRelease(unittest.TestCase):
    def test_release(self):
        self.assertGreater(verify(), 50)
    def test_aggregate_integrity(self):
        self.assertGreaterEqual(len(run()),6)
    def test_perfect_fixture(self):
        self.assertEqual(confusion_metrics(8,0,0,12)['macro_f1'],1)
    def test_empty_fixture(self):
        with self.assertRaises(ValueError):confusion_metrics(0,0,0,0)
    def test_binary_majority_fixture(self):
        self.assertAlmostEqual(confusion_metrics(0,4,0,6)['macro_f1'],0.375)
if __name__=='__main__':unittest.main()
