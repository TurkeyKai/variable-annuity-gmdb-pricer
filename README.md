# Variable Annuity GMDB Rider Pricer & CTE Capital Lab (`variable-annuity-gmdb-pricer`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** life-actuarial stochastic pricer for **Variable Annuity Guaranteed Minimum Death Benefit (GMDB)** riders — comparing **Return-of-Premium (ROP)** vs **Annual High-Water Mark Ratchet**, solving for the fair annual rider fee (bps), and quantifying **CTE70 / CTE90** tail capital reserves.  
> 零依赖纯 Python 变额年金 **GMDB（最低身故保证利益）** 随机精算定价引擎：对比本金返还型（ROP）与年度棘轮锁定型（Ratchet），测算公平附约费率（bps）与 **CTE70 / CTE90** 尾部准备金。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/variable-annuity-gmdb-pricer.git
cd variable-annuity-gmdb-pricer
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m va_gmdb --report docs/sample_gmdb_report.html
open docs/sample_gmdb_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
