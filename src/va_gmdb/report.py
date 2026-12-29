"""Warm editorial HTML + SVG report for Variable Annuity GMDB Rider Pricer."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence

from .engine import GMDBResult


def _bars_svg(results: Sequence[GMDBResult]) -> str:
    w, h = 720, 44 + len(results) * 52
    max_v = max((r.cte90_capital for r in results), default=1000.0) or 1.0
    bars = []
    for idx, r in enumerate(results):
        y = 20 + idx * 52
        bw_pv = (r.pv_benefit / max_v) * 410
        bw_cte = (r.cte90_capital / max_v) * 410
        bars.append(
            f'<text x="16" y="{y + 20}" font-size="13" fill="#3d2b1f" font-weight="700">{r.rider_type} GMDB</text>'
            f'<rect x="145" y="{y + 2}" width="{max(8.0, bw_cte):.1f}" height="16" rx="5" fill="#fed7aa"/>'
            f'<rect x="145" y="{y + 20}" width="{max(8.0, bw_pv):.1f}" height="16" rx="5" fill="#c2410c"/>'
            f'<text x="{153 + max(8.0, bw_cte):.1f}" y="{y + 15}" font-size="11" fill="#7c2d12">CTE90=${r.cte90_capital:,.0f} | PV=${r.pv_benefit:,.0f} ({r.fair_rider_fee_bps:.1f} bps)</text>'
        )
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg"><rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>{"".join(bars)}</svg>'


def generate_html_report(results: Sequence[GMDBResult], output_path: Optional[Path] = None) -> str:
    rows = "".join(
        f"<tr><td><strong>{r.rider_type}</strong></td><td>${r.pv_benefit:,.2f}</td><td><strong>{r.fair_rider_fee_bps:.1f} bps/yr</strong></td>"
        f"<td>${r.cte70_capital:,.0f}</td><td>${r.cte90_capital:,.0f}</td><td>{r.in_the_money_prob*100:.1f}%</td></tr>"
        for r in results
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Variable Annuity GMDB Valuation Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
table{{width:100%;border-collapse:collapse;margin-top:12px;}} th,td{{padding:9px 12px;border-bottom:1px solid #f3e2cf;text-align:left;}} th{{background:#fff4e6;color:#7c2d12;}}
</style></head><body><div class="wrap">
<h1>Variable Annuity GMDB Rider Valuation &amp; CTE Capital Report</h1>
<p>Risk-Neutral Monte Carlo Comparison: Return-of-Premium (ROP) vs Annual High-Water Mark Ratchet ($100,000 Initial Premium, Age 60, 15Y)</p>
<h2>Expected PV vs CTE90 Tail Capital</h2>
{_bars_svg(results)}
<table><thead><tr><th>Rider Design</th><th>Expected PV</th><th>Fair Rider Fee</th><th>CTE70 Capital</th><th>CTE90 Capital</th><th>ITM Path Prob</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
