"""Zero-dependency Monte Carlo Variable Annuity GMDB (ROP & Annual Ratchet) Pricer & CTE Capital."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class VariableAnnuitySpec:
    initial_premium: float = 100_000.0
    issue_age: int = 60
    maturity_years: int = 15
    risk_free_rate: float = 0.04
    equity_vol: float = 0.18
    mer_fee: float = 0.012  # annual fund management fee
    rider_type: str = "ROP"  # "ROP" (Return of Premium) or "RATCHET" (Annual High-Water Mark)


@dataclass(frozen=True)
class GMDBResult:
    rider_type: str
    n_paths: int
    pv_benefit: float
    fair_rider_fee_bps: float
    cte70_capital: float
    cte90_capital: float
    in_the_money_prob: float


def _qx_gompertz(age: int) -> float:
    """Illustrative Canadian/US annuitant 1-year mortality rate q_x."""
    mu = 0.0005 + 0.000045 * (1.092 ** max(0, age - 20))
    return min(1.0, 1.0 - math.exp(-mu))


def price_gmdb_rider(spec: VariableAnnuitySpec, n_paths: int = 1000, seed: int = 42) -> GMDBResult:
    """Risk-neutral Monte Carlo valuation of a Variable Annuity GMDB rider + CTE70/CTE90 reserves."""
    if spec.initial_premium <= 0.0 or spec.maturity_years <= 0:
        raise ValueError("initial_premium and maturity_years must be positive")
    if spec.rider_type not in ("ROP", "RATCHET"):
        raise ValueError("rider_type must be 'ROP' or 'RATCHET'")

    rng = random.Random(seed)
    pvs: List[float] = []
    pv_fund_sum = 0.0
    itm_hits = 0

    for _ in range(n_paths):
        fund = spec.initial_premium
        guarantee = spec.initial_premium
        surv = 1.0
        path_pv = 0.0
        path_fund_pv = 0.0
        had_itm = False

        for yr in range(1, spec.maturity_years + 1):
            z = rng.gauss(0.0, 1.0)
            drift = (spec.risk_free_rate - spec.mer_fee) - 0.5 * (spec.equity_vol ** 2)
            fund *= math.exp(drift + spec.equity_vol * z)
            if spec.rider_type == "RATCHET" and fund > guarantee:
                guarantee = fund
            qx = _qx_gompertz(spec.issue_age + yr - 1)
            death_prob = surv * qx
            df = math.exp(-spec.risk_free_rate * yr)
            payoff = max(0.0, guarantee - fund)
            if payoff > 0.0:
                had_itm = True
            path_pv += death_prob * payoff * df
            path_fund_pv += surv * fund * df
            surv *= 1.0 - qx

        pvs.append(path_pv)
        pv_fund_sum += path_fund_pv
        if had_itm:
            itm_hits += 1

    pvs.sort()
    mean_pv = sum(pvs) / n_paths
    mean_fund_pv = pv_fund_sum / n_paths
    fair_fee_bps = (mean_pv / max(mean_fund_pv, 1e-6)) * 10000.0

    idx70 = int(0.70 * n_paths)
    idx90 = int(0.90 * n_paths)
    cte70 = sum(pvs[idx70:]) / max(1, n_paths - idx70)
    cte90 = sum(pvs[idx90:]) / max(1, n_paths - idx90)

    return GMDBResult(
        rider_type=spec.rider_type,
        n_paths=n_paths,
        pv_benefit=mean_pv,
        fair_rider_fee_bps=fair_fee_bps,
        cte70_capital=cte70,
        cte90_capital=cte90,
        in_the_money_prob=itm_hits / n_paths,
    )


def compare_gmdb_riders(n_paths: int = 1000, seed: int = 42) -> List[GMDBResult]:
    return [
        price_gmdb_rider(VariableAnnuitySpec(rider_type="ROP"), n_paths=n_paths, seed=seed),
        price_gmdb_rider(VariableAnnuitySpec(rider_type="RATCHET"), n_paths=n_paths, seed=seed),
    ]
