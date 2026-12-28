"""Macro Yield-Curve Recession Probability (Estrella-Mishkin), Sahm Rule & Taylor Rule engine."""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

_INV_SQRT_2 = 1.0 / math.sqrt(2.0)


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x * _INV_SQRT_2))


@dataclass(frozen=True)
class MacroMonth:
    """Monthly macro snapshot of Treasury yields, labor market, and inflation (%)."""

    date: str
    y_3m: float             # 3-Month T-Bill yield (%)
    y_2y: float             # 2-Year Treasury yield (%)
    y_10y: float            # 10-Year Treasury yield (%)
    fed_funds: float        # Effective Federal Funds Rate (%)
    core_pce_yoy: float     # Core PCE inflation YoY (%)
    unemployment: float     # U-3 Unemployment rate (%)
    output_gap_pct: float = 0.0


@dataclass(frozen=True)
class MacroSignal:
    """Computed recession probability, Sahm Rule indicator, Taylor Rule & macro regime."""

    date: str
    spread_10y_3m: float
    spread_10y_2y: float
    nyfed_recession_prob_pct: float
    sahm_indicator: float
    sahm_triggered: bool
    taylor_implied_rate: float
    policy_stance_bps: float   # (fed_funds - taylor_implied_rate) * 100
    regime: str                # EXPANSION / LATE_CYCLE_WARNING / RECESSION_ALERT


def nyfed_recession_probability(spread_10y_3m: float, alpha: float = -0.60, beta: float = -0.76) -> float:
    """Estrella-Mishkin (NY Fed) 12-month recession probit: P = Phi(alpha + beta * (10Y - 3M))."""
    return _norm_cdf(alpha + beta * spread_10y_3m) * 100.0


def taylor_rule_rate(
    core_inflation: float,
    output_gap_pct: float = 0.0,
    r_star: float = 1.0,
    pi_star: float = 2.0,
) -> float:
    """Classic Taylor (1993) policy rate: r* + pi + 0.5*(pi - pi*) + 0.5*output_gap."""
    return r_star + core_inflation + 0.5 * (core_inflation - pi_star) + 0.5 * output_gap_pct


def analyze_macro_history(history: Sequence[MacroMonth]) -> list[MacroSignal]:
    """Evaluate monthly yield-curve probit, Sahm Rule (3m avg vs 12m min), and Taylor Rule."""
    if len(history) < 12:
        raise ValueError("Need at least 12 monthly observations to compute the Sahm Rule.")

    signals: list[MacroSignal] = []
    u_series = [m.unemployment for m in history]

    for i, m in enumerate(history):
        s_10_3 = m.y_10y - m.y_3m
        s_10_2 = m.y_10y - m.y_2y
        rec_prob = nyfed_recession_probability(s_10_3)

        # Sahm Rule: 3-month moving average of U-3 minus minimum of prior 12-month 3m averages
        if i < 2:
            sahm = 0.0
        else:
            ma3_vals = [
                (u_series[k] + u_series[k - 1] + u_series[k - 2]) / 3.0
                for k in range(max(2, i - 11), i + 1)
            ]
            curr_ma3 = ma3_vals[-1]
            prior_min = min(ma3_vals[:-1]) if len(ma3_vals) > 1 else curr_ma3
            sahm = max(0.0, curr_ma3 - prior_min)
        sahm_trig = sahm >= 0.50

        taylor = taylor_rule_rate(m.core_pce_yoy, m.output_gap_pct)
        stance_bps = (m.fed_funds - taylor) * 100.0

        if sahm_trig or rec_prob >= 50.0:
            regime = "RECESSION_ALERT"
        elif rec_prob >= 30.0 or s_10_3 < 0.0:
            regime = "LATE_CYCLE_WARNING"
        else:
            regime = "EXPANSION"

        signals.append(
            MacroSignal(
                date=m.date,
                spread_10y_3m=round(s_10_3, 2),
                spread_10y_2y=round(s_10_2, 2),
                nyfed_recession_prob_pct=round(rec_prob, 1),
                sahm_indicator=round(sahm, 2),
                sahm_triggered=sahm_trig,
                taylor_implied_rate=round(taylor, 2),
                policy_stance_bps=round(stance_bps, 0),
                regime=regime,
            )
        )
    return signals


def build_sample_macro_history() -> list[MacroMonth]:
    """Realistic 24-month US macro cycle transitioning through inversion, soft landing & easing."""
    data = [
        ("2024-07", 5.40, 4.50, 4.25, 5.33, 2.6, 4.2, 0.3),
        ("2024-08", 5.20, 4.00, 3.90, 5.33, 2.7, 4.2, 0.2),
        ("2024-09", 4.75, 3.65, 3.78, 5.13, 2.7, 4.1, 0.2),
        ("2024-10", 4.65, 4.10, 4.28, 4.83, 2.8, 4.1, 0.3),
        ("2024-11", 4.58, 4.25, 4.35, 4.64, 2.8, 4.2, 0.2),
        ("2024-12", 4.35, 4.25, 4.52, 4.48, 2.8, 4.1, 0.3),
        ("2025-01", 4.32, 4.22, 4.60, 4.33, 2.7, 4.0, 0.4),
        ("2025-02", 4.30, 4.08, 4.38, 4.33, 2.6, 4.1, 0.2),
        ("2025-03", 4.28, 3.95, 4.25, 4.33, 2.5, 4.2, 0.1),
        ("2025-04", 4.25, 3.85, 4.20, 4.33, 2.5, 4.2, 0.0),
        ("2025-05", 4.10, 3.90, 4.32, 4.15, 2.4, 4.3, -0.1),
        ("2025-06", 4.00, 3.82, 4.35, 4.08, 2.4, 4.3, -0.1),
        ("2025-07", 3.85, 3.75, 4.28, 3.83, 2.3, 4.4, -0.2),
        ("2025-08", 3.78, 3.68, 4.20, 3.83, 2.3, 4.4, -0.2),
        ("2025-09", 3.60, 3.62, 4.18, 3.58, 2.2, 4.3, -0.1),
        ("2025-10", 3.55, 3.58, 4.15, 3.58, 2.2, 4.3, 0.0),
        ("2025-11", 3.45, 3.52, 4.12, 3.33, 2.1, 4.2, 0.1),
        ("2025-12", 3.40, 3.48, 4.10, 3.33, 2.1, 4.2, 0.1),
        ("2026-01", 3.35, 3.45, 4.08, 3.33, 2.1, 4.1, 0.2),
        ("2026-02", 3.30, 3.42, 4.05, 3.33, 2.0, 4.1, 0.2),
        ("2026-03", 3.25, 3.40, 4.02, 3.08, 2.0, 4.0, 0.3),
        ("2026-04", 3.20, 3.38, 4.00, 3.08, 2.0, 4.0, 0.3),
        ("2026-05", 3.15, 3.35, 3.98, 3.08, 2.1, 4.0, 0.3),
        ("2026-06", 3.10, 3.32, 3.95, 3.08, 2.1, 4.0, 0.3),
    ]
    return [MacroMonth(*row) for row in data]


def load_macro_csv(path: str | Path) -> list[MacroMonth]:
    """Load monthly macro history from CSV."""
    rows: list[MacroMonth] = []
    with Path(path).open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append(
                MacroMonth(
                    date=r["date"].strip(),
                    y_3m=float(r["y_3m"]),
                    y_2y=float(r["y_2y"]),
                    y_10y=float(r["y_10y"]),
                    fed_funds=float(r["fed_funds"]),
                    core_pce_yoy=float(r["core_pce_yoy"]),
                    unemployment=float(r["unemployment"]),
                    output_gap_pct=float(r.get("output_gap_pct") or 0.0),
                )
            )
    return rows
