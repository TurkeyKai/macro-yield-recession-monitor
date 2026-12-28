# Macro Yield-Curve Recession & Policy-Rate Monitor

[![CI](https://github.com/TurkeyKai/macro-yield-recession-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/macro-yield-recession-monitor/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **NY Fed Probit Recession Probability, Sahm Rule & Taylor Rule Monitor (English + 中文详解)**  
> A pure-Python, zero-dependency macro-quant regime tracker combining the **New York Fed Estrella-Mishkin Yield-Curve Probit** (10Y−3M spread), the **Sahm Rule** real-time labor recession trigger, and the **Taylor (1993) Policy-Rate Rule** — with CSV import and warm editorial dual-SVG dashboards.  
> 零第三方依赖的**宏观收益率曲线衰退概率与美联储政策利率监控台**：集成纽约联储 Estrella-Mishkin（10Y−3M 利差）衰退概率 Probit 模型、萨姆规则（Sahm Rule）实时失业率预警与泰勒规则（Taylor Rule）隐含基准利率，支持导入 CSV 宏观数据并生成暖色调双图 SVG 仪表盘。

---

## 1. Beginner Intuition | 新手直觉速懂

Why do macro quants watch **three indicators together** instead of just one?  
为什么宏观量化团队要把“收益率曲线 + 失业率 + 泰勒规则”三者结合起来看？
1. **Yield Curve (Leading Indicator / 领先 6–18 个月)**: When 3-month T-bill yields exceed 10-year Treasury yields ($y_{10Y} - y_{3M} < 0$), banks earn negative carry lending long and funding short — credit tightens before recession hits.
2. **Sahm Rule (Coincident Trigger / 同步实时确认)**: The yield curve can stay inverted for a year before trouble starts; the **Sahm Rule** confirms in real time when labor-market weakness actually crosses the historical recession threshold (`+0.50pp`).
3. **Taylor Rule (Policy Stance / 央行松紧标尺)**: Tells you in basis points whether the Fed is currently **restrictive** (`Fed Funds > Taylor Rate`, cooling inflation) or **accommodative** (`Fed Funds < Taylor Rate`, stimulating growth).

---

## 2. Step-by-Step Calculation Walkthrough | 分步公式与计算讲解

- **Step 1 — NY Fed Estrella-Mishkin 12M Recession Probit (纽约联储衰退概率)**:
  $$P(\text{Recession}_{t+12m}) = \Phi\!\big(-0.60 - 0.76 \cdot (y_{10Y} - y_{3M})\big)$$
  *Example*: If 10Y = `3.90%` and 3M = `5.20%`, spread = `-1.30%` $\implies \Phi(-0.60 + 0.988) = \Phi(+0.388) = \mathbf{65.1\%}$!
- **Step 2 — Sahm Rule Labor Trigger (萨姆规则计算步骤)**:
  1. Compute the 3-month moving average of the U-3 unemployment rate: $\bar{u}_t = (u_t + u_{t-1} + u_{t-2})/3$.
  2. Find the minimum of $\bar{u}$ over the preceding 12 months.
  3. If $\bar{u}_t - \min(\bar{u}_{\text{prior 12m}}) \ge 0.50\text{pp}$, trigger **`RECESSION_ALERT`**.
- **Step 3 — Taylor (1993) Implied Policy Rate (泰勒规则)**:
  $$i_{\text{Taylor}} = r^* + \pi + 0.5(\pi - \pi^*) + 0.5 \cdot \text{OutputGap} \quad (r^* = 1.0\%,\ \pi^* = 2.0\%)$$
  Policy stance (bps) $= (\text{Fed Funds} - i_{\text{Taylor}}) \times 100$.
- **Step 4 — Composite Macro Regime Classification (综合宏观状态机)**:
  - `RECESSION_ALERT`: Sahm triggered **OR** NY Fed prob $\ge 50\%$
  - `LATE_CYCLE_WARNING`: NY Fed prob $\ge 30\%$ **OR** 10Y−3M inverted ($< 0\%$)
  - `EXPANSION`: Positive slope and benign labor/probit signals

---

## 3. Quick Start & Python API | 快速开始与代码调用

```bash
# Run built-in 24-month cycle & export warm dual-SVG dashboard
PYTHONPATH=src python3 -m macro_monitor --report docs/sample_macro_report.html

# Or plug in your own FRED CSV (columns: date,y_3m,y_2y,y_10y,fed_funds,core_pce_yoy,unemployment,output_gap_pct)
PYTHONPATH=src python3 -m macro_monitor --csv my_fred_macro.csv --report docs/custom_macro.html

# Verify all 6 unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

```python
from macro_monitor import nyfed_recession_probability, taylor_rule_rate

print(f"Inverted (-1.0%) Recession Prob: {nyfed_recession_probability(-1.0):.1f}%")
print(f"Taylor Rate (Core PCE=2.5%, Gap=0%): {taylor_rule_rate(2.5, 0.0):.2f}%")
```

---

## 4. Project Structure & Pitfalls | 目录结构与注意事项
- `src/macro_monitor/engine.py`: Estrella-Mishkin probit, Sahm 3m-vs-12m rolling engine, Taylor Rule, CSV loader.
- `src/macro_monitor/report.py`: Warm editorial dual-SVG HTML report (`docs/sample_macro_report.html`).
- **Pitfall (Un-inversion Trap)**: Historically, recessions often begin *just after* the yield curve **un-inverts** (steepens back above 0%) because the Fed starts cutting short-term rates in panic — always pair the spread with the Sahm Rule!
