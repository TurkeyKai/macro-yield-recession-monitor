"""Unit tests for Macro Yield-Curve Recession Probability & Policy-Rate Monitor."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from macro_monitor import (
    MacroMonth,
    analyze_macro_history,
    build_sample_macro_history,
    explain_macro_via_lm_studio,
    load_macro_csv,
    nyfed_recession_probability,
    render_macro_report_html,
    taylor_rule_rate,
)
from macro_monitor.cli import main as cli_main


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

    def test_lm_studio_offline_fallback(self) -> None:
        sigs = analyze_macro_history(build_sample_macro_history())
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            txt, live = explain_macro_via_lm_studio(sigs)
        self.assertFalse(live)
        self.assertIn("Offline Macro Strategist Note", txt)

    def test_lm_studio_live_mock(self) -> None:
        sigs = analyze_macro_history(build_sample_macro_history())
        class _R(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return None
        with patch("urllib.request.urlopen", return_value=_R(json.dumps({"choices": [{"message": {"content": "Yield curve steepening lowers recession odds."}}]}).encode())):
            txt, live = explain_macro_via_lm_studio(sigs)
        self.assertTrue(live)
        self.assertIn("recession odds", txt)

    def test_cli_with_lm_studio_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "macro_cli.html"
            with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
                rc = cli_main(["--lm-studio", "--report", str(out)])
            self.assertEqual(rc, 0)
            self.assertIn("Macro Strategist Memo", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
