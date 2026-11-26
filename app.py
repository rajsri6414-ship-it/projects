"""Streamlit dashboard - the deployable web version of the Power BI dashboard.

Run locally:   streamlit run app.py
Deploy:        Streamlit Community Cloud (see README.md)
"""
import pandas as pd
import plotly.express as px
import streamlit as st

from src import metrics

st.set_page_config(page_title="Expense Tracker & Budget Dashboard",
                   page_icon="💰", layout="wide")


@st.cache_data
def load():
    return metrics.load_processed()


df_all, budgets_all = load()

st.title("💰 Personal Expense Tracker & Budget Dashboard")
st.caption("Python + Oracle SQL + Power BI project. This web dashboard reads the cleaned data "
           "produced by the Python pipeline.")

# ---------------------------------------------------------------- slicers
st.sidebar.header("Slicers")
months = sorted(df_all["month_key"].unique())
categories = sorted(df_all["category"].unique())
modes = sorted(df_all["payment_mode"].unique())

sel_months = st.sidebar.multiselect("Month", months, default=months)
sel_cats = st.sidebar.multiselect("Category", categories, default=categories)
sel_modes = st.sidebar.multiselect("Payment mode", modes, default=modes)

base = df_all[df_all["month_key"].isin(sel_months) & df_all["category"].isin(sel_cats)]
df = base[base["payment_mode"].isin(sel_modes)]                  # spend views
budgets = budgets_all[budgets_all["month_key"].isin(sel_months)
                      & budgets_all["category"].isin(sel_cats)]  # budget views

if df.empty:
    st.warning("No transactions match the selected slicers.")
    st.stop()

# -------------------------------------------------------------- KPI cards
k = metrics.kpis(df, budgets)
bud_kpi = metrics.kpis(base, budgets)          # breaches ignore the payment-mode slicer

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Spend (net)", f"₹{k['total_spend']:,.0f}")
c2.metric("Gross Spend", f"₹{k['gross_spend']:,.0f}")
c3.metric("Total Refunds", f"₹{k['total_refunds']:,.0f}")
c4.metric("Avg Monthly Spend", f"₹{k['avg_monthly_spend']:,.0f}")
c5.metric("Top Category", k["top_category"])
c6.metric("Budget Breaches", bud_kpi["budget_breaches"])
st.caption("Budget breaches use all payment modes (a budget belongs to the category, "
           "not to the payment method).")

tab_overview, tab_budget, tab_drill, tab_data = st.tabs(
    ["Overview", "Budget vs Actual", "Drill-down", "Transactions"])

# --------------------------------------------------------------- overview
with tab_overview:
    left, right = st.columns(2)

    by_cat = (df.groupby("category", as_index=False)["amount"].sum()
                .query("amount > 0").sort_values("amount", ascending=False))
    fig_pie = px.pie(by_cat, names="category", values="amount", hole=0.45,
                     title="Spend by category")
    left.plotly_chart(fig_pie, use_container_width=True)

    trend = df.groupby("month_key", as_index=False)["amount"].sum()
    fig_line = px.line(trend, x="month_key", y="amount", markers=True,
                       title="Monthly spend trend",
                       labels={"month_key": "Month", "amount": "Net spend (₹)"})
    right.plotly_chart(fig_line, use_container_width=True)

    mode = df.groupby("payment_mode", as_index=False)["amount"].sum()
    fig_mode = px.bar(mode, x="payment_mode", y="amount", title="Spend by payment mode",
                      labels={"payment_mode": "Payment mode", "amount": "Net spend (₹)"})
    st.plotly_chart(fig_mode, use_container_width=True)

# ------------------------------------------------------- budget vs actual
with tab_budget:
    bva = metrics.budget_vs_actual(base, budgets)
    agg = bva.groupby("category", as_index=False)[["budget_amount", "spent"]].sum()
    melted = agg.melt(id_vars="category", value_vars=["budget_amount", "spent"],
                      var_name="type", value_name="amount")
    fig_bva = px.bar(melted, x="category", y="amount", color="type", barmode="group",
                     title="Budget vs actual (selected months)")
    st.plotly_chart(fig_bva, use_container_width=True)

    st.subheader("Budget breaches")
    br = metrics.breaches(base, budgets)
    if br.empty:
        st.success("No budget breaches for the selected slicers. 🎉")
    else:
        st.dataframe(br, use_container_width=True, hide_index=True)

# --------------------------------------------------------------- drill-down
with tab_drill:
    st.markdown("**Month → Day**")
    pick_month = st.selectbox("Choose a month", sorted(df["month_key"].unique()))
    month_df = df[df["month_key"] == pick_month]
    daily = month_df.groupby("date", as_index=False)["amount"].sum()
    st.plotly_chart(px.bar(daily, x="date", y="amount",
                           title=f"Daily spend - {pick_month}"),
                    use_container_width=True)

    st.markdown("**Category → Description**")
    pick_cat = st.selectbox("Choose a category", sorted(df["category"].unique()))
    cat_df = (df[df["category"] == pick_cat]
              .groupby("description")
              .agg(total_spend=("amount", "sum"), transactions=("amount", "count"))
              .reset_index()
              .sort_values("total_spend", ascending=False))
    st.dataframe(cat_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------- transactions
with tab_data:
    show = df.sort_values("date", ascending=False)[
        ["expense_id", "date", "category", "description", "amount", "payment_mode", "is_refund"]]
    st.dataframe(show, use_container_width=True, hide_index=True)
    st.download_button("Download filtered data (CSV)",
                       show.to_csv(index=False).encode("utf-8"),
                       file_name="expenses_filtered.csv", mime="text/csv")
