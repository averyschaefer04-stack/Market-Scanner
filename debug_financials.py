import yfinance as yf
import pandas as pd

def check_financials(ticker):
    print(f"--- Financials for {ticker} ---")
    stock = yf.Ticker(ticker)
    
    print("\n[Income Statement]")
    try:
        print(stock.income_stmt.head())
        print(stock.income_stmt.index)
    except Exception as e:
        print(e)
        
    print("\n[Balance Sheet]")
    try:
        print(stock.balance_sheet.head())
        print(stock.balance_sheet.index)
    except Exception as e:
        print(e)
        
    print("\n[Cash Flow]")
    try:
        print(stock.cashflow.head())
        print(stock.cashflow.index)
    except Exception as e:
        print(e)

if __name__ == "__main__":
    check_financials("NVDA")
