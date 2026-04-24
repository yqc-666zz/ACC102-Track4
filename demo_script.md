# Demo Script — Corporate Financial Reporting Dashboard (1–3 min, English)

## Opening (~15s)
This is my ACC102 **Direction 4** product: a **Corporate Financial Reporting & Peer Benchmarking** tool built with **Python** and **Streamlit**. It compares listed companies using statement-style fields and simple accounting ratios.

## Problem & data (~20s)
The question is: **how do revenue, profitability, and ROE differ across a small peer set?**  
Primary data comes from **Yahoo Finance** via **`yfinance`** (document your access date in the reflection). If the live pull fails, the app falls back to a clearly labeled **synthetic educational panel**.

## Walkthrough (~70s)
1. **Sidebar:** Turn on Yahoo Finance if you want live fundamentals; select tickers and a fiscal-year range.  
2. **KPI row:** Read aggregate revenue, aggregate net income, and average margins for the latest year in view.  
3. **Income trends:** Compare revenue and net income paths across firms.  
4. **Peer comparison:** Rank peers by revenue or income; use the scatter of revenue vs net income to discuss scale vs profitability.  
5. **Margins & ROE:** Interpret net margin, gross margin, and ROE over time — link to business model differences.  
6. **Cash vs profit:** Show operating cash flow against net income and mention **earnings quality** at a high level.  
7. **Data & export:** Mention missing-value awareness and CSV download for reproducibility.

## Closing (~15s)
This product is for **education only**, not investment advice. Full methods and limitations are in the **README** and **Jupyter notebook**. Thank you.
