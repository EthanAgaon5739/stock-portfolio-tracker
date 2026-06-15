import pandas as pd
from database import get_portfolio, get_transactions, initialize_db
from stock_data import get_current_price, get_company_name


# ─────────────────────────────────────────────
#  GET FULL PORTFOLIO SUMMARY
# ─────────────────────────────────────────────

def get_portfolio_summary():
    """
    Build a full portfolio summary by combining holdings from the database with live prices from Yahoo Finance. Returns a Pandas DataFrame with:
    - Ticker, Company, Shares Owned, Avg Buy Price
    - Current Price, Total Value, Gain/Loss, Gain/Loss %
    """
    holdings = get_portfolio()

    if not holdings:
        print("No holdings found in portfolio.")
        return None
    
    rows = []

    for holding in holdings:
        ticker        = holding["ticker"]
        shares        = holding["shares_owned"]
        avg_buy_price = holding["avg_buy_price"]

        current_price = get_current_price(ticker)
        company       = get_company_name(ticker)

        if current_price is None:
            print(f"Skipping {ticker} - could not fetch current price.")
            continue

        total_cost    = round(avg_buy_price * shares, 2)
        total_value   = round(current_price * shares, 2)
        gain_loss     = round(total_value - total_cost, 2)
        gain_loss_pct = round(((current_price - avg_buy_price) / avg_buy_price) * 100, 2)

        rows.append({
            "Ticker":        ticker,
            "Company":       company,
            "Shares":        shares,
            "Avg Buy Price": f"${avg_buy_price:.2f}",
            "Current Price": f"${current_price:.2f}",
            "Total Value":   f"${total_value:.2f}",
            "Gain/Loss":     f"${gain_loss:.2f}",
            "Gain/Loss %":   f"{gain_loss_pct:.2f}%",
            # Raw values for calculations
            "_total_value":   total_value,
            "_gain_loss":     gain_loss,
            "_gain_loss_pct": gain_loss_pct,
        })

    df = pd.DataFrame(rows)
    return df


# ─────────────────────────────────────────────
#  GET TOTAL PORTFOLIO VALUE
# ─────────────────────────────────────────────

def get_total_portfolio_value():
    """
    Return the toal current market value of the entire portfolio.
    """
    df = get_portfolio_summary()

    if df is None or df.empty:
        return 0.0
    
    total = df["_total_value"].sum()
    return round(total, 2)


# ─────────────────────────────────────────────
#  GET TOTAL GAIN/LOSS
# ─────────────────────────────────────────────

def get_total_gain_loss():
    """
    Return the total gain or loss across the entire portfolio in dollars.
    """
    df = get_portfolio_summary()

    if df is None or df.empty:
        return 0.0
    
    total = df["_gain_loss"].sum()
    return round(total, 2)


# ─────────────────────────────────────────────
#  GET PORTFOLIO ALLOCATION
# ─────────────────────────────────────────────

def get_portfolio_allocation():
    """
    Calculate what precentage of the portofolio each stock represents.
    
    Returns a DataFrame with Ticker, Value, and Allocation % columns.
    Useful for building a pie chart in the dashboard.
    """
    df = get_portfolio_summary()

    if df is None or df.empty:
        return None
    
    total_value = df["_total_value"].sum()

    allocation = df[["Ticker", "Company", "_total_value",]].copy()
    allocation.columns = ["Ticker", "Company", "Value"]
    allocation["Allocation %"] = ((allocation["Value"] / total_value) * 100).round(2)
    allocation["Value"] = allocation["Value"].apply(lambda x: f"${x:.2f}")

    return allocation


# ─────────────────────────────────────────────
#  GET TRANSACTION HISTORY
# ─────────────────────────────────────────────

def get_transaction_history(ticker: str = None):
    """
    Return a clean DataFrame of all transactions.
    Optionally filter by ticker.
    """
    transactions = get_transactions(ticker)

    if not transactions:
        return None
    
    rows = []
    for t in transactions:
        rows.append({
            "Date":   t["date"],
            "Ticker": t["ticker"],
            "Type":   t["type"],
            "Shares": t["shares"],
            "Price":  f"${t['price']:.2f}",
            "Total":  f"${t['shares'] * t['price']:.2f}",
        })

    df = pd.DataFrame(rows)
    return df


# ─────────────────────────────────────────────
#  PRINT PORTFOLIO TO TERMINAL
# ─────────────────────────────────────────────

def print_portfolio():
    """
    Print a clean portfolio summary table to the terminal.
    """
    df = get_portfolio_summary()

    if df is None or df.empty:
        print("Your portfolio is empty.")
        return
    
    display_cols = ["Ticker", "Company", "Shares", "Avg Buy Price", "Current Price", "Total Value", "Gain/Loss", "Gain/Loss %"]

    print("\n" +  "=" * 80)
    print("  STOCK PORTFOLIO SUMMARY")
    print("=" * 80)
    print(f"  Total Portfolio Value : ${get_total_portfolio_value():,.2f}")
    print(f"  Total Gain / Loss     : ${get_total_gain_loss():,.2f}")
    print("=" * 80 + "\n")


# ─────────────────────────────────────────────
#  ENTRY POINT — quick test
# ─────────────────────────────────────────────

if __name__ == "__main__":
    from database import initialize_db, add_transaction, add_stock
    from stock_data import get_current_price, get_company_name

    initialize_db()

    test_stocks = {
        "AAPL": "Apple Inc.",
        "MSFT": "Microsoft Corporation",
        "JPM":  "JPMorgan Chase & Co.",
        "V":    "Visa Inc."
    }

    print("Adding test transactions...")
    for ticker,company in test_stocks.items():
        add_stock(ticker, company)
        price = get_current_price(ticker)
        if price:
            add_transaction(ticker, "BUY", 10, price)
            print(f"  Bought 10 shares of {ticker} at ${price}")

    # Print the full portfolio summary
    print_portfolio()

    # Print allocation
    print("\n--- Portfolio Allocation ---")
    allocation = get_portfolio_allocation()
    if allocation is not None:
        print(allocation.to_string(index=False))

    # Print transaction history
    print("\n--- Transaction History ---")
    history = get_transaction_history()
    if history is not None:
        print(history.to_string(index=False))

