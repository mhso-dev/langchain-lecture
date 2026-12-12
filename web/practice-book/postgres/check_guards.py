"""Offline guard checks; these do not count as live API evidence."""
import json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from model_review import ROOT, load_key_only, require_api_key, compare_claims

class Guards(unittest.TestCase):
    def test_loads_only_one_key_without_sourcing_commands(self):
        with tempfile.TemporaryDirectory(dir=ROOT,prefix='.guard-') as directory:
            path=Path(directory)/'fixture.txt'
            path.write_text('DATABASE_URL=do-not-load\nOTHER_TOKEN=do-not-load\nOPENAI_API_KEY="dummy-test-only"\n')
            with patch.dict(os.environ,{},clear=True):
                load_key_only(path)
                self.assertEqual(dict(os.environ),{'OPENAI_API_KEY':'dummy-test-only'})
            path.write_text('OPENAI_API_KEY=first\nOPENAI_API_KEY=second\n')
            with self.assertRaisesRegex(RuntimeError,'key_configuration'):load_key_only(path)

    def test_missing_key_has_no_fallback(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaisesRegex(RuntimeError,'missing_api_key'):require_api_key(interactive=False)

    def test_unknown_evidence_is_not_a_pass(self):
        review={'analysis':{'claims':[{'evidence_key':'$.invented','observed_value':'1','interpretation':'unsupported'}]}}
        result=compare_claims({'count':1},review)
        self.assertFalse(result[0]['value_matches'])

    def test_string_representation_is_not_numeric_equality(self):
        review={'analysis':{'claims':[{'evidence_key':'$.amount','observed_value':'42','interpretation':'money'}]}}
        self.assertFalse(compare_claims({'amount':'42'},review)[0]['value_matches'])
        self.assertTrue(compare_claims({'amount':42},review)[0]['value_matches'])

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Guards)
    result=unittest.TextTestRunner().run(suite)
    (ROOT/'evidence/guard-verification.json').write_text(json.dumps({'offline_tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'live_api_evidence':False},indent=2)+'\n')
    raise SystemExit(not result.wasSuccessful())
