import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from reproduce_analysis import *
from prompts_and_schema import parse_json_response
class TestMetrics(unittest.TestCase):
    def test_tie_invariance(self):
        c=np.array([1,0,0,1]);s=np.ones(4)*.8
        a=calibration(c,s); b=calibration(c[::-1],s[::-1])
        self.assertEqual(a,b); self.assertAlmostEqual(a['AURAC'],.5); self.assertAlmostEqual(a['ECE'],.3)
    def test_f1(self):
        self.assertAlmostEqual(float(f1(np.array([1,1,0],bool),np.array([1,0,1],bool))),.5)
    def test_holm(self):
        np.testing.assert_allclose(holm([.01,.03,.02]),[.03,.04,.04])
    def test_parser(self):
        self.assertEqual(parse_json_response('{"verdict":"ABSTAIN","epistemic_reason":"MISSING","confidence":95,"cited_passage_ids":[],"rationale":"Insufficient."}')['confidence'],95)
        self.assertIsNone(parse_json_response('{"verdict":"ABSTAIN","confidence":950}'))
if __name__=='__main__':unittest.main()
