import yfinance as yf
import pandas as pd
from database import save_price, add_stock

# ─────────────────────────────────────────────
#  GET CURRENT STOCK PRICE
# ─────────────────────────────────────────────

def get_current_price(ticker: str):
    """ Fetch the current (live) price of a stock. Returns the price as a float, or None if the ticker is invalid. """
    try:
        stock = yf.Ticker(ticker.upper())
        data = stock.history(period = "1d")

        if data.empty:
            print(f"Could not find data for ticker: {ticker}")
            return None
        
        price = round(data["Close"].iloc[-1],2)
        return price
    
    except Exception as e:
        print(f"Error fetching price for {ticker}: {e}")
        return None
    

# ─────────────────────────────────────────────
#  GET COMPANY NAME
# ─────────────────────────────────────────────

def get_company_name(ticker: str):
    """Fetch the full company name for a given ticker. Returns the name as a string, or the ticker itself if not found."""
    try:
        stock = yf.Ticker(ticker.upper())
        info = stock.info
        return info.get("longname", ticker.upper())
    
    except Exception as e:
        print(f"Error in fteching company name for {ticker}: {e}")
        return ticker.upper()
    

# ─────────────────────────────────────────────
#  GET HISTORICAL PRICE DATA
# ─────────────────────────────────────────────

def get_historical_data(ticker: str, period: str = "6mo"):
    """
    Fetch historical closing prices for a stock.

    Period options:
        "1mo"  = last 1 month
        "3mo"  = last 3 months
        "6mo"  = last 6 months (default)
        "1y"   = last 1 year
        "2y"   = last 2 years
        "5y"   = last 5 years

    Returns a Pandas DataFrame with Date and Close columns.
    """
    try:
        stock = yf.Ticker(ticker.upper())
        data = stock.history(period = period)

        if data.empty:
            print(f"No historical data found for {ticker}")
            return None
        
        # Keep only the closing price and reset index for clean DataFrame
        df = data[["Close"]].reset_index()
        df.columns = ["Date", "Close"]
        df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None) #remove timzeone
        df["Close"] = df["Close"].round(2)
        
        return df
    
    except Exception as e:
        print(f"Error fetching historical data for {ticker}: {e}")
        return None
    

# ─────────────────────────────────────────────
#  GET STOCK SUMMARY INFO
# ─────────────────────────────────────────────

def get_stock_info(ticker: str):
    """
    Fetch a summary of key stock details including:
    - Company name
    - Current price
    - 52 week high/low
    - Market cap
    - P/E ratio
    - Dividend yield

    Returns a dictionary of info.
    """
    try:
        stock = yf.Ticker(ticker.upper())
        info = stock.info

        summary = {
            "Company":        info.get("longName", "N/A"),
            "Ticker":         ticker.upper(),
            "Current Price":  info.get("currentPrice", "N/A"),
            "52W High":       info.get("fiftyTwoWeekHigh", "N/A"),
            "52W Low":        info.get("fiftyTwoWeekLow", "N/A"),
            "Market Cap":     info.get("marketCap", "N/A"),
            "P/E Ratio":      info.get("trailingPE", "N/A"),
            "Dividend Yield": info.get("dividendYield", "N/A"),
        }

        return summary
    
    except Exception as e:
        print(f"Error fetching stock info for {ticker}: {e}")
        return None


# ─────────────────────────────────────────────
#  REFRESH PRICES & SAVE TO DATABASE
# ─────────────────────────────────────────────

def refresh_and_save_prices(tickers: list):
    """
    Loop through a list of tickers, fetch the current price,
    and save each one to the price_history table in the database.

    Also ensures each ticker exists in the stocks table.
    """
    results = {}

    for ticker in tickers:
        ticker = ticker.upper()
        price = get_current_price(ticker)

        if price is not None:
            company = get_company_name(ticker)
            add_stock(ticker,company)       # make sure it's in the stocks table
            save_price(ticker, price)       # save snapshot to price_history
            results[ticker] = price
            print(f"{ticker} ({company}): ${price}")
        else:
            print(f"Skipping {ticker} - could not fetch price.")
    
    return results


# ─────────────────────────────────────────────
#  ENTRY POINT — quick test
# ─────────────────────────────────────────────

if __name__ == "__main__":
    from database import initialize_db
    initialize_db()

    # Test with a few stocks
    test_tickers = ["AAPL", "MSFT", "JPM", "V"]

    print("\n--- Current Prices ---")
    refresh_and_save_prices(test_tickers)

    print("\n--- JPM Sotck Info ---")
    info = get_stock_info("JPM")
    if info:
        for key, value in info.items():
            print(f"    {key}: {value}")
    
    print("\n--- JPM Historical Data (Last 1 Month) ---")
    df = get_historical_data("JPM", period = "1mo")
    if df is not None:
        print(df.tail())
