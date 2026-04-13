"""Streamlit frontend for expense tracker with a clean premium UI."""

from datetime import datetime
from collections import defaultdict
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


st.set_page_config(
    page_title="Expense Tracker",
    page_icon="◦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

API_BASE_URL = "http://localhost:8000"

if "transactions" not in st.session_state:
    st.session_state.transactions = []
if "summary" not in st.session_state:
    st.session_state.summary = None
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


def get_transaction_type(transaction: dict) -> str:
    """Read type from either API shape: type or transaction_type."""
    return str(transaction.get("type") or transaction.get("transaction_type") or "").lower()


st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Manrope', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.stApp {
    background:
        radial-gradient(1100px 600px at 15% -10%, #ffe7d1 0%, rgba(255, 231, 209, 0) 60%),
        radial-gradient(900px 500px at 100% 0%, #d7ebff 0%, rgba(215, 235, 255, 0) 60%),
        #f7f8fa;
}

.block-container {
    max-width: 1180px;
    padding-top: 2.2rem;
    padding-bottom: 2.2rem;
}

h1 {
    color: #14181f !important;
    font-size: 3rem !important;
    line-height: 1.05 !important;
    letter-spacing: -0.03em !important;
    font-weight: 800 !important;
    margin-bottom: 0.25rem !important;
}

h2 {
    color: #171c24 !important;
    font-size: 1.4rem !important;
    letter-spacing: -0.02em !important;
    font-weight: 750 !important;
    margin-bottom: 0.6rem !important;
}

.subhead {
    color: #586273;
    font-size: 1rem;
    font-weight: 500;
    margin-bottom: 1.2rem;
}

.panel {
    background: rgba(255, 255, 255, 0.72);
    border: 1px solid rgba(20, 24, 31, 0.08);
    border-radius: 20px;
    box-shadow: 0 12px 40px rgba(17, 24, 39, 0.08);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    padding: 1.2rem;
}

.summary-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    margin: 0.5rem 0 1.1rem;
}

.summary-card {
    position: relative;
    background: linear-gradient(180deg, #f6f8fb 0%, #edf1f6 100%);
    border: 1px solid #d7e0ea;
    border-radius: 18px;
    min-height: 150px;
    padding: 1.45rem 1.6rem;
    overflow: hidden;
}

.summary-card::after {
    content: "";
    position: absolute;
    width: 120px;
    height: 120px;
    border-radius: 50%;
    top: -38px;
    right: -22px;
    background: rgba(255, 255, 255, 0.35);
}

.summary-title {
    position: relative;
    z-index: 1;
    color: #111827;
    font-weight: 800;
    font-size: 1.05rem;
    margin-bottom: 0.9rem;
}

.summary-value {
    position: relative;
    z-index: 1;
    font-weight: 800;
    letter-spacing: -0.02em;
    font-size: 2.1rem;
}

.value-income {
    color: #05835f;
}

.value-expense {
    color: #bd1f1f;
}

.value-net {
    color: #1268a4;
}

.net-bar {
    position: relative;
    z-index: 1;
    margin-top: 1rem;
    height: 12px;
    border-radius: 999px;
    background: #d3dde7;
}

[data-testid="metric-container"] {
    background: rgba(255, 255, 255, 0.82);
    border: 1px solid rgba(20, 24, 31, 0.08);
    border-radius: 18px;
    box-shadow: 0 8px 24px rgba(17, 24, 39, 0.06);
    padding: 1rem 1.1rem;
}

[data-testid="metric-container"] label {
    color: #5e6776 !important;
    font-weight: 600 !important;
}

[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #0f141c !important;
    font-weight: 800 !important;
}

.stButton > button {
    border-radius: 12px;
    border: 1px solid rgba(20, 24, 31, 0.15);
    background: linear-gradient(180deg, #ffffff 0%, #f5f7fb 100%);
    color: #111827;
    font-weight: 700;
    transition: all .2s ease;
}

.stButton > button:hover {
    border-color: rgba(13, 110, 253, 0.45);
    box-shadow: 0 8px 22px rgba(13, 110, 253, 0.14);
    color: #0c4db3;
}

.nav-active > button {
    background: linear-gradient(135deg, #0f62fe 0%, #327cff 100%) !important;
    color: #ffffff !important;
    border-color: transparent !important;
}

.stTextInput input,
.stNumberInput input,
.stSelectbox [data-baseweb="select"] {
    border-radius: 12px !important;
}

[data-testid="stDataFrame"] {
    border-radius: 14px;
    border: 1px solid rgba(20, 24, 31, 0.1);
    overflow: hidden;
}

.footer-note {
    text-align: center;
    color: #657183;
    font-size: 0.92rem;
    margin-top: 1rem;
}

@media (max-width: 900px) {
    .block-container {
        padding-top: 1.4rem;
    }

    h1 {
        font-size: 2.25rem !important;
    }

    .summary-grid {
        grid-template-columns: 1fr;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


def fetch_transactions() -> None:
    try:
        response = requests.get(f"{API_BASE_URL}/transactions", timeout=8)
        if response.status_code == 200:
            transactions = response.json()
            for transaction in transactions:
                if "type" not in transaction and "transaction_type" in transaction:
                    transaction["type"] = transaction["transaction_type"]
            st.session_state.transactions = transactions
        else:
            st.error("Could not load transactions.")
    except Exception:
        st.error("Backend not reachable at http://localhost:8000.")


def fetch_summary() -> None:
    try:
        response = requests.get(f"{API_BASE_URL}/summary", timeout=8)
        if response.status_code == 200:
            st.session_state.summary = response.json()
        else:
            st.error("Could not load summary.")
    except Exception:
        st.error("Backend not reachable at http://localhost:8000.")


def add_manual_transaction(date: str, description: str, amount: float, trans_type: str) -> bool:
    if not description.strip():
        st.warning("Please enter a description.")
        return False
    if amount <= 0:
        st.warning("Amount must be greater than 0.")
        return False

    payload = {
        "date": date,
        "description": description,
        "amount": float(amount),
        "type": trans_type.lower(),
    }

    try:
        response = requests.post(f"{API_BASE_URL}/transaction", json=payload, timeout=10)
        if response.status_code in (200, 201):
            st.success("Transaction added.")
            fetch_transactions()
            fetch_summary()
            return True

        error_detail = "Failed to add transaction."
        try:
            error_detail = response.json().get("detail", error_detail)
        except Exception:
            pass
        st.error(error_detail)
        return False
    except Exception as exc:
        st.error(f"Request failed: {exc}")
        return False


def upload_csv(uploaded_file) -> bool:
    try:
        if hasattr(uploaded_file, "getvalue"):
            file_name = getattr(uploaded_file, "name", "transactions.csv")
            file_bytes = uploaded_file.getvalue()
        else:
            file_name = "transactions.csv"
            file_bytes = uploaded_file

        response = requests.post(
            f"{API_BASE_URL}/upload",
            files={"file": (file_name, file_bytes, "text/csv")},
            timeout=20,
        )
        if response.status_code == 200:
            data = response.json()
            imported = data.get("count", 0)
            skipped = data.get("skipped", 0)
            st.success(f"Imported {imported} transactions. Skipped {skipped} invalid rows.")
            fetch_transactions()
            fetch_summary()
            return True

        error_detail = "Import failed."
        try:
            error_detail = response.json().get("detail", error_detail)
        except Exception:
            pass
        st.error(error_detail)
        return False
    except Exception as exc:
        st.error(f"Request failed: {exc}")
        return False


def clear_all_data() -> bool:
    try:
        response = requests.delete(f"{API_BASE_URL}/transactions", timeout=15)
        if response.status_code == 200:
            data = response.json()
            st.success(f"Removed {data.get('deleted', 0)} transactions.")
            fetch_transactions()
            fetch_summary()
            return True

        error_detail = "Failed to remove old data."
        try:
            error_detail = response.json().get("detail", error_detail)
        except Exception:
            pass
        st.error(error_detail)
        return False
    except Exception as exc:
        st.error(f"Request failed: {exc}")
        return False


def find_local_sample_csv() -> Path | None:
    candidates = [
        Path("/Users/ayushsharawat/Desktop/Desktop - Ayush's MacBook Air/HCL/data/sample-transactions.csv"),
        Path("/Users/ayushsharawat/Desktop/Desktop - Ayush’s MacBook Air/HCL/data/sample-transactions.csv"),
        Path(__file__).resolve().parents[1] / "data" / "sample-transactions.csv",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def format_inr(value: float) -> str:
    return f"₹{value:,.2f}"


fetch_transactions()
fetch_summary()

hero_left, hero_right = st.columns([0.85, 0.15])
with hero_left:
    st.markdown("# Smart Expense")
    st.markdown('<div class="subhead">Simple finances. Strong insights. Beautiful clarity.</div>', unsafe_allow_html=True)
with hero_right:
    if st.button("Refresh", use_container_width=True):
        fetch_transactions()
        fetch_summary()
        st.rerun()

nav_cols = st.columns(4)
labels = ["Dashboard", "Transactions", "Analytics", "Upload"]
keys = ["nav_dash", "nav_tx", "nav_ana", "nav_up"]

for col, label, key in zip(nav_cols, labels, keys):
    with col:
        btn_type = "primary" if st.session_state.page == label else "secondary"
        if st.button(label, key=key, use_container_width=True, type=btn_type):
            st.session_state.page = label
            st.rerun()

st.markdown("<div class='panel'>", unsafe_allow_html=True)

if st.session_state.page == "Dashboard":
    summary = st.session_state.summary

    st.markdown("### Data Reset")
    reset_col1, reset_col2 = st.columns([0.7, 0.3])
    with reset_col1:
        confirm_clear_dashboard = st.checkbox("Confirm remove all old data", key="confirm_clear_dashboard")
    with reset_col2:
        if st.button("Remove All Data", use_container_width=True, type="secondary", key="remove_all_dashboard"):
            if confirm_clear_dashboard:
                clear_all_data()
                st.rerun()
            else:
                st.warning("Please check confirmation before removing data.")

    if not summary:
        st.info("No summary data yet.")
    else:
        total_income = summary["total_income"]
        total_expenses = summary["total_expenses"]
        net_balance = total_income - total_expenses
        spend_rate = (total_expenses / total_income * 100) if total_income > 0 else 0

        st.markdown(
            f"""
            <div class=\"summary-grid\"> 
                <div class=\"summary-card\"> 
                    <div class=\"summary-title\">Total Income</div>
                    <div class=\"summary-value value-income\">{format_inr(total_income)}</div>
                </div>
                <div class=\"summary-card\"> 
                    <div class=\"summary-title\">Total Expenses</div>
                    <div class=\"summary-value value-expense\">{format_inr(total_expenses)}</div>
                </div>
                <div class=\"summary-card\"> 
                    <div class=\"summary-title\">Net Balance</div>
                    <div class=\"summary-value value-net\">{format_inr(net_balance)}</div>
                    <div class=\"net-bar\"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption(f"Spend Rate: {spend_rate:.0f}%")

        st.markdown("## Overview")
        breakdown = summary.get("category_breakdown", [])
        if breakdown:
            df_breakdown = pd.DataFrame(breakdown)
            left, right = st.columns(2)

            with left:
                fig_pie = px.pie(
                    df_breakdown,
                    values="total",
                    names="category",
                    hole=0.55,
                    color_discrete_sequence=[
                        "#2166ff",
                        "#40b3ff",
                        "#47d7ac",
                        "#ff9f43",
                        "#ff6b6b",
                        "#9b6bff",
                        "#5d7092",
                    ],
                )
                fig_pie.update_layout(
                    height=380,
                    margin=dict(l=0, r=0, t=8, b=0),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(size=12),
                )
                st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})

            with right:
                df_bar = df_breakdown.sort_values("total", ascending=True)
                fig_bar = px.bar(
                    df_bar,
                    x="total",
                    y="category",
                    orientation="h",
                    color="total",
                    color_continuous_scale="blues",
                )
                fig_bar.update_layout(
                    height=380,
                    margin=dict(l=0, r=0, t=8, b=0),
                    showlegend=False,
                    coloraxis_showscale=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})

elif st.session_state.page == "Transactions":
    st.markdown("## Add Transaction")

    in1, in2 = st.columns(2)
    with in1:
        trans_date = st.date_input("Date", value=datetime.now())
        amount = st.number_input("Amount", min_value=0.01, value=0.01, step=0.01)
    with in2:
        description = st.text_input("Description", placeholder="Grocery, Uber, Salary...")
        trans_type = st.selectbox("Type", ["Debit", "Credit"])

    if st.button("Save Transaction", use_container_width=True):
        add_manual_transaction(trans_date.strftime("%Y-%m-%d"), description, amount, trans_type)

    st.markdown("## Recent")
    tx = st.session_state.transactions
    if tx:
        df = pd.DataFrame(
            [
                {
                    "Date": t["date"],
                    "Description": t["description"],
                    "Category": t["category"],
                    "Type": get_transaction_type(t).capitalize(),
                    "Amount": f"Rs {t['amount']:,.2f}",
                }
                for t in sorted(tx, key=lambda x: x["date"], reverse=True)
            ]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No transactions yet.")

elif st.session_state.page == "Analytics":
    st.markdown("## Trends")
    tx = st.session_state.transactions
    summary = st.session_state.summary

    if tx and summary:
        date_groups = defaultdict(float)
        for item in tx:
            if get_transaction_type(item) == "debit":
                date_groups[item["date"]] -= item["amount"]
            else:
                date_groups[item["date"]] += item["amount"]

        if date_groups:
            df_timeline = pd.DataFrame(list(date_groups.items()), columns=["Date", "Delta"])
            df_timeline["Date"] = pd.to_datetime(df_timeline["Date"])
            df_timeline = df_timeline.sort_values("Date")
            df_timeline["Balance"] = df_timeline["Delta"].cumsum()

            left, right = st.columns(2)
            with left:
                line = px.line(df_timeline, x="Date", y="Balance", markers=True)
                line.update_traces(line=dict(color="#1f5fff", width=3))
                line.update_layout(
                    height=360,
                    margin=dict(l=0, r=0, t=8, b=0),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(line, use_container_width=True, config={"displayModeBar": False})

            with right:
                top = pd.DataFrame(summary.get("category_breakdown", [])).sort_values("total", ascending=False).head(5)
                if not top.empty:
                    bar = px.bar(top, x="category", y="total", color="total", color_continuous_scale="teal")
                    bar.update_layout(
                        height=360,
                        margin=dict(l=0, r=0, t=8, b=0),
                        showlegend=False,
                        coloraxis_showscale=False,
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                    )
                    st.plotly_chart(bar, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Not enough data to show analytics yet.")

else:
    st.markdown("## Import CSV")
    st.caption("Columns: date, description, amount, type")

    sample_csv_path = find_local_sample_csv()
    if sample_csv_path is not None:
        col_sample_info, col_sample_btn = st.columns([0.7, 0.3])
        with col_sample_info:
            st.info(f"Sample data detected: {sample_csv_path}")
        with col_sample_btn:
            if st.button("Use Sample Data", use_container_width=True):
                with open(sample_csv_path, "rb") as sample_file:
                    upload_csv(sample_file.read())
                st.rerun()

    uploaded_file = st.file_uploader("Select CSV", type=["csv"])
    if uploaded_file is not None:
        preview = pd.read_csv(uploaded_file)

        c1, c2 = st.columns([0.7, 0.3])
        with c1:
            st.dataframe(preview.head(10), use_container_width=True, hide_index=True)
        with c2:
            st.metric("Rows", len(preview))
            st.metric("Columns", len(preview.columns))

        if st.button("Import CSV", use_container_width=True):
            uploaded_file.seek(0)
            upload_csv(uploaded_file)

st.markdown("</div>", unsafe_allow_html=True)
st.markdown('<div class="footer-note">Designed for clarity and speed</div>', unsafe_allow_html=True)
