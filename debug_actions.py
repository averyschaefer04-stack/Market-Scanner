import yfinance as yf
import pandas as pd

def explore_actions(ticker_symbol):
    print(f"--- Exploring Data for {ticker_symbol} ---")
    stock = yf.Ticker(ticker_symbol)
    
    # 1. Major Holders
    print("\n[Major Holders]")
    try:
        print(stock.major_holders)
    except Exception as e:
        print(e)
        
    # 2. Institutional Holders
    print("\n[Institutional Holders (Head)]")
    try:
        if stock.institutional_holders is not None:
            print(stock.institutional_holders.head())
    except Exception as e:
        print(e)

    # 3. Insider Transactions
    print("\n[Insider Transactions (Head)]")
    try:
        if stock.insider_transactions is not None:
            print(stock.insider_transactions.head())
            print(f"Columns: {stock.insider_transactions.columns}")
    except Exception as e:
        print(e)
        
    # 4. Actions (Div/Splits)
    print("\n[Actions (Head)]")
    try:
        if stock.actions is not None:
            print(stock.actions.head())
    except Exception as e:
        print(e)

    # 5. Info for other metrics (Short Ratio, etc)
    print("\n[Selected Info Keys]")
    keys = ['shortRatio', 'pegRatio', 'priceToBook', 'beta', 'targetMeanPrice', 'recommendationKey']
    for k in keys:
        print(f"{k}: {stock.info.get(k)}")

if __name__ == "__main__":
    explore_actions("NVDA")
