# Aegis Credit & Capital Radar
**Autonomous LBO Covenant Surveillance, Monte Carlo Stress-Testing & Deal-Origination Engine**

## Overview
Aegis Credit & Capital Radar is an institutional credit-surveillance and deal-origination pipeline designed for **Investment Banking (Leveraged Finance & Restructuring)**, **Private Equity Portfolio Monitoring**, and **Hedge Fund Distressed/Short-Equity Research**.

Instead of static Excel covenant trackers, Aegis ingests live company financials, models multi-tier debt structures (floating SOFR term loans vs. fixed-rate notes), runs **1,000-path Monte Carlo macro stress tests**, and automatically generates **1-page Executive Pitch Tear Sheets (PDF)** whenever a borrower approaches a covenant breach or refinancing wall.

## Architecture & Tech Stack
* **Relational Database (`SQL` / `SQLite`):** Normalized 4-table schema (`companies`, `financials_quarterly`, `debt_tranches`, `covenant_agreements`) with an automated `v_credit_surveillance` view tracking net leverage and nearest maturity cliffs.
* **Quantitative Stress & Auto-Pitch Engine (`Python` — `pandas`, `NumPy`, `yfinance`, `fpdf2`):**
  * Simulates 1,000 joint shocks across SOFR interest rates and EBITDA margins to compute exact **Covenant Breach Probabilities**.
  * **1-Click Role Switcher (`config.json`):** Adapts output signals dynamically between `IB_LEVFIN`, `PE_PORTFOLIO`, and `HEDGE_FUND_SHORT`.
  * **Automated PDF Tear-Sheet Generator:** Exports ready-to-send client pitch memos (`output_memos/`) for high-risk alerts.
* **Executive War-Room (`Power BI`):** 3-screen interactive dashboard (`powerbi/`) visualizing covenant headroom, 2026–2030 fixed/floating debt maturity walls, and distressed short-alpha targets.

## Quickstart
```bash
sqlite3 data/aegis_credit.db < sql/schema.sql
python3 python/ingest_data.py
python3 python/stress_and_pitch.py
```
