import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from database import initialize_db, add_transaction, add_stock
from stock_data import get_current_price, get_company_name, get_historical_data, refresh_and_save_prices
from portfolio import get_portfolio_summary, get_total_portfolio_value, get_total_gain_loss, get_portfolio_allocation, get_transaction_history
from alerts import create_alert, check_alerts, get_alerts_df

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Stock Portfolio Tracker",
    page_icon ="📈",
    layout="wide"
)

initialize_db()


# ─────────────────────────────────────────────
#  SIDEBAR NAVIGATION
# ─────────────────────────────────────────────

st.sidebar.title("📈 Stock Tracker")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate",
    ["🏠 Dashboard", "💼 Portfolio", "🔔 Alerts", "📊 Stock Charts", "📝 Transactions"]
)


# ─────────────────────────────────────────────
#  HELPER — Colored metric
# ─────────────────────────────────────────────

def color_value(value: float):
    if value > 0:
        return f"🟢 +${value:,.2f}"
    elif value < 0:
        return f"🔴 -${abs(value):,.2f}"
    else:
        return f"⚪ $0.00"
    
# ════════════════════════════════════════════
#  PAGE 1 — DASHBOARD
# ════════════════════════════════════════════

if page == "🏠 Dashboard":
    st.title("📈 Stock Portfolio Tracker")
    st.markdown("Welcome to your personal stock portfolio dashboard.")
    st.markdown("---")

    # Refresh prices button
    if st.button("🔄 Refresh Live Prices"):
        summary = get_portfolio_summary()
        if summary is not None and not summary.empty:
            tickers = summary["Ticker"].tolist()
            refresh_and_save_prices(tickers)
            st.success("Prices refreshed!")
        else:
            st.info("No holdings to refresh.")

    # Top metrics
    total_value    = get_total_portfolio_value()
    total_gain_loss = get_total_gain_loss()

    col1, col2, col3 = st.columns(3)
    col1.metric("💰 Total Portfolio Value", f"${total_value:,.2f}")
    col2.metric("📈 Total Gain / Loss", color_value(total_gain_loss))
    summary = get_portfolio_summary()
    num_stocks = len(summary) if summary is not None else 0
    col3.metric("📊 Stocks Held", num_stocks)

    st.markdown("---")

    # Portfolio allocation pie chart
    st.subheader("📊 Portfolio Allocation")
    allocation = get_portfolio_allocation()
    if allocation is not None and not allocation.empty:
        fig = px.pie(
            allocation,
            names="Ticker",
            values="Allocation %",
            title="Portfolio Allocation by Stock",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No holdings yet. Add stocks in the Portfolio page.")

    # Active alerts summary
    st.markdown("---")
    st.subheader("🔔 Active Alerts")
    alerts_df = get_alerts_df()
    if alerts_df is not None:
        active = alerts_df[alerts_df["Status"] == "🟡 Active"]
        if not active.empty:
            st.dataframe(active, use_container_width=True)
        else:
            st.info("No active alerts.")
    else:
        st.info("No alerts set yet.")
# ════════════════════════════════════════════
#  PAGE 2 — PORTFOLIO
# ════════════════════════════════════════════

elif page == "💼 Portfolio":
    st.title("💼 My Portfolio")
    st.markdown("---")

    st.subheader("➕ Add a Stock")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        new_ticker = st.text_input("Ticker Symbol", placeholder="e.g. AAPL").upper()
    with col2:
        transaction_type = st.selectbox("Transaction Type", ["BUY", "SELL"])
    with col3:
        shares = st.number_input("Number of Shares", min_value=0.01, step=0.01)
    with col4:
        use_live_price = st.checkbox("Use Live Price", value=True)
        if not use_live_price:
            manual_price = st.number_input("Manual price ($)", min_value=0.01, step=0.01)

    if st.button("Submit Transaction"):
        if new_ticker:
            price = get_current_price(new_ticker) if use_live_price else manual_price
            if price:
                company = get_company_name(new_ticker)
                add_stock(new_ticker, company)
                try:
                    add_transaction(new_ticker, transaction_type, shares, price)
                    st.success(f"✅ {transaction_type} {shares} shares of {new_ticker} at ${price:.2f}")
                except ValueError as e:
                    st.error(str(e))
            else:
                st.error(f"Could not fetch price for {new_ticker}. Check the ticker symbol.")
        else:
            st.warning("Please enter a ticker symbol.")
    
    st.markdown("---")

    st.subheader("📋 Current Holdings")
    summary = get_portfolio_summary()

    if summary is not None and not summary.empty:
        display_cols = ["Ticker", "Company", "Shares", "Avg Buy Price",
                        "Current Price", "Total Value", "Gain/Loss", "Gain/Loss %"]
        st.dataframe(summary[display_cols], use_container_width=True)

        col1, col2 = st.columns(2)
        col1.metric("💰 Total Value", f"${get_total_portfolio_value():,.2f}")
        col2.metric("📈 Total Gain/Loss", color_value(get_total_gain_loss()))

    else:
        st.info("Your Portfolio is empty. Add a stock above to get started!")


# ════════════════════════════════════════════
#  PAGE 3 — ALERTS
# ════════════════════════════════════════════

elif page == "🔔 Alerts":
    st.title("🔔 Price Alerts")
    st.markdown("---")

    st.subheader("➕ Create a New Alert")
    col1, col2, col3 = st.columns(3)
    with col1:
        alert_ticker = st.text_input("Ticker Symbol", placeholder= "e.g. AAPL").upper()
    with col2:
        alert_type = st.selectbox("Alert Type", ["ABOVE", "BELOW"])
    with col3:
        target_price = st.number_input("Target Price ($)", min_value=0.01, step=0.01)

    if st.button("Set Alert"):
        if alert_ticker:
            create_alert(alert_ticker, alert_type, target_price)
            st.success(f"✅ Alert set: Notfiy when {alert_ticker} goes {alert_type} ${target_price:.2f}")
        else:
            st.warning("Please enter a ticker symbol.")
    
    st.markdown("---")

    if st.button("🔍 Check Alerts Now"):
        triggered = check_alerts()
        if triggered:
            for msg in triggered:
                st.warning(msg)
        else:
            st.info("No alerts triggered at current prices.")
    
    st.markdown("---")

    st.subheader("📋 All Alerts")
    alerts_df = get_alerts_df()
    if alerts_df is not None and not alerts_df.empty:
        st.dataframe(alerts_df, use_container_width=True)
    else:
        st.info("No alerts created yet.")


# ════════════════════════════════════════════
#  PAGE 4 — STOCK CHARTS
# ════════════════════════════════════════════

elif page == "📊 Stock Charts":
    st.title("📊 Stock Charts")
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        chart_ticker = st.text_input("Enter Ticker", placeholder = "e.g. AAPL").upper()
    with col2:
        period = st.selectbox("Time Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"])

    if st.button("Load Chart"):
        if chart_ticker:
            with st.spinner(f"Fetching data for {chart_ticker}..."):
                df = get_historical_data(chart_ticker, period)
            
            if df is not None and not df.empty:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df["Date"],
                    y=df["Close"],
                    mode="lines",
                    name=chart_ticker,
                    line=dict(color="#00C49F", width= 2),
                ))
                fig.update_layout(
                    title=f"{chart_ticker} - Price History ({period})",
                    xaxis_title="Date",
                    yaxis_title="Price (USD)",
                    hovermode="x unified",
                    template="plotly_dark",
                    height=500
                )
                st.plotly_chart(fig)

                st.markdown("---")
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Latest Price",  f"${df['Close'].iloc[-1]:,.2f}")
                col2.metric("Highest Price", f"${df['Close'].max():,.2f}")
                col3.metric("Lowest Price",  f"${df["Close"].min():,.2f}")
                col4.metric("Avg Price",     f"${df['Close'].mean():,.2f}")
            else:
                st.error(f"Could not fetch data for {chart_ticker}. Check for ticker symbol.")
        else:
            st.warning("Please enter a ticker symbol.")


# ════════════════════════════════════════════
#  PAGE 5 — TRANSACTIONS
# ════════════════════════════════════════════

elif page == "📝 Transactions":
    st.title("📝 Transaction History")
    st.markdown("---")

    filter_ticker = st.text_input("Filter by ticker (leave blank for all)", placeholder="e.g. AAPL").upper()

    history = get_transaction_history(filter_ticker if filter_ticker else None)

    if history is not None and not history.empty:
        st.dataframe(history, use_container_width=True)
        st.markdown(f"**Total transactions:** {len(history)}")
    else:
        st.info("No transactions found.")
