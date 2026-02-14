
import pandas as pd
import yfinance as yf
from skills.market_scanner.analysis import calculate_rsi, calculate_macd

def test_indicators():
    ticker = "NVDA"
    print(f"Fetching data for {ticker}...")
    df = yf.Ticker(ticker).history(period="6mo")
    
    if df.empty:
        print("No data fetched.")
        return

    print("Initial Data Shape:", df.shape)
    
    # Test RSI
    print("\nCalculated RSI...")
    df_rsi = calculate_rsi(df)
    print(df_rsi[['Close', 'RSI']].tail())
    
    # Test MACD
    print("\nCalculated MACD...")
    df_macd = calculate_macd(df)
    print(df_macd[['Close', 'MACD', 'Signal', 'Hist']].tail())
    
    # Check for NaNs
    print("\nNaN Counts:")
    print(df_macd.isna().sum())

if __name__ == "__main__":
    test_indicators()
