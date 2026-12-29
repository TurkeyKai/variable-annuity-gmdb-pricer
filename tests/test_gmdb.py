"""Unit tests for va_gmdb."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from va_gmdb import VariableAnnuitySpec, compare_gmdb_riders, generate_html_report, price_gmdb_rider


class TestVAGMDB(unittest.TestCase):
    def test_ratchet_gmdb_strictly_more_expensive_than_rop(self) -> None:
        rop, ratchet = compare_gmdb_riders(n_paths=800, seed=42)
        self.assertGreater(ratchet.pv_benefit, rop.pv_benefit)
        self.assertGreater(ratchet.fair_rider_fee_bps, rop.fair_rider_fee_bps)

    def test_cte90_exceeds_cte70_exceeds_mean_pv(self) -> None:
        res = price_gmdb_rider(VariableAnnuitySpec(rider_type="RATCHET"), n_paths=600, seed=7)
        self.assertGreaterEqual(res.cte90_capital, res.cte70_capital)
        self.assertGreaterEqual(res.cte70_capital, res.pv_benefit)

    def test_higher_equity_volatility_increases_gmdb_put_option_value(self) -> None:
        low_v = price_gmdb_rider(VariableAnnuitySpec(equity_vol=0.10), n_paths=600, seed=11)
        high_v = price_gmdb_rider(VariableAnnuitySpec(equity_vol=0.30), n_paths=600, seed=11)
        self.assertGreater(high_v.pv_benefit, low_v.pv_benefit)

    def test_older_issue_age_increases_death_benefit_pv(self) -> None:
        young = price_gmdb_rider(VariableAnnuitySpec(issue_age=45), n_paths=500, seed=9)
        old = price_gmdb_rider(VariableAnnuitySpec(issue_age=70), n_paths=500, seed=9)
        self.assertGreater(old.pv_benefit, young.pv_benefit)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            price_gmdb_rider(VariableAnnuitySpec(rider_type="UNKNOWN"))
        with self.assertRaises(ValueError):
            price_gmdb_rider(VariableAnnuitySpec(initial_premium=-10.0))

    def test_warm_svg_html_report_generation(self) -> None:
        results = compare_gmdb_riders(n_paths=300, seed=5)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "gmdb.html"
            doc = generate_html_report(results, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Variable Annuity GMDB", doc)


if __name__ == "__main__":
    unittest.main()
