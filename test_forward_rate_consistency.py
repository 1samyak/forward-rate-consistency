import unittest
from forward_rate_consistency import run


class TestTool(unittest.TestCase):
    def base(self,**extra):
        d=dict(nodes=[dict(years=0,discount_factor=1),dict(years=1,discount_factor=.95),dict(years=3,discount_factor=.85)]);d.update(extra);return d
    def test_continuous(self):
        import math
        r=run(self.base());self.assertAlmostEqual(r['intervals'][1]['implied_quote'],math.log(.95/.85)/2)
    def test_simple(self):
        r=run(self.base(quote_convention='simple'));self.assertAlmostEqual(r['intervals'][1]['implied_quote'],(.95/.85-1)/2)
    def test_effective(self):
        r=run(self.base(quote_convention='annual-effective'));self.assertAlmostEqual(r['intervals'][1]['implied_quote'],(.95/.85)**.5-1)
    def test_reconstruction(self):
        for c in ('continuous','simple','annual-effective'):
            r=run(self.base(quote_convention=c));self.assertAlmostEqual(r['intervals'][1]['reconstructed_discount_factor'],.85)
    def test_negative_rates(self):
        r=run(self.base(nodes=[dict(years=0,discount_factor=1),dict(years=1,discount_factor=1.01)]));self.assertLess(r['intervals'][0]['implied_quote'],0)
    def test_invalid_nodes(self):
        with self.assertRaises(ValueError):run(self.base(nodes=[dict(years=0,discount_factor=.9),dict(years=1,discount_factor=.8)]))
    def test_quote_errors(self):
        r=run(self.base(observed_forward_rates=[.05,.05],quote_tolerance_bp=1));self.assertEqual(r['mismatch_intervals'],[0,1])
    def test_invalid_count(self):
        with self.assertRaises(ValueError):run(self.base(observed_forward_rates=[.05]))


if __name__ == "__main__":
    unittest.main()
