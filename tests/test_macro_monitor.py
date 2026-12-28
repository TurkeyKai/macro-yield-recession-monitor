"""Unit tests for Macro Yield-Curve Recession Probability & Policy-Rate Monitor."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from macro_monitor import (
    MacroMonth,
    analyze_macro_history,
    build_sample_macro_history,
    load_macro_csv,
    nyfed_recession_probability,
    render_macro_report_html,
    taylor_rule_rate,
)


class TestMacroYieldRecessionMonitor(unittest.TestCase):
    def test_inverted_yield_curve_gives_high_recession_probability(self) -> None:
        p_inv = nyfed_recession_probability(-1.20)
        p_steep = nyfed_recession_probability(+1.50)
        self.assertGreater(p_inv, 55.0)
        self.assertLess(p_steep, 10.0)

    def test_taylor_rule_increases_with_inflation_and_output_gap(self) -> None:
        base = taylor_rule_rate(core_inflation=2.0, output_gap_pct=0.0)
        hot = taylor_rule_rate(core_inflation=4.0, output_gap_pct=1.0)
        self.assertAlmostEqual(base, 3.0, places=3)
        self.assertAlmostEqual(hot, 6.5, places=3)

    def test_sahm_rule_triggers_when_unemployment_rises_half_point(self) -> None:
        hist = [MacroMonth(f"2025-{m:02d}", 4.0, 4.0, 4.5, 4.0, 2.2, 3.8) for m in range(1, 11)]
        hist.extend([
            MacroMonth("2025-11", 4.0, 4.0, 4.5, 4.0, 2.2, 4.3),
            MacroMonth("2025-12", 4.0, 4.0, 4.5, 4.0, 2.2, 4.6),
            MacroMonth("2026-01", 4.0, 4.0, 4.5, 4.0, 2.2, 4.8),
        ])
        sigs = analyze_macro_history(hist)
        self.assertTrue(sigs[-1].sahm_triggered)
        self.assertEqual(sigs[-1].regime, "RECESSION_ALERT")

    def test_short_history_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            analyze_macro_history(build_sample_macro_history()[:6])

    def test_csv_loader_round_trip(self) -> None:
        hist = build_sample_macro_history()[:14]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "macro.csv"
            lines = ["date,y_3m,y_2y,y_10y,fed_funds,core_pce_yoy,unemployment,output_gap_pct"]
            for m in hist:
                lines.append(f"{m.date},{m.y_3m},{m.y_2y},{m.y_10y},{m.fed_funds},{m.core_pce_yoy},{m.unemployment},{m.output_gap_pct}")
            p.write_text("\n".join(lines), encoding="utf-8")
            loaded = load_macro_csv(p)
            self.assertEqual(len(loaded), 14)
            sigs = analyze_macro_history(loaded)
            self.assertEqual(len(sigs), 14)

    def test_warm_svg_macro_report_generation(self) -> None:
        sigs = analyze_macro_history(build_sample_macro_history())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "macro.html"
            html = render_macro_report_html(sigs, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)
            self.assertIn("Estrella-Mishkin", html)


if __name__ == "__main__":
    unittest.main()
