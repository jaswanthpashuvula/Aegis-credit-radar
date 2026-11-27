import json
import sqlite3
import numpy as np
import pandas as pd
from fpdf import FPDF
from datetime import datetime

DB_PATH = "data/aegis_credit.db"

with open("config.json", "r") as f:
    CONFIG = json.load(f)

def run_simulation():
    conn = sqlite3.connect(DB_PATH)
    df_surv = pd.read_sql_query("SELECT * FROM v_credit_surveillance", conn)
    df_tranches = pd.read_sql_query("SELECT * FROM debt_tranches", conn)
    df_cov = pd.read_sql_query("SELECT * FROM covenant_agreements", conn)

    sofr_base = CONFIG["sofr_base_rate"]
    np.random.seed(42)
    n_sims = 1000
    results = []

    for _, row in df_surv.iterrows():
        t = row["ticker"]
        tranches = df_tranches[df_tranches["ticker"] == t]
        cov = df_cov[df_cov["ticker"] == t].iloc[0]

        floating_debt = tranches[tranches["rate_type"] == "FLOATING"]["principal_mm"].sum()
        fixed_debt = tranches[tranches["rate_type"] == "FIXED"]["principal_mm"].sum()
        
        # Weighted average spread/coupon
        float_spread = (tranches[tranches["rate_type"] == "FLOATING"]["principal_mm"] * tranches[tranches["rate_type"] == "FLOATING"]["base_spread_or_coupon"]).sum() / max(floating_debt, 1)
        fixed_interest = (tranches[tranches["rate_type"] == "FIXED"]["principal_mm"] * tranches[tranches["rate_type"] == "FIXED"]["base_spread_or_coupon"]).sum()

        # 1,000 Monte Carlo macro paths: SOFR shock (-50bps to +300bps) & EBITDA shock (-25% to +5%)
        sofr_shocks = np.random.normal(loc=CONFIG["stress_rate_shock_bps"]/10000, scale=0.0075, size=n_sims)
        ebitda_shocks = np.random.normal(loc=-CONFIG["ebitda_haircut_pct"], scale=0.06, size=n_sims)

        sim_ebitda = np.maximum(row["ebitda_mm"] * (1 + ebitda_shocks), 1.0)
        sim_interest = fixed_interest + floating_debt * np.maximum(sofr_base + sofr_shocks + float_spread, 0.01)
        
        sim_net_lev = (row["total_debt_mm"] - row["cash_mm"]) / sim_ebitda
        sim_int_cov = sim_ebitda / sim_interest

        # Check covenant breach (either Net Leverage > Max OR Interest Coverage < Min)
        breaches = (sim_net_lev > cov["max_net_leverage"]) | (sim_int_cov < cov["min_interest_coverage"])
        breach_prob = round(float(np.mean(breaches)), 4)

        # Role-Adaptive Signal Scoring
        mode = CONFIG["active_mode"]
        if mode == "IB_LEVFIN":
            action_tag = "PITCH REFINANCING / LIABILITY MGMT" if breach_prob >= CONFIG["breach_alert_threshold"] else "MONITOR MATURITY WALL"
        elif mode == "PE_PORTFOLIO":
            action_tag = "CRITICAL COVENANT CURE NEEDED" if breach_prob >= CONFIG["breach_alert_threshold"] else "COVENANT HEADROOM SAFE"
        else:
            action_tag = "HIGH-CONVICTION DISTRESSED SHORT" if breach_prob >= CONFIG["breach_alert_threshold"] else "NEUTRAL / HOLD"

        results.append({
            "ticker": t,
            "company_name": row["company_name"],
            "sector": row["sector"],
            "credit_rating": row["credit_rating"],
            "ebitda_mm": row["ebitda_mm"],
            "total_debt_mm": row["total_debt_mm"],
            "floating_debt_mm": floating_debt,
            "nearest_maturity_wall": row["nearest_maturity_wall"],
            "current_net_leverage": row["current_net_leverage"],
            "covenant_limit": cov["max_net_leverage"],
            "breach_probability_pct": round(breach_prob * 100, 1),
            "stressed_interest_cov": round(float(np.mean(sim_int_cov)), 2),
            "active_mode": mode,
            "strategic_signal": action_tag
        })

    df_out = pd.DataFrame(results).sort_values(by="breach_probability_pct", ascending=False)
    df_out.to_sql("stress_test_results", conn, if_exists="replace", index=False)
    df_out.to_csv("data/powerbi_surveillance_feed.csv", index=False)
    df_tranches.to_csv("data/powerbi_debt_tranches.csv", index=False)
    conn.close()

    print("\n=== AEGIS CREDIT & CAPITAL RADAR: MONTE CARLO STRESS RESULTS ===")
    print(df_out[["ticker", "credit_rating", "current_net_leverage", "covenant_limit", "breach_probability_pct", "strategic_signal"]].to_string(index=False))

    # Generate Automated 1-Page Executive PDF Tear Sheets for High-Risk Alerts
    for _, r in df_out[df_out["breach_probability_pct"] >= CONFIG["breach_alert_threshold"] * 100].iterrows():
        generate_pdf_memo(r)

def generate_pdf_memo(r):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 10, f"AEGIS CREDIT RADAR | EXECUTIVE DEAL & RISK ALERT: {r['ticker']}", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')} | Active Mode: {r['active_mode']} | Rating: {r['credit_rating']}", ln=True)
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, f"Target: {r['company_name']} ({r['sector']})", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 6, (
        f"- Current Net Leverage: {r['current_net_leverage']}x vs. Bank Covenant Ceiling of {r['covenant_limit']}x\n"
        f"- 1,000-Path Monte Carlo Breach Probability: {r['breach_probability_pct']}%\n"
        f"- Floating-Rate Debt Exposure: ${r['floating_debt_mm']:,.0f}M (Total Debt: ${r['total_debt_mm']:,.0f}M)\n"
        f"- Nearest Debt Maturity Wall: {r['nearest_maturity_wall']} | Stressed Interest Coverage: {r['stressed_interest_cov']}x\n"
        f"- Recommended Action: {r['strategic_signal']}"
    ))
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, "Institutional Playbook / Pitch Angle:", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, (
        "1. IB / LevFin Pitch: Propose an Amend-and-Extend (A&E) or Secured High-Yield Takeout ahead of the "
        f"{r['nearest_maturity_wall']} maturity wall before floating-rate interest erodes FCF.\n"
        "2. PE Sponsor Defense: Model an equity cure or non-core asset divestiture to restore 0.75x covenant headroom.\n"
        "3. Hedge Fund Alpha: Monitor Senior Notes for distressed entry or initiate equity short hedge against covenant breach."
    ))

    filename = f"output_memos/{r['ticker']}_Executive_Alert_Memo.pdf"
    pdf.output(filename)
    print(f"-> Auto-Generated Executive PDF Memo: {filename}")

if __name__ == "__main__":
    run_simulation()
