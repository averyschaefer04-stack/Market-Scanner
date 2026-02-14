import yfinance as yf
import json

def debug_news(ticker_symbol):
    try:
        stock = yf.Ticker(ticker_symbol)
        news = stock.news
        print(f"DEBUG: News for {ticker_symbol}:")
        print(json.dumps(news, indent=2))
        
        if news:
            print(f"\nKeys in first article: {list(news[0].keys())}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_news("NVDA")
