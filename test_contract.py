import unittest
from contract_check import compare, html_report, matches, normalize

def row(**kw):
    d=dict(id="demo/model", context_length=64000, input_modalities=["text"],
           output_modalities=["text"], supported_features=["structured_outputs"],
           pricing={"prompt":0.2,"completion":0.4})
    return d | kw

class ContractTests(unittest.TestCase):
    def test_bad_rows_duplicate(self):
        _, errors=normalize({"data":[row(),row(),None]})
        self.assertEqual(len(errors),2)
    def test_empty_catalog(self):
        with self.assertRaises(ValueError): normalize({"data":[]})
    def test_bool_context_is_invalid(self):
        _, errors=normalize({"data":[row(context_length=True)]})
        self.assertEqual(len(errors),1)
    def test_negative_price(self):
        m, errors=normalize({"data":[row(pricing={"prompt":-1,"completion":0.1})]})
        self.assertTrue(errors)
        self.assertFalse(matches(m,{}))
    def test_exact_decimal_budget(self):
        m, _=normalize({"data":[row()]})
        self.assertEqual(len(matches(m,{"input_tokens":4000,"output_tokens":1000,"max_usd":0.0012})),1)
        self.assertEqual(len(matches(m,{"input_tokens":4000,"output_tokens":1000,"max_usd":0.00119})),0)
    def test_policy_features(self):
        m,_=normalize({"data":[row()]})
        self.assertFalse(matches(m,{"features":["vision"]}))
    def test_diff_capabilities_and_removals(self):
        prev,_=normalize({"data":[row(),row(id="gone")]})
        curr,_=normalize({"data":[row(supported_features=[]),row(id="new")]})
        d=compare(prev,curr)
        self.assertEqual(d["removed"],["gone"])
        self.assertEqual(d["added"],["new"])
        self.assertIn("supported_features",d["changed"]["demo/model"])
    def test_html_safe(self):
        self.assertNotIn("<script>",html_report({"pass":True,"source":"<script>","time_utc":"","model_count":0,"matches":[]}))

if __name__ == "__main__":
    unittest.main()
