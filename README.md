# Corporate Financial Reporting & Peer Benchmarking Dashboard

Interactive **Streamlit** app for **financial statement-style benchmarking** across listed companies (ACC102 Track 4 — business / accounting / finance dataset).

> **Repository:** [github.com/yqc-666zz/corporate-financial-reporting-dashboard](https://github.com/yqc-666zz/corporate-financial-reporting-dashboard)  
> **Note:** This product replaces an earlier air-quality prototype so the dataset aligns with ACC102’s **business / finance / accounting** requirement.

## Problem & users

**Research question:** How do revenue, profitability, and simple ratios (net margin, gross margin, ROE) compare across a small peer set of listed firms over recent fiscal years?

**Target users:** Accounting and finance students, equity-research beginners, and small-team analysts who want a **repeatable Python workflow** and an interactive layer for peer comparison (educational use only — not investment advice).

## Data

- **Primary source (live):** [Yahoo Finance](https://finance.yahoo.com/) via the open-source Python package **`yfinance`** (aggregated financial statements as exposed by Yahoo). Document the **access date** in your coursework reflection (e.g. the day you ran the app or notebook).
- **Fallback:** Built-in **synthetic educational panel** (same tickers) if `yfinance` is unavailable or returns empty data — clearly indicated in the app.
- **Fields (panel):** revenue, gross profit, operating income, net income, total assets, total equity, operating cash flow; derived **net margin**, **gross margin**, **ROE**.

## Method (Python)

1. **Acquire** annual income statement, balance sheet, and cash flow fields per ticker (or load synthetic fallback).
2. **Normalize** numeric types; compute ratios with zero-safe denominators.
3. **Explore** trends and peer rankings with **Plotly**; optional **OLS trendline** on cash vs profit (requires `statsmodels`).
4. **Deliver** filters, KPIs, and CSV export in **Streamlit**.

## Main findings

- **Profitability differs materially across peers:** High revenue scale does not automatically imply high net margin or ROE.
- **Cash flow adds context to earnings:** Operating cash flow and net income often move together, but gaps help discuss earnings quality and working-capital timing.
- **Business models shape ratios:** Retail and banking names can look very different from technology firms when comparing margins and equity returns.
- **Vendor field mapping matters:** Small differences in statement labels can change results, so important figures should be cross-checked against official filings.

## How to run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project structure

```
corporate-financial-reporting-dashboard/
├── app.py
├── notebook/
│   └── financial_reporting_analysis.ipynb
├── requirements.txt
├── README.md
├── reflection.md
└── demo_script.md
```

## Product / demo link

> **GitHub repository:** [yqc-666zz/corporate-financial-reporting-dashboard](https://github.com/yqc-666zz/corporate-financial-reporting-dashboard)  
> **How to use:** Clone the repository, install dependencies, and run `streamlit run app.py` locally.  
> **Demo video:** Mediasite link — to be added after recording.

## Limitations

- **Vendor mapping:** Yahoo/`yfinance` line-item labels vary; the app uses substring rules — figures should be **validated** against official filings (10-K/annual report) for graded work.
- **Not advice:** Coursework demonstration only.
- **FX & restatements:** Multi-currency and restated periods are not fully handled here.

## License

Educational use for ACC102 submission.
