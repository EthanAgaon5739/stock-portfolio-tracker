from database import add_alert, get_active_alerts, trigger_alert, get_all_alerts
from stock_data import get_current_price
import pandas as pd


# ─────────────────────────────────────────────
#  CREATE A NEW ALERT
# ─────────────────────────────────────────────

def create_alert(ticker: str, alert_type: str, target_price: float):
    """
    Create a new price alert for a stock.
    
    alert_type:
        "ABOVE" - notify when price goes above target
        "BELOW" - notify when price goes below target
    """
    ticker = ticker.upper()
    alert_type = alert_type.upper()
    
    if alert_type not in ["ABOVE", "BELOW"]:
        print("Alert type must be either 'ABOVE' or 'BELOW'.")
        return
    
    add_alert(ticker, alert_type, target_price)
    print(f"Alert created: Notify when {ticker} goes {alert_type} ${target_price}:.2f")


# ─────────────────────────────────────────────
#  CHECK ALL ACTIVE ALERTS
# ─────────────────────────────────────────────

def check_alerts():
    """
    Loop through all active alerts, fetch the current price
    for each stock, and trigger any alerts that have been met.
    
    Returns a list of triggered messages.
    """
    active_alerts = get_active_alerts()

    if not active_alerts:
        print("No active alerts.")
        return []
    
    triggered = []

    for alert in active_alerts:
        ticker       = alert["ticker"]
        alert_type   = alert["alert_type"]
        target_price = alert["target_price"]
        alert_id     = alert["id"]

        current_price = get_current_price(ticker)

        if current_price is None:
            print(f"Could not fetch price for {ticker}, skipping.")
            continue

        if alert_type == "ABOVE" and current_price > target_price:
            message = f"🔔 ALERT: {ticker} is now ${current_price:.2f} — above your target of ${target_price:.2f}"
            print(message)
            trigger_alert(alert_id)
            triggered.append(message)

        elif alert_type == "BELOW" and current_price < target_price:
            message = f"🔔 ALERT: {ticker} is now ${current_price:.2f} — below your target of ${target_price:.2f}"
            trigger_alert(alert_id)
            triggered.append(message)

        else:
            print(f"  {ticker}: ${current_price:.2f} — alert not triggered yet (target: {alert_type} ${target_price:.2f})")

    return triggered


# ─────────────────────────────────────────────
#  GET ALL ALERTS AS A DATAFRAME
# ─────────────────────────────────────────────

def get_alerts_df():
    """
    Return all alerts (active and triggered) as a clean DataFrame.
    Useful for displaying in the dashboard.
    """
    alerts = get_all_alerts()

    if not alerts:
        return None
    
    rows = []
    for a in alerts:
        rows.append({
            "ID":           a["id"],
            "Ticker":       a["ticker"],
            "Type":         a["alert_type"],
            "Target Price": f"${a['target_price']:.2f}",
            "Status":       "✅ Triggered" if a ["triggered"] else "🟡 Active",
            "Created at":   a["created_at"],
        })

    df = pd.DataFrame(rows)
    return df


# ─────────────────────────────────────────────
#  PRINT ALERTS TO TERMINAL
# ─────────────────────────────────────────────

def print_alerts():
    """
    Print all alerts in a clean formatted table.
    """
    df = get_alerts_df()

    if df is None or df.empty:
        print("No alerts found.")
        return
    
    print("\n" + "=" * 70)
    print("  PRICE ALERTS")
    print("=" * 70)
    print(df.to_string(index = False))
    print("=" * 70 + "\n")


# ─────────────────────────────────────────────
#  ENTRY POINT — quick test
# ─────────────────────────────────────────────

if __name__ == "__main__":
    from database import initialize_db
    initialize_db()

    print("Creating test alerts...")

    create_alert("AAPL", "ABOVE", 10.00)   # Will trigger — price is almost certainly above $10
    create_alert("AAPL", "BELOW", 99999.00) # Will trigger — price is below $99,999
    create_alert("MSFT", "ABOVE", 10.00)   # Will trigger
    create_alert("JPM",  "BELOW", 99999.00) # Will trigger

    print("\nChecking alerts against live prices...")
    print("-" * 70)
    check_alerts()

    print("\nAll Alerts:")
    print_alerts()