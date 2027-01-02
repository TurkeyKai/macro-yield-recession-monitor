"""Warm editorial HTML & inline SVG dashboard for Macro Yield-Curve Recession Monitor."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

from .engine import MacroSignal


def render_macro_report_html(
    signals: Sequence[MacroSignal],
    output_path: str | Path | None = None,
    briefing: str | None = None,
    used_lm_studio: bool = False,
) -> str:
    """Render standalone warm editorial HTML with Recession Probability & Yield Spread SVGs."""
    latest = signals[-1]
    w, h = 860, 200
    pl, pr, pt, pb = 54, 20, 26, 28
    pw, ph = w - pl - pr, h - pt - pb

    def line_svg(vals: Sequence[float], color: str, title: str, ref_y: float, ref_label: str) -> str:
        lo = min(min(vals), ref_y) - 0.5
        hi = max(max(vals), ref_y) + 0.5
        span = max(hi - lo, 1e-6)
        pts = " ".join(
            f"{pl + (i / max(1, len(vals) - 1)) * pw:.1f},{pt + (1.0 - (v - lo) / span) * ph:.1f}"
            for i, v in enumerate(vals)
        )
        ry = pt + (1.0 - (ref_y - lo) / span) * ph
        return (
            f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;'
            f'background:#fffdf9;border:1px solid #f0dfd0;border-radius:12px;">'
            f'<text x="{pl}" y="17" font-size="12" font-weight="700" fill="#7c2d12">{title}</text>'
            f'<line x1="{pl}" y1="{ry:.1f}" x2="{w - pr}" y2="{ry:.1f}" stroke="#b91c1c" stroke-dasharray="4 4"/>'
            f'<text x="{w - pr - 4}" y="{ry - 4:.1f}" text-anchor="end" font-size="10" fill="#b91c1c">{ref_label}</text>'
            f'<polyline fill="none" stroke="{color}" stroke-width="2.4" points="{pts}"/>'
            f'<text x="8" y="{pt + 8}" font-size="10" fill="#8b6b58">{hi:.1f}</text>'
            f'<text x="8" y="{h - pb}" font-size="10" fill="#8b6b58">{lo:.1f}</text>'
            "</svg>"
        )

    svg_prob = line_svg(
        [s.nyfed_recession_prob_pct for s in signals],
        "#c2410c",
        "NY Fed Estrella-Mishkin 12M Recession Probability (%)",
        30.0,
        "30% Warning Threshold",
    )
    svg_spread = line_svg(
        [s.spread_10y_3m for s in signals],
        "#15803d",
        "10Y − 3M Treasury Yield Spread (%)",
        0.0,
        "0.0% Inversion Line",
    )

    rows_html = "\n".join(
        f"<tr><td>{s.date}</td><td>{s.spread_10y_3m:+.2f}%</td><td>{s.spread_10y_2y:+.2f}%</td>"
        f"<td><b>{s.nyfed_recession_prob_pct:.1f}%</b></td><td>{s.sahm_indicator:.2f}pp</td>"
        f"<td>{s.taylor_implied_rate:.2f}%</td><td>{s.policy_stance_bps:+.0f} bps</td><td>{s.regime}</td></tr>"
        for s in signals[-10:]
    )

    brief_card = ""
    if briefing:
        src = "Local LM Studio Live" if used_lm_studio else "Offline Deterministic Fallback"
        brief_card = f'<div class="card"><h2 style="margin:0 0 8px;font-size:16px;color:#7c2d12">Macro Strategist Memo ({src})</h2><pre style="white-space:pre-wrap;font-family:inherit;margin:0;font-size:13px;">{briefing}</pre></div>'

    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Macro Yield-Curve Recession &amp; Policy-Rate Monitor</title>
<style>
body{{margin:0;padding:28px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
background:linear-gradient(155deg,#fdfaf5 0%,#fff4e6 55%,#fae8d0 100%);color:#3d2b1f}}
.wrap{{max-width:980px;margin:0 auto}}.card{{background:#fffcf8;border:1px solid #efd8c2;border-radius:16px;
padding:20px 22px;margin-bottom:18px;box-shadow:0 8px 24px rgba(124,45,18,.06)}}
h1{{margin:0 0 6px;color:#7c2d12;font-size:26px}}.sub{{color:#785a46;font-size:14px;margin:0 0 14px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:12px 14px}}
.kpi .lbl{{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#9a3412}}
.kpi .val{{font-size:20px;font-weight:700;color:#431407;margin-top:4px}}
table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{text-align:left;padding:8px 9px;border-bottom:1px solid #f2e1d0}}
th{{color:#9a3412;font-size:11px;text-transform:uppercase;letter-spacing:.05em}}
</style></head><body><div class="wrap">
<div class="card">
  <h1>Macro Yield-Curve Recession &amp; Policy-Rate Monitor</h1>
  <p class="sub">NY Fed Estrella-Mishkin Probit, Sahm Rule Unemployment Trigger &amp; Taylor Rule Stance · <b>macro-yield-recession-monitor</b></p>
  <div class="kpis">
    <div class="kpi"><div class="lbl">Current Regime ({latest.date})</div><div class="val">{latest.regime}</div></div>
    <div class="kpi"><div class="lbl">12M Recession Prob</div><div class="val">{latest.nyfed_recession_prob_pct:.1f}%</div></div>
    <div class="kpi"><div class="lbl">10Y − 3M Spread</div><div class="val">{latest.spread_10y_3m:+.2f}%</div></div>
    <div class="kpi"><div class="lbl">Sahm Rule Indicator</div><div class="val">{latest.sahm_indicator:.2f}pp</div></div>
    <div class="kpi"><div class="lbl">Taylor Implied Rate</div><div class="val">{latest.taylor_implied_rate:.2f}%</div></div>
  </div>
</div>
<div class="card">{svg_prob}</div>
<div class="card">{svg_spread}</div>
<div class="card">
  <h2 style="margin:0 0 10px;font-size:16px;color:#7c2d12">Recent Monthly Macro Regime Log (Last 10 Months)</h2>
  <table><thead><tr><th>Date</th><th>10Y-3M</th><th>10Y-2Y</th><th>NY Fed Prob</th><th>Sahm</th><th>Taylor Rate</th><th>Policy Stance</th><th>Regime</th></tr></thead>
  <tbody>{rows_html}</tbody></table>
</div>{brief_card}</div></body></html>"""

    if output_path is not None:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")
    return html
