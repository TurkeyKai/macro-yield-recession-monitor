# Macro Yield-Curve Recession & Policy-Rate Monitor

[![CI](https://github.com/TurkeyKai/macro-yield-recession-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/macro-yield-recession-monitor/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **NY Fed Probit Recession Probability, Sahm Rule & Taylor Rule Monitor (English + 中文详解)**  
> A pure-Python, zero-dependency macro-quant regime tracker combining the **New York Fed Estrella-Mishkin Yield-Curve Probit** (10Y−3M spread), the **Sahm Rule** real-time labor recession trigger, and the **Taylor (1993) Policy-Rate Rule** — with CSV import and warm editorial SVG dashboards.  
> 零第三方依赖的**宏观收益率曲线衰退概率与美联储政策利率监控台**：集成纽约联储 Estrella-Mishkin（10Y−3M 利差）衰退概率 Probit 模型、萨姆规则（Sahm Rule）实时失业率预警与泰勒规则（Taylor Rule）隐含基准利率，支持导入 CSV 宏观数据并生成暖色调双图 SVG 仪表盘。

---

## Beginner Intuition | 新手直觉速懂

1. **NY Fed Estrella-Mishkin Probit (收益率曲线倒挂衰退概率)**:  
   $$P(\text{Recession in 12M}) = \Phi\!\big(-0.60 - 0.76 \cdot (y_{10Y} - y_{3M})\big)$$
   When short-term yields rise above 10-year yields ($y_{10Y} - y_{3M} < 0$), monetary policy is restrictive and 12-month recession probability spikes.
2. **Sahm Rule (萨姆规则)**:  
   Triggers (`RECESSION_ALERT`) when the 3-month moving average of the U-3 unemployment rate rises by **$\ge 0.50$ percentage points** above its lowest 3-month average in the previous 12 months.
3. **Taylor Rule Policy Stance (泰勒规则政策紧缩度)**:  
   $$i_{\text{Taylor}} = r^* + \pi + 0.5(\pi - \pi^*) + 0.5\cdot \text{OutputGap}$$
   Comparing actual Fed Funds vs $i_{\text{Taylor}}$ tells you in basis points how restrictive (`+bps`) or accommodative (`-bps`) the central bank currently is.

---

## Quick Start | 快速开始

```bash
PYTHONPATH=src python3 -m macro_monitor --report docs/sample_macro_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
