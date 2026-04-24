"""
ACC102 — Corporate Financial Reporting & Peer Benchmarking Dashboard
Interactive tool for comparing listed companies using annual statement-style fields.
"""
from __future__ import annotations

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import date
from typing import Optional

try:
    import yfinance as yf

    HAS_YF = True
except ImportError:
    yf = None  # type: ignore
    HAS_YF = False

# ==================== Page Config ====================
st.set_page_config(
    page_title="Corporate Financial Reporting Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 700;
        color: #0f172a;
        text-align: center;
        margin-bottom: 0.35rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #475569;
        text-align: center;
        margin-bottom: 1.6rem;
    }
    .insight-box {
        background: #f8fafc;
        border-left: 4px solid #2563eb;
        padding: 0.9rem 1.1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.75rem 0;
        font-size: 0.95rem;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ==================== Line-item matching (yfinance labels vary) ====================
def _extract_from_statement(statement: pd.DataFrame, col, substrings: list[str]) -> float:
    if statement is None or statement.empty or col not in statement.columns:
        return np.nan
    col_idx = statement[col]
    for idx in statement.index:
        name = str(idx).lower()
        for s in substrings:
            if s in name:
                v = col_idx.loc[idx]
                try:
                    return float(v)
                except (TypeError, ValueError):
                    return np.nan
    return np.nan


def _year_from_col(c) -> Optional[int]:
    try:
        return int(pd.Timestamp(c).year)
    except Exception:
        return None


@st.cache_data(ttl=86_400, show_spinner=False)
def load_fundamentals_from_yfinance(tickers: tuple[str, ...]) -> pd.DataFrame:
    """Pull annual income statement, balance sheet, and cash-flow fields via yfinance."""
    if not HAS_YF:
        return pd.DataFrame()
    rows: list[dict] = []
    for tkr in tickers:
        tk = yf.Ticker(tkr)
        inc = tk.financials
        bs = tk.balance_sheet
        cf = tk.cashflow
        if inc is None or inc.empty:
            continue
        for col in inc.columns:
            yr = _year_from_col(col)
            if yr is None:
                continue
            revenue = _extract_from_statement(inc, col, ["total revenue", "revenue"])
            gross_profit = _extract_from_statement(inc, col, ["gross profit"])
            op_inc = _extract_from_statement(inc, col, ["operating income"])
            net_income = _extract_from_statement(
                inc, col, ["net income", "net income applicable", "net income common"]
            )
            total_assets = _extract_from_statement(bs, col, ["total assets"]) if bs is not None else np.nan
            equity = _extract_from_statement(
                bs,
                col,
                ["stockholders equity", "total stockholders equity", "total shareholders equity"],
            ) if bs is not None else np.nan
            ocf = _extract_from_statement(
                cf,
                col,
                ["operating cash flow", "cash from operations", "cash flow from operations"],
            ) if cf is not None else np.nan

            rows.append(
                {
                    "ticker": tkr,
                    "year": yr,
                    "revenue": revenue,
                    "gross_profit": gross_profit,
                    "operating_income": op_inc,
                    "net_income": net_income,
                    "total_assets": total_assets,
                    "total_equity": equity,
                    "operating_cash_flow": ocf,
                    "source": "yfinance",
                }
            )
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.sort_values(["ticker", "year"])
    df = df.drop_duplicates(subset=["ticker", "year"], keep="last")
    return df


@st.cache_data(show_spinner=False)
def synthetic_fundamentals(tickers: tuple[str, ...]) -> pd.DataFrame:
    """Educational fallback panel if live download is unavailable."""
    rng = np.random.default_rng(42)
    rows: list[dict] = []
    base = {
        "AAPL": (350e9, 0.25, 0.42),
        "MSFT": (200e9, 0.32, 0.40),
        "JPM": (120e9, 0.28, 0.15),
        "WMT": (600e9, 0.025, 0.06),
        "JNJ": (90e9, 0.20, 0.45),
    }
    years = list(range(2019, 2024))
    for tkr in tickers:
        rev0, ni_margin, gross_margin = base.get(tkr, (100e9, 0.15, 0.30))
        for y in years:
            growth = 1 + 0.04 * (y - years[0]) + rng.normal(0, 0.01)
            revenue = rev0 * growth * (1 + rng.normal(0, 0.02))
            gross_profit = revenue * gross_margin * (1 + rng.normal(0, 0.01))
            operating_income = revenue * 0.22 * (1 + rng.normal(0, 0.02))
            net_income = revenue * ni_margin * (1 + rng.normal(0, 0.015))
            total_assets = revenue * 0.75
            equity = revenue * 0.22
            ocf = net_income * 1.15
            rows.append(
                {
                    "ticker": tkr,
                    "year": y,
                    "revenue": revenue,
                    "gross_profit": gross_profit,
                    "operating_income": operating_income,
                    "net_income": net_income,
                    "total_assets": total_assets,
                    "total_equity": equity,
                    "operating_cash_flow": ocf,
                    "source": "synthetic_educational",
                }
            )
    return pd.DataFrame(rows)


def clean_fundamentals(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    d = df.copy()
    for c in [
        "revenue",
        "gross_profit",
        "operating_income",
        "net_income",
        "total_assets",
        "total_equity",
        "operating_cash_flow",
    ]:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors="coerce")
    d["net_margin"] = np.where(d["revenue"] > 0, d["net_income"] / d["revenue"], np.nan)
    d["roe"] = np.where(d["total_equity"] > 0, d["net_income"] / d["total_equity"], np.nan)
    d["gross_margin"] = np.where(d["revenue"] > 0, d["gross_profit"] / d["revenue"], np.nan)
    return d


# ==================== Sidebar ====================
DEFAULT_TICKERS = ("AAPL", "MSFT", "JPM", "WMT", "JNJ")

with st.sidebar:
    st.markdown("## Filters")
    use_live = st.toggle(
        "Use Yahoo Finance (yfinance)",
        value=False,
        disabled=not HAS_YF,
        help="Off by default for demo stability. Turn on for live fundamentals; if download fails, the app uses a small synthetic panel for continuity.",
    )
    tickers_in = st.multiselect(
        "Tickers (US examples)",
        options=list(DEFAULT_TICKERS),
        default=list(DEFAULT_TICKERS),
    )
    if not tickers_in:
        st.warning("Select at least one ticker.")
        st.stop()

    year_lo, year_hi = 2015, date.today().year
    year_range = st.slider("Fiscal year range", year_lo, year_hi, (2018, year_hi), 1)

    st.markdown("---")
    st.caption(
        "Assignment-aligned source: Yahoo Finance via `yfinance` (see README for access date). "
        "Figures are for **educational benchmarking**, not investment advice."
    )

# ==================== Load ====================
tickers_t = tuple(sorted(set(tickers_in)))
if use_live and HAS_YF:
    raw = load_fundamentals_from_yfinance(tickers_t)
    if raw.empty:
        st.info("Live download returned no rows — falling back to synthetic educational data.")
        raw = synthetic_fundamentals(tickers_t)
        data_mode = "synthetic_fallback"
    else:
        data_mode = "yfinance"
else:
    raw = synthetic_fundamentals(tickers_t)
    data_mode = "synthetic"

df = clean_fundamentals(raw)
df = df[df["year"].between(year_range[0], year_range[1])]
df = df[df["ticker"].isin(tickers_in)]

if df.empty:
    st.error("No rows after filters. Widen the year range or adjust tickers.")
    st.stop()

latest_year = int(df["year"].max())
latest = df[df["year"] == latest_year]

# ==================== Header ====================
st.markdown(
    '<div class="main-header">Corporate Financial Reporting & Peer Benchmarking</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-header">Compare revenue, profitability, and simple accounting ratios across peers</div>',
    unsafe_allow_html=True,
)

mode_note = {
    "yfinance": f"Live fundamentals via `yfinance` (access date: **{date.today().isoformat()}**, latest year in view: **{latest_year}**).",
    "synthetic": "Synthetic educational panel (toggle on Yahoo Finance for live data).",
    "synthetic_fallback": "Synthetic fallback after empty live response — check network/ticker symbols.",
}[data_mode]
st.markdown(f'<div class="insight-box">{mode_note}</div>', unsafe_allow_html=True)

# ==================== KPIs ====================
def _fmt_b(x):
    if pd.isna(x):
        return "—"
    return f"${x/1e9:.2f}B"


col1, col2, col3, col4 = st.columns(4)
rev_sum = latest["revenue"].sum()
ni_sum = latest["net_income"].sum()
avg_nm = latest["net_margin"].mean()
avg_roe = latest["roe"].mean()
with col1:
    st.metric("Aggregate revenue (latest year)", _fmt_b(rev_sum))
with col2:
    st.metric("Aggregate net income", _fmt_b(ni_sum))
with col3:
    st.metric("Avg net margin (latest)", f"{avg_nm*100:.1f}%" if pd.notna(avg_nm) else "—")
with col4:
    st.metric("Avg ROE (latest)", f"{avg_roe*100:.1f}%" if pd.notna(avg_roe) else "—")

st.markdown("---")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Income trends", "Peer comparison", "Margins & ROE", "Cash vs profit", "Data & export"]
)

with tab1:
    st.subheader("Revenue and net income trajectories")
    tidy = df.melt(
        id_vars=["ticker", "year"],
        value_vars=["revenue", "net_income"],
        var_name="metric",
        value_name="value",
    )
    tidy["metric"] = tidy["metric"].map({"revenue": "Revenue", "net_income": "Net income"})
    fig = px.line(
        tidy,
        x="year",
        y="value",
        color="ticker",
        facet_col="metric",
        markers=True,
        labels={"value": "USD", "year": "Fiscal year"},
    )
    fig.update_layout(height=420)
    st.plotly_chart(fig, width="stretch")
    st.markdown(
        '<div class="insight-box"><strong>How to read this:</strong> parallel trends show scale; '
        "divergence between revenue and net income highlights cost pressure or tax/one-off items "
        "(line-item detail is available in SEC/annual reports).</div>",
        unsafe_allow_html=True,
    )

with tab2:
    st.subheader(f"Peer ranking — latest available year in range ({latest_year})")
    rank_metric = st.selectbox(
        "Metric",
        ["revenue", "net_income", "operating_income"],
        format_func=lambda x: x.replace("_", " ").title(),
    )
    rdf = latest.sort_values(rank_metric, ascending=False)
    fig_b = px.bar(
        rdf,
        x="ticker",
        y=rank_metric,
        color="ticker",
        labels={rank_metric: "USD"},
        title=rank_metric.replace("_", " ").title(),
    )
    fig_b.update_layout(height=420, showlegend=False)
    st.plotly_chart(fig_b, width="stretch")

    fig_dot = px.scatter(
        latest,
        x="revenue",
        y="net_income",
        size="total_assets",
        color="ticker",
        hover_name="ticker",
        labels={"revenue": "Revenue (USD)", "net_income": "Net income (USD)"},
        title="Size vs profitability (latest year)",
    )
    fig_dot.update_layout(height=420)
    st.plotly_chart(fig_dot, width="stretch")

with tab3:
    st.subheader("Profitability ratios")
    rlong = df.melt(
        id_vars=["ticker", "year"],
        value_vars=["net_margin", "gross_margin", "roe"],
        var_name="ratio",
        value_name="value",
    )
    rlong["ratio"] = rlong["ratio"].str.replace("_", " ").str.title()
    fig_r = px.line(
        rlong,
        x="year",
        y="value",
        color="ticker",
        facet_col="ratio",
        markers=True,
        labels={"value": "Ratio"},
    )
    fig_r.update_yaxes(tickformat=".0%")
    fig_r.update_layout(height=420)
    st.plotly_chart(fig_r, width="stretch")

    st.markdown(
        '<div class="insight-box"><strong>Accounting note:</strong> ROE uses net income / equity; '
        "equity can move with buybacks, dividends, and OCI — interpret changes alongside the balance sheet.</div>",
        unsafe_allow_html=True,
    )

with tab4:
    st.subheader("Operating cash flow vs net income")
    cdf = df.dropna(subset=["operating_cash_flow", "net_income"])
    if cdf.empty:
        st.warning("Cash flow fields missing for this selection — try another ticker set or live data.")
    else:
        fig_c = px.scatter(
            cdf,
            x="net_income",
            y="operating_cash_flow",
            color="ticker",
            size="revenue",
            hover_data=["year"],
            trendline="ols",
            labels={"net_income": "Net income", "operating_cash_flow": "Operating cash flow"},
        )
        fig_c.update_layout(height=450)
        st.plotly_chart(fig_c, width="stretch")

with tab5:
    st.subheader("Data quality & export")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Summary (numeric)**")
        st.dataframe(df.select_dtypes(include="number").describe().round(3), width="stretch")
    with c2:
        st.markdown("**Missing counts (selected panel)**")
        miss = df.isna().sum()
        miss = miss[miss > 0]
        st.dataframe(miss.rename("missing").to_frame(), width="stretch")

    st.dataframe(df.sort_values(["ticker", "year"]), width="stretch", height=360)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered panel (CSV)", csv, "financial_panel_filtered.csv", "text/csv")

st.markdown("---")
st.caption(
    "ACC102 Python Data Product — Corporate Financial Reporting Dashboard | "
    "Not investment advice | Built with Streamlit & Plotly"
)
