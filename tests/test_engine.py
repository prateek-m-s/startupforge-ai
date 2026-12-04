import unittest
from startupforge.engine import evaluate, unit_economics, validate, ANALYSIS
from startupforge.demo import DemoClient, demo_evaluation, SAMPLE_IDEA
from startupforge.export import markdown

class EngineTests(unittest.TestCase):
    def test_demo_and_revision(self):
        r = demo_evaluation()
        self.assertEqual(r['mode'], 'demo')
        self.assertEqual(r['revised_agents'], ['Finance'])
        self.assertEqual([x['verdict'] for x in r['reviews']], ['revise','accept'])
        self.assertEqual(r['score'], 68)
        self.assertEqual(len(r['analyses']), 4)
        self.assertIn('SYNTHETIC', markdown(r).upper())
    def test_unit_economics(self):
        self.assertEqual(unit_economics(1500,850,10000)['break_even_units_per_month'],16)
        self.assertIsNone(unit_economics(50,60,100)['break_even_units_per_month'])
        with self.assertRaises(ValueError): unit_economics(-1, 1, 1)
    def test_invalid_input(self):
        with self.assertRaises(ValueError): evaluate(DemoClient(), 'short')
        with self.assertRaises(ValueError): validate({'score': 101}, ANALYSIS)
    def test_revision_budget(self):
        class AlwaysRevise(DemoClient):
            def complete(self, role, context, schema):
                if 'verdict' in schema:
                    return {'verdict':'revise','critique':['Unresolved risk'], 'revise_agents':['Finance']}
                return super().complete(role, context, schema)
        r = evaluate(AlwaysRevise(), SAMPLE_IDEA)
        self.assertEqual(len(r['reviews']), 2)
        self.assertEqual(r['revised_agents'], ['Finance'])
        self.assertIn('Revision budget exhausted', markdown(r))
    def test_schema_repair(self):
        class RepairClient(DemoClient):
            def __init__(self): self.bad = False
            def complete(self, role, context, schema):
                if 'focus' in schema and not self.bad:
                    self.bad = True
                    return {}
                return super().complete(role, context, schema)
        self.assertEqual(evaluate(RepairClient(), SAMPLE_IDEA)['score'],68)
    def test_accept_no_revision(self):
        class AcceptClient(DemoClient):
            def complete(self, role, context, schema):
                if 'verdict' in schema:
                    return {'verdict':'accept','critique':['No material issue'], 'revise_agents':[]}
                return super().complete(role, context, schema)
        r = evaluate(AcceptClient(), SAMPLE_IDEA)
        self.assertEqual(len(r['reviews']),1)
        self.assertEqual(r['revised_agents'],[])

if __name__ == '__main__': unittest.main()
