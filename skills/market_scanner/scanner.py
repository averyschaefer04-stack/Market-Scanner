"""
Market Scanner Skill
Using Tavily for semantic discovery and yfinance for data validation.
"""
import yfinance as yf
from tavily import TavilyClient
import os
import json
from datetime import datetime, timedelta

def find_candidates(criteria: str, max_results: int = 5) -> list:
    """
    Finds stock candidates based on natural language criteria using Tavily search.
    Example criteria: "High growth AI stocks under $50"
    """
    # Initialize Tavily (assuming API key is in env)
    # in a real app, strict error handling for missing key
    try:
        tavily = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY"))
    except Exception as e:
        print(f"Error initializing Tavily: {e}")
        return []

    print(f"Searching for candidates fitting: {criteria}...")
    
    # 1. Semantic Search for Tickers
    query = f"top stocks matching criteria: {criteria} ticker symbol list {datetime.now().year}"
    search_result = tavily.search(query=query, search_depth="advanced", max_results=10)
    
    # 2. Extract Tickers (Naive extraction for demo)
    # In a production app, we'd use an LLM here to parse the text into a clean list.
    # For now, we will simulate the extraction or assume the user provides a clear query
    # that leads to a list.
    # To make this robust without an LLM in the loop for this specific function step, 
    # we might need to rely on the user or a second step.
    
    # Placeholder: effective extraction logic is complex without LLM. 
    # LET'S USE A HARDCODED FALLBACK FOR DEMO IF EXTRACTION FAILS
    # OR we can ask the LLM to process the search results.
    
    # For this implementation, I will return the raw search context 
    # and let the App (which has LLM access via Product layer?) or this script handle it.
    # To keep it self-contained, I'll just return the context for now 
    # and let the calling app use an LLM to parse tickers.
    
    return search_result['results']

def get_ticker_data(ticker: str) -> dict:
    """
    Fetches real-time data for a ticker using yfinance.
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        # Safe extraction
        price = info.get('currentPrice', info.get('regularMarketPrice', 0.0))
        prev_close = info.get('previousClose', 0.0)
        change = ((price - prev_close) / prev_close) if prev_close else 0.0
        
        return {
            "ticker": ticker.upper(),
            "name": info.get('shortName', 'N/A'),
            "price": price,
            "change_pct": change,
            "pe_ratio": info.get('trailingPE', 'N/A'),
            "peg_ratio": info.get('pegRatio', 'N/A'),
            "price_to_book": info.get('priceToBook', 'N/A'),
            "short_ratio": info.get('shortRatio', 'N/A'),
            "beta": info.get('beta', 'N/A'),
            "dividend_yield": info.get('dividendYield', 0),
            "market_cap": info.get('marketCap', 'N/A'),
            "sector": info.get('sector', 'N/A'),
            "summary": info.get('longBusinessSummary', 'N/A'),
            "insider_transactions": stock.insider_transactions.head().to_dict('records') if stock.insider_transactions is not None else [],
            "major_holders": stock.major_holders.to_dict() if stock.major_holders is not None else {},
            
            # Momentum / Technicals
            "fifty_day_average": info.get('fiftyDayAverage', 0),
            "two_hundred_day_average": info.get('twoHundredDayAverage', 0),
            "fifty_two_week_high": info.get('fiftyTwoWeekHigh', 0),
            "fifty_two_week_low": info.get('fiftyTwoWeekLow', 0),
            "volume": info.get('volume', 0),
            "average_volume": info.get('averageVolume', 1), # Avoid div by zero
            
            # Analyst Ratings
            "recommendation_key": info.get('recommendationKey', 'none'),
            "target_mean_price": info.get('targetMeanPrice', 0),
            "number_of_analysts": info.get('numberOfAnalystOpinions', 0)
        }
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return None

def get_media_sentiment(ticker: str) -> list:
    """
    Fetches recent news links.
    Filters for strict relevance (Ticker or Company Name must be in title).
    """
    try:
        stock = yf.Ticker(ticker)
        news = stock.news
        info = stock.info
        short_name = info.get('shortName', '').split(' ')[0] if info.get('shortName') else ticker
        
        # Structure check: yfinance news often comes as a list of dicts.
        # Sometimes the article data is nested under 'content'.
        processed_news = []
        
        # Iterating through more initially to find relevant ones
        for item in news: 
            # Check if nested
            if 'content' in item:
                article = item['content']
            else:
                article = item

            # Safely extract fields
            title = article.get('title', 'No Title')
            
            # Relevance Check
            # Check if ticker or first part of company name is in title (case insensitive)
            if ticker.lower() not in title.lower() and short_name.lower() not in title.lower():
                continue
            
            # Link might be in 'clickThroughUrl' -> 'url' or just 'url' or 'link'
            link = article.get('link')
            if not link and 'clickThroughUrl' in article:
                link = article['clickThroughUrl'].get('url')
            if not link and 'canonicalUrl' in article:
                link = article['canonicalUrl'].get('url')
                
            processed_news.append({
                "title": title,
                "link": link or "#",
                "summary": article.get('summary', 'No summary available.')
            })
            
            if len(processed_news) >= 5: # Limit to top 5 relevant
                break
            
        return processed_news
    except Exception as e:
        print(f"Error fetching news: {e}")
        return []

def get_financial_statements(ticker: str) -> dict:
    """
    Fetches raw financial statements (Income, Balance, Cash Flow) for deep analysis.
    """
    try:
        stock = yf.Ticker(ticker)
        # We need the last few years for Piotroski (change in metrics)
        return {
            "income": stock.income_stmt,
            "balance": stock.balance_sheet,
            "cashflow": stock.cashflow,
            "info": stock.info # Needed for market cap, price, etc.
        }
    except Exception as e:
        print(f"Error fetching financials for {ticker}: {e}")
        return None

def get_historical_data(ticker: str, period: str = "1y") -> any: # Returns pd.DataFrame or None
    """
    Fetches historical price data for charting.
    Periods: 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
    """
    try:
        stock = yf.Ticker(ticker)
        # Check if valid by fetching minimal history first or just try-catch
        hist = stock.history(period=period)
        if hist.empty:
            return None
        return hist
    except Exception as e:
        print(f"Error fetching history for {ticker}: {e}")
        return None

def get_stock_universes() -> dict:
    """
    Returns a dictionary of pre-defined stock universes (sectors/themes).
    """
    return {
        "Mag 7 + Big Tech": ["NVDA", "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NFLX", "ORCL", "ADBE"],
        "Semiconductors": ["NVDA", "AMD", "INTC", "TSM", "AVGO", "QCOM", "TXN", "MU", "ARM", "SMCI"],
        "SaaS / Cloud": ["CRM", "NOW", "SNOW", "DDOG", "NET", "TEAM", "WDAY", "PLTR", "CRWD", "MDB"],
        "Dow 30 (Subset)": ["JPM", "V", "UNH", "HD", "PG", "JNJ", "DIS", "NKE", "KO", "MCD"],
        "EV & Auto": ["TSLA", "F", "GM", "TM", "RIVN", "LCID", "HMC", "STLA"],
        "Consumer Discretionary": ["AMZN", "TSLA", "HD", "MCD", "NKE", "SBUX", "TGT", "LOW", "BKNG", "MAR"]
    }
