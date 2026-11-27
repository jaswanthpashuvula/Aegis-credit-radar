CREATE TABLE IF NOT EXISTS companies (
    ticker TEXT PRIMARY KEY,
    company_name TEXT NOT NULL,
    sector TEXT NOT NULL,
    credit_rating TEXT,
    sponsor_or_owner TEXT
);

CREATE TABLE IF NOT EXISTS financials_quarterly (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    fiscal_quarter TEXT NOT NULL,
    revenue_mm REAL NOT NULL,
    ebitda_mm REAL NOT NULL,
    capex_mm REAL NOT NULL,
    cash_mm REAL NOT NULL,
    FOREIGN KEY (ticker) REFERENCES companies(ticker)
);

CREATE TABLE IF NOT EXISTS debt_tranches (
    tranche_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    instrument_name TEXT NOT NULL,
    principal_mm REAL NOT NULL,
    rate_type TEXT CHECK(rate_type IN ('FLOATING', 'FIXED')) NOT NULL,
    base_spread_or_coupon REAL NOT NULL,
    maturity_year INTEGER NOT NULL,
    seniority_rank INTEGER NOT NULL,
    FOREIGN KEY (ticker) REFERENCES companies(ticker)
);

CREATE TABLE IF NOT EXISTS covenant_agreements (
    covenant_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    max_net_leverage REAL NOT NULL,
    min_interest_coverage REAL NOT NULL,
    step_down_year INTEGER,
    step_down_leverage REAL,
    FOREIGN KEY (ticker) REFERENCES companies(ticker)
);

CREATE VIEW IF NOT EXISTS v_credit_surveillance AS
SELECT 
    c.ticker,
    c.company_name,
    c.sector,
    c.credit_rating,
    f.ebitda_mm,
    f.cash_mm,
    SUM(d.principal_mm) AS total_debt_mm,
    SUM(CASE WHEN d.rate_type = 'FLOATING' THEN d.principal_mm ELSE 0 END) AS floating_debt_mm,
    MIN(d.maturity_year) AS nearest_maturity_wall,
    ROUND((SUM(d.principal_mm) - f.cash_mm) / NULLIF(f.ebitda_mm, 0), 2) AS current_net_leverage,
    cov.max_net_leverage AS covenant_limit
FROM companies c
JOIN financials_quarterly f ON c.ticker = f.ticker
JOIN debt_tranches d ON c.ticker = d.ticker
JOIN covenant_agreements cov ON c.ticker = cov.ticker
GROUP BY c.ticker;
