import unittest, json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).parent
OBS=ROOT/'captured_observation.json'
class InspectorTests(unittest.TestCase):
 def run_cli(self, fixture):
  p=subprocess.run([sys.executable,str(ROOT/'inspector.py'),'-'],input=json.dumps(fixture),text=True,capture_output=True)
  self.assertEqual(p.returncode,0,p.stderr)
  return json.loads(p.stdout)
 def fixture(self):
  return json.loads(OBS.read_text())
 def test_capture(self):
  r=self.run_cli(self.fixture())
  self.assertEqual(r['chain_identity']['expected_chain_id'],19480)
  self.assertEqual(r['chain_identity']['status'],'unverified')
  self.assertIsNone(r['chain_identity']['verified_chain_id'])
  self.assertEqual(r['rpc']['status'],'unavailable')
  self.assertEqual(r['explorer']['status'],'progressing')
  self.assertEqual(r['explorer']['height_delta'],2)
  self.assertEqual(r['finding'],'explorer_progress_observed_chain_identity_unverified')
 def test_mismatch(self):
  d=self.fixture();d['rpc']={'http_status':200,'chain_id':'0x1'}
  self.assertEqual(self.run_cli(d)['finding'],'chain_mismatch')
 def test_verified(self):
  d=self.fixture();d['rpc']={'http_status':200,'chain_id':'0x4c18'}
  self.assertEqual(self.run_cli(d)['chain_identity']['verified_chain_id'],19480)
  self.assertEqual(self.run_cli(d)['finding'],'chain_verified_explorer_progress_observed')
 def test_no_progress(self):
  d=self.fixture();d['explorer_samples'][1]['height']=224702
  self.assertEqual(self.run_cli(d)['explorer']['status'],'no_progress_observed')
 def test_regression(self):
  d=self.fixture();d['explorer_samples'][1]['height']=224701
  self.assertEqual(self.run_cli(d)['explorer']['status'],'height_regressed')
 def test_stale(self):
  d=self.fixture();d['evaluated_at']='2026-12-26T14:40:00+00:00'
  self.assertEqual(self.run_cli(d)['explorer']['status'],'stale_evidence')
 def test_bad_samples(self):
  d=self.fixture();d['explorer_samples'][1]['utc']=d['explorer_samples'][0]['utc']
  self.assertEqual(self.run_cli(d)['explorer']['status'],'invalid_evidence')
if __name__=='__main__': unittest.main()
