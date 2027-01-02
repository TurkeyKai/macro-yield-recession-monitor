"""CLI entrypoint for Macro Yield-Curve Recession Monitor."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import analyze_macro_history, build_sample_macro_history, load_macro_csv
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_macro_via_lm_studio
from .report import render_macro_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="macro-monitor",
        description="Zero-dependency Macro Yield-Curve Recession Probability & Policy-Rate Monitor.",
    )
    parser.add_argument("--csv", default=None, help="Optional monthly macro CSV path")
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", default=None, help="Output path for warm SVG HTML report")
    args = parser.parse_args(argv)

    hist = load_macro_csv(args.csv) if args.csv else build_sample_macro_history()
    signals = analyze_macro_history(hist)
    latest = signals[-1]
    print(f"=== Macro Yield-Curve Monitor ({len(signals)} months, latest={latest.date}) ===")
    print(
        f"Latest : 10Y-3M={latest.spread_10y_3m:+.2f}% | 12M Recession Prob={latest.nyfed_recession_prob_pct:.1f}% | "
        f"Sahm={latest.sahm_indicator:.2f}pp (Triggered={latest.sahm_triggered}) | "
        f"Taylor={latest.taylor_implied_rate:.2f}% | Regime={latest.regime}"
    )
    brief, live = (None, False)
    if args.lm_studio:
        brief, live = explain_macro_via_lm_studio(signals, base_url=args.lm_studio_url, model=args.model)
        print(f"\n{brief}")
    if args.report:
        render_macro_report_html(signals, args.report, briefing=brief, used_lm_studio=live)
        print(f"Saved HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
