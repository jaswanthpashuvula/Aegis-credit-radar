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
