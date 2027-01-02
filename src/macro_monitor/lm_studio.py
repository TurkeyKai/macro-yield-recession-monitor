"""Zero-dependency local LM Studio client for Macro Yield-Curve Monitor."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Sequence, Tuple

from .engine import MacroSignal

DEFAULT_LM_STUDIO_URL = "http://localhost:1234/v1"


def _offline_briefing(signals: Sequence[MacroSignal]) -> str:
    latest = signals[-1]
    return (
        "Offline Macro Strategist Note (LM Studio not detected):\n"
        f"- Latest ({latest.date}): Regime={latest.regime}, 10Y-3M={latest.spread_10y_3m:+.2f}%, NYFed 12M Prob={latest.nyfed_recession_prob_pct:.1f}%.\n"
        f"- Sahm={latest.sahm_indicator:.2f}pp (Triggered={latest.sahm_triggered}) | Taylor Implied Rate={latest.taylor_implied_rate:.2f}%."
    )


def explain_macro_via_lm_studio(
    signals: Sequence[MacroSignal],
    base_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
    timeout: float = 15.0,
) -> Tuple[str, bool]:
    latest = signals[-1]
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "max_tokens": 300,
            "messages": [
                {"role": "system", "content": "You are a Macro Rates & Recession Strategist. Summarize yield curve inversion, Sahm Rule status, and Taylor Rule stance in 3 crisp bullets."},
                {"role": "user", "content": f"Date={latest.date}, 10Y-3M={latest.spread_10y_3m:+.2f}%, NYFedProb={latest.nyfed_recession_prob_pct:.1f}%, Sahm={latest.sahm_indicator:.2f}pp, Taylor={latest.taylor_implied_rate:.2f}%, Regime={latest.regime}"},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(f"{base_url.rstrip('/')}/chat/completions", data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        return (text or _offline_briefing(signals), True)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return (_offline_briefing(signals), False)
