# Reflection — Corporate Financial Reporting & Peer Benchmarking Dashboard

## Problem, audience, and product aim

**Analytical question:** How do **revenue scale**, **bottom-line profitability**, and simple **accounting ratios** (net margin, gross margin, return on equity) compare across a small set of listed peers over recent fiscal years?

**Target users:** Accounting and finance students, early-stage equity-research learners, and analysts who need a **transparent Python workflow** plus an interactive layer for teaching or internal discussion. The tool is explicitly **not** for trading decisions.

**Product aim:** Convert statement-style data into a **benchmarking dashboard** so users can filter tickers and years, inspect trends, and export a clean panel for further analysis.

## Dataset and why it was chosen

The primary data path uses **Yahoo Finance** through **`yfinance`**, which is consistent with the module guidance on acceptable public sources and supports **real** income-statement, balance-sheet, and cash-flow fields for US-listed examples (e.g. large-cap technology, banking, consumer staples). I record the **access date** in the README/notebook narrative because vendor-sourced financials can be revised.

A **synthetic educational fallback** is included so the product still runs if the live pull fails (network, rate limits, or environment restrictions). The fallback is labeled inside the dataset and should not be presented as audited filings.

## Python workflow (substantive steps)

- **Ingestion:** Pull `financials`, `balance_sheet`, and `cashflow` per ticker; parse fiscal period columns into years.
- **Cleaning & alignment:** Cast amounts to numeric; handle missing line items when labels differ across firms; de-duplicate ticker–year rows.
- **Feature construction:** Compute **net margin**, **gross margin**, and **ROE** with denominator guards.
- **Analysis & visualization:** Peer rankings, multi-year line charts, and a cash-flow vs net-income view with an optional **OLS** trendline (Plotly + statsmodels).
- **Product layer:** Streamlit filters, KPIs, and CSV export for reproducibility.

## Main insights (high level)

- **Heterogeneity in profitability:** Even among large US names, **net margins** and **ROE** can differ sharply because of business models (e.g., capital intensity, funding mix, and one-off items).
- **Income vs cash:** Operating cash flow and net income often move together, but **timing and working-capital swings** can create gaps—useful for discussing earnings quality at a basic level.
- **Statement mapping risk:** Small differences in vendor line items can change ratios; the project reinforced that **analyst judgment** and **filing reconciliation** still matter.

## Limitations, reliability, and improvements

- **Not a substitute for filings:** Official PDF/HTML annual reports remain the reliability benchmark.
- **Label inconsistency:** Substring rules for accounts are pragmatic, not exhaustive.
- **Sample bias:** Default tickers are large US firms; results do not generalize to all markets.
- **Simplified ratios:** ROE ignores DuPont decomposition; no adjustment for leverage risk or non-recurring items.

**Improvements:** ingest **SEC XBRL** or exchange filing APIs; add **DuPont** breakdown; support **FX** and **TTM** views; build automated **reconciliation checks** against a downloaded filing extract.

## Personal contribution and what I learned

I defined the peer-benchmarking question, implemented the **`yfinance` extraction logic** and ratio calculations, designed the Streamlit navigation (trends → peers → ratios → cash vs profit → export), and wrote the interpretations tied to **financial accounting** concepts rather than generic data storytelling.

The main learning point was that **financial analysis products fail or succeed on definitions**: ratio numerators/denominators, fiscal year alignment, and line-item mapping must be documented so another user can trust the output.

## AI use disclosure (required format)

| Tool | Model / version (if known) | Access date (2026) | Specific purpose |
|------|----------------------------|--------------------|------------------|
| ChatGPT / Claude | Not recorded | Apr 2026 | Suggestions on Streamlit layout and Plotly patterns; proofreading |
| ChatGPT / Claude | Not recorded | Apr 2026 | Discussion of robust `yfinance` line-item matching approaches |

I remain responsible for analytical choices, ratio definitions, and the final accuracy claims in the reflection.

---

*Approximate word count: ~720 words*
