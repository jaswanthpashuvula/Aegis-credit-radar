# Aegis Credit & Capital Radar
**Autonomous LBO Covenant Surveillance, Monte Carlo Stress-Testing & Deal-Origination Engine**

An institutional credit-surveillance and deal-origination pipeline for Investment Banking, Private Equity, and Hedge Funds, featuring automated financial ingestion, Monte Carlo stress testing, and PDF pitch generation.

## Quickstart & Verification Tests

### 1. Build Database & Run Live Stress Engine
```bash
sqlite3 data/aegis_credit.db < sql/schema.sql
python3 python/ingest_data.py
python3 python/stress_and_pitch.py
```

### 2. Verify SQL Surveillance View
```bash
sqlite3 data/aegis_credit.db "SELECT ticker, current_net_leverage, covenant_limit FROM v_credit_surveillance;"
```

### 3. Test 1-Click Role Switcher
```bash
sed -i '' 's/IB_LEVFIN/HEDGE_FUND_SHORT/' config.json
python3 python/stress_and_pitch.py
```

### 4. Inspect Auto-Generated Executive PDF Tear Sheets
```bash
open output_memos/LUMN_Executive_Alert_Memo.pdf
```

## Power BI Executive War-Room Dashboard

### Screen 1: Portfolio Covenant Headroom & Breach Alert Matrix (PE & LevFin View)
![Screen 1: Portfolio Covenant Headroom & Breach Alert Matrix (PE & LevFin View)](powerbi/Screenshot%202026-11-28%20at%201.28.15%E2%80%AFAM.png)

### Screen 2: Hedge Fund Distressed Short & Restructuring Quadrant
![Screen 2: Hedge Fund Distressed Short & Restructuring Quadrant](powerbi/Screenshot%202026-11-28%20at%201.28.25%E2%80%AFAM.png)

### Screen 3: 2026–2030 Debt Maturity Waterfall (Floating SOFR vs. Fixed Notes)
![Screen 3: 2026–2030 Debt Maturity Waterfall (Floating SOFR vs. Fixed Notes)](powerbi/Screenshot%202026-11-28%20at%201.42.40%E2%80%AFAM.png)

## Data sources and assumptions

**Live from Yahoo Finance** (`python/ingest_data.py`, via `yfinance`)
- Revenue: `totalRevenue` (trailing 12 months)
- EBITDA: `ebitda` (trailing 12 months)
- Cash: `totalCash`

These are pulled at run time and stored with `fiscal_quarter = 'LTM_LIVE'`. The files in `/data` hold the results of the last run.

**Typed in by hand (illustrative assumption)**
- Credit ratings and sponsor/owner labels for all 6 issuers
- Every debt tranche: principal, floating or fixed, spread or coupon, maturity year
- Every covenant: maximum net leverage, minimum interest coverage, step-down year and step-down level

**Model settings in `config.json` (illustrative assumption)**
- SOFR base rate: 4.5%
- Rate shock: mean +200 bps, standard deviation 75 bps
- EBITDA haircut: mean 15%, standard deviation 6%
- Breach alert threshold: 65%
- 1,000 paths per issuer, random seed 42

**Other built-in assumptions**
- Capex is set at 6% of revenue (illustrative assumption), not pulled from Yahoo Finance.
- If Yahoo Finance returns no value, placeholder figures are used: revenue $12,000M, EBITDA $2,800M, cash $1,500M (illustrative assumption). No EBITDA figure in the committed results equals the placeholder.
- The floating all-in rate is floored at 1%, and the memo's "0.75x covenant headroom" target is an illustrative assumption.
- Covenant step-downs are stored in the database but not yet applied in the stress test.

**SEC filings:** none used. No figure in this repo comes from a 10-K, 10-Q or credit agreement.
