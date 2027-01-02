"""Macro Yield-Curve Recession Probability, Sahm Rule & Taylor Rule Monitor."""

from .engine import (
    MacroMonth,
    MacroSignal,
    analyze_macro_history,
    build_sample_macro_history,
    load_macro_csv,
    nyfed_recession_probability,
    taylor_rule_rate,
)
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_macro_via_lm_studio
from .report import render_macro_report_html

__all__ = [
    "DEFAULT_LM_STUDIO_URL",
    "MacroMonth",
    "MacroSignal",
    "nyfed_recession_probability",
    "taylor_rule_rate",
    "analyze_macro_history",
    "build_sample_macro_history",
    "load_macro_csv",
    "explain_macro_via_lm_studio",
    "render_macro_report_html",
]
