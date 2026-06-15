# 📈 Stock Portfolio Tracker

A full-stack data science project built with Python, SQL, and Streamlit 
that allows users to track a stock portfolio in real time.

## Features
- 💰 Track real-time stock prices using Yahoo Finance API
- 📊 Visual portfolio allocation pie chart
- 📈 Interactive historical stock price charts
- 🔔 Custom price alerts (above/below target)
- 📝 Full transaction history (buy/sell)
- 🗄️ SQLite database to store all portfolio data

## Tech Stack
- Python
- SQLite + SQL
- yfinance
- Pandas
- Plotly
- Streamlit

## How to Run
1. Clone the repo
   git clone https://github.com/yourusername/stock_portfolio_tracker.git

2. Install dependencies
   pip install -r requirements.txt

3. Run the app
   streamlit run app.py

## Project Structure
stock_portfolio_tracker/
├── app.py           # Streamlit dashboard
├── database.py      # All SQL logic
├── stock_data.py    # Yahoo Finance API calls
├── portfolio.py     # Portfolio calculations
├── alerts.py        # Price alert logic
└── requirements.txt # Dependencies