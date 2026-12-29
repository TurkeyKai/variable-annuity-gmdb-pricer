"""CLI for Variable Annuity GMDB Rider Pricer."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import compare_gmdb_riders
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Variable Annuity GMDB (ROP & Ratchet) Stochastic Pricer")
    parser.add_argument("--paths", type=int, default=1000)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    results = compare_gmdb_riders(n_paths=args.paths)
    print(f"=== Variable Annuity GMDB Pricer ($100k, Age 60, 15Y, {args.paths} paths) ===")
    for r in results:
        print(f"  {r.rider_type:7s} | PV=${r.pv_benefit:7,.2f} | Fair Fee={r.fair_rider_fee_bps:5.1f} bps | CTE70=${r.cte70_capital:7,.0f} | CTE90=${r.cte90_capital:7,.0f}")
    if args.report is not None:
        generate_html_report(results, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
