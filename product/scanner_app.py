import streamlit as st
import pandas as pd
import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.append(os.getcwd())

# Import Skills
from skills.market_scanner.scanner import (
    get_ticker_data, 
    get_media_sentiment, 
    get_financial_statements, 
    get_historical_data,
    get_stock_universes
)
from skills.market_scanner.analysis import (
    get_guru_opinions, 
    calculate_piotroski_f_score, 
    calculate_altman_z_score,
    calculate_bollinger_bands,
    calculate_rsi,
    calculate_macd
)

# --- Configuration ---
st.set_page_config(page_title="Market Scanner", layout="wide")

# Initialize session state for ticker navigation
if 'selected_ticker' not in st.session_state:
    st.session_state.selected_ticker = "NVDA"

# --- Helper Functions for Rendering Sections ---

def render_header(data):
    """Renders the top-level ticker info."""
    col1, col2, col3 = st.columns(3)
    col1.metric("Price", f"${data['price']}", f"{data['change_pct']:.2%}")
    col2.metric("P/E Ratio", data['pe_ratio'])
    col3.metric("Sector", data['sector'])
    
    st.markdown(f"**{data['name']}**")
    st.markdown(f"[View on FinViz](https://finviz.com/quote.ashx?t={data['ticker']}) | [View on Yahoo Finance](https://finance.yahoo.com/quote/{data['ticker']})")
    with st.expander("Business Summary"):
        st.write(data['summary'])

def render_charting(ticker):
    """Renders the interactive chart with Bollinger Bands, RSI, and MACD."""
    st.markdown("---")
    st.subheader("Interactive Technical Analysis")
    
    # Chart Controls
    col_per, col_bands, col_rsi, col_macd = st.columns(4)
    with col_per:
        period = st.selectbox("Time Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)
    with col_bands:
        show_bands = st.checkbox("Bollinger Bands", value=True)
    with col_rsi:
        show_rsi = st.checkbox("RSI (14)", value=False)
    with col_macd:
        show_macd = st.checkbox("MACD", value=False)
    
    hist_data = get_historical_data(ticker, period=period)
    
    if hist_data is not None and not hist_data.empty:
        # Technicals Calculation
        if show_bands:
            hist_data = calculate_bollinger_bands(hist_data)
        if show_rsi:
            hist_data = calculate_rsi(hist_data)
        if show_macd:
            hist_data = calculate_macd(hist_data)
        
        # 1. Main Price Chart
        st.markdown("##### Price Action")
        chart_data = hist_data[['Close']]
        if show_bands:
            chart_data = hist_data[['Close', 'Upper', 'Lower', 'SMA']]
        
        st.line_chart(chart_data)
        
        # 2. Indicators (Separate Charts)
        if show_bands:
             st.caption("Bollinger Bandwidth (Volatility)")
             st.line_chart(hist_data[['Bandwidth']], height=200)

        if show_rsi:
            st.markdown("##### Relative Strength Index (RSI)")
            st.line_chart(hist_data[['RSI']], height=200)
            st.caption("Overbought > 70 | Oversold < 30")

        if show_macd:
            st.markdown("##### MACD")
            st.line_chart(hist_data[['MACD', 'Signal']], height=200)
            st.bar_chart(hist_data[['Hist']], height=200) # Histogram often better as bar, Streamlit supports simple bar
            
    else:
        st.warning("Historical data not available for charting.")
    
    st.markdown("---")

def render_key_stats(data):
    """Renders expanded key statistics."""
    st.subheader("Key Statistics")
    k1, k2, k3, k4 = st.columns(4)
    
    # Fix PEG display if None
    peg = data.get('peg_ratio')
    if peg is None or peg == 'N/A':
        peg_display = "N/A"
    else:
        peg_display = f"{peg}"
        
    k1.metric("PEG Ratio", peg_display)
    k2.metric("P/B Ratio", data.get('price_to_book', 'N/A'))
    k3.metric("Short Ratio", data.get('short_ratio', 'N/A'))
    k4.metric("Beta", data.get('beta', 'N/A'))

def render_actions_ownership(data):
    """Renders Insider Transactions and Major Holders."""
    st.subheader("Notable Actions & Ownership")
    
    tab1, tab2 = st.tabs(["Insider Transactions", "Major Holders"])
    
    with tab1:
        insiders = data.get('insider_transactions', [])
        if insiders:
            st.dataframe(pd.DataFrame(insiders))
        else:
            st.info("No recent insider transactions found.")
    
    with tab2:
        holders = data.get('major_holders', {})
        if holders:
            try:
                st.dataframe(pd.DataFrame(holders))
            except:
                st.json(holders)
        else:
            st.info("No major holder data found.")

def render_momentum_analysts(data):
    """Renders Technical Momentum and Analyst Consensus."""
    st.subheader("Momentum & Analyst Ratings")
    
    m1, m2 = st.columns(2)
    
    with m1:
        st.markdown("#### Technical Momentum")
        price = data['price']
        ma50 = data['fifty_day_average']
        ma200 = data['two_hundred_day_average']
        
        # Simple Trend Logic
        if price > ma50:
            st.success(f"Price (${price}) > 50-Day MA (${ma50:,.2f}) (Bullish Short-Term)")
        else:
            st.error(f"Price (${price}) < 50-Day MA (${ma50:,.2f}) (Bearish Short-Term)")
            
        if price > ma200:
            st.success(f"Price > 200-Day MA (${ma200:,.2f}) (Bullish Long-Term)")
        else:
            st.error(f"Price < 200-Day MA (${ma200:,.2f}) (Bearish Long-Term)")
            
        # Volume
        vol = data['volume']
        avg_vol = data['average_volume']
        if avg_vol > 0:
            vol_ratio = vol / avg_vol
            if vol_ratio > 1.2:
                st.warning(f"High Volume: {vol_ratio:.1f}x Average (Significant Activity)")
            else:
                st.info(f"Volume: {vol_ratio:.1f}x Average (Normal)")

    with m2:
        st.markdown("#### Analyst Consensus")
        rec = data['recommendation_key'].upper().replace('_', ' ')
        target = data['target_mean_price']
        
        if 'BUY' in rec or 'STRONG' in rec:
            st.success(f"Consensus: **{rec}**")
        elif 'SELL' in rec:
            st.error(f"Consensus: **{rec}**")
        else:
            st.warning(f"Consensus: **{rec}**")
        
        st.metric("Analyst Target Price", f"${target:,.2f}")
        
        if price < target:
            upside = (target - price) / price
            st.success(f"Implied Upside: +{upside:.1%}")
        else:
            st.error("Price is above Analyst Target")

def render_financial_health(ticker, market_cap):
    """Renders Piotroski and Altman Z-Scores."""
    st.subheader("Financial Health Scores")
    
    with st.spinner("Calculating advanced financial scores..."):
        financials = get_financial_statements(ticker)
        
        if financials:
            f1, f2 = st.columns(2)
            
            # Piotroski F-Score
            f_score_data = calculate_piotroski_f_score(financials)
            f_score = f_score_data['score']
            
            with f1:
                st.markdown("#### Piotroski F-Score (0-9)")
                if isinstance(f_score, int):
                    if f_score >= 7:
                        st.success(f"Score: {f_score}/9 (Very Strong)")
                    elif f_score <= 3:
                        st.error(f"Score: {f_score}/9 (Weak)")
                    else:
                        st.warning(f"Score: {f_score}/9 (Stable)")
                        
                    with st.expander("Score Breakdown"):
                        for item in f_score_data['breakdown']:
                            st.write(f"- {item}")
                else:
                    st.info(f"Score: {f_score}")
                    
            # Altman Z-Score
            z_score_data = calculate_altman_z_score(financials, market_cap)
            z_score = z_score_data['score']
            zone = z_score_data.get('zone', 'N/A')
            
            with f2:
                st.markdown("#### Altman Z-Score (Bankruptcy Risk)")
                if isinstance(z_score, (int, float)):
                    if zone == "Safe":
                        st.success(f"Score: {z_score} (Safe Zone)")
                    elif zone == "Grey":
                        st.warning(f"Score: {z_score} (Grey Zone)")
                    else:
                        st.error(f"Score: {z_score} (Distress Zone)")
                        
                    st.caption("Safe > 2.99 | Distress < 1.81")
                else:
                    st.info(f"Score: {z_score}")
                    
            return financials # Return for Guru analysis reuse
        else:
            st.warning("Could not fetch detailed financials for scoring.")
            return None

def render_media(ticker):
    """Renders recent media news."""
    st.subheader("Recent Media")
    news = get_media_sentiment(ticker)
    for article in news:
        with st.expander(article['title']):
            st.write(article['summary'])
            st.markdown(f"[Read Statistics/Article]({article['link']})")

def render_guru_analysis(data, financials):
    """Renders Guru Opinions."""
    st.subheader("Guru Opinions")
    
    opinions = get_guru_opinions(data, financials)
    
    g1, g2 = st.columns(2)
    
    with g1:
        st.markdown("### Growth & Value (Modern)")
        
        # Peter Lynch
        lynch = opinions['Lynch']
        with st.container():
            st.markdown(f"**Peter Lynch** (GARP)")
            if "Bullish" in lynch['verdict']:
                st.success(f"{lynch['verdict']}\n\n_{lynch['reason']}_")
            elif "Bearish" in lynch['verdict']:
                st.error(f"{lynch['verdict']}\n\n_{lynch['reason']}_")
            else:
                st.info(f"{lynch['verdict']}\n\n_{lynch['reason']}_")

        # Philip Fisher
        fisher = opinions['Fisher']
        with st.container():
            st.markdown(f"**Philip Fisher** (Growth)")
            if "Bullish" in fisher['verdict']:
                st.success(f"{fisher['verdict']}\n\n_{fisher['reason']}_")
            elif "Bearish" in fisher['verdict']:
                st.error(f"{fisher['verdict']}\n\n_{fisher['reason']}_")
            else:
                st.info(f"{fisher['verdict']}\n\n_{fisher['reason']}_")

    with g2:
        st.markdown("### Deep Value & Quality (Classic)")
        
        # Warren Buffett
        buffett = opinions['Buffett']
        with st.container():
            st.markdown(f"**Warren Buffett** (Quality)")
            if "Bullish" in buffett['verdict']:
                st.success(f"{buffett['verdict']}\n\n_{buffett['reason']}_")
            elif "Bearish" in buffett['verdict']:
                st.error(f"{buffett['verdict']}\n\n_{buffett['reason']}_")
            else:
                st.info(f"{buffett['verdict']}\n\n_{buffett['reason']}_")

    # Benjamin Graham
    graham = opinions['Graham']
    with st.container():
        st.markdown(f"**Benjamin Graham** (Value)")
        if "Bullish" in graham['verdict']:
            st.success(f"{graham['verdict']}\n\n_{graham['reason']}_")
        elif "Bearish" in graham['verdict']:
            st.error(f"{graham['verdict']}\n\n_{graham['reason']}_")
        else:
            st.info(f"{graham['verdict']}\n\n_{graham['reason']}_")

# --- Main Page Functions ---

def render_discovery_tool():
    """Renders the stock screener/discovery tool."""
    st.header("Stock Discovery & Screener")
    
    universes = get_stock_universes()
    univ_keys = list(universes.keys()) + ["Custom"]
    
    # --- Sidebar Filters ---
    with st.sidebar:
        st.markdown("---")
        st.header("Screener Settings")
        
        # Universe Selection in Sidebar
        selected_univ = st.selectbox("Select Universe", univ_keys)
        
        if selected_univ == "Custom":
            custom_tickers = st.text_area("Enter Tickers", "AAPL, MSFT, GOOG")
            target_tickers = [t.strip().upper() for t in custom_tickers.split(",") if t.strip()]
        else:
            target_tickers = universes[selected_univ]
            st.caption(f"{len(target_tickers)} stocks in '{selected_univ}'")
        
        st.markdown("### Filters")
        
        # 1. Sector (Multi-Select)
        available_sectors = ["Technology", "Financial Services", "Healthcare", "Consumer Cyclical", 
                             "Consumer Defensive", "Industrials", "Energy", "Utilities", 
                             "Real Estate", "Basic Materials", "Communication Services"]
        selected_sectors = st.multiselect("Filter by Sector", available_sectors)
        
        # 2. Market Cap Class
        mcap_class = st.selectbox("Market Cap Class", ["Any", "Mega (>$200B)", "Large ($10B-$200B)", "Mid ($2B-$10B)", "Small (<$2B)"])
        
        # 3. Risk / Beta
        beta_filter = st.selectbox("Risk Profile (Beta)", ["Any", "Low Volatility (< 1.0)", "High Volatility (> 1.2)", "Negative Beta (Hedge)"])

        # Valuation
        st.markdown("**Valuation**")
        max_pe = st.slider("Max P/E Ratio", 10, 100, 50)
        max_peg = st.slider("Max PEG Ratio", 0.5, 5.0, 3.0)
        
        # Fundamentals
        st.markdown("**Fundamentals**")
        # min_mcap_b replaced by Class selector, but keeping fine control if needed or could remove.
        # Let's keep min_div as slider but refine logic with data
        min_div = st.slider("Min Dividend Yield (%)", 0.0, 5.0, 0.0)
        
        # Analyst
        st.markdown("**Analyst Ratings**")
        min_upside = st.slider("Min Upside (%)", 0, 50, 0)
        rec_filter = st.selectbox("Consensus", ["Any", "Buy/Strong Buy", "Hold"])
        
        run_screen = st.button("Run Screener", type="primary")

    # --- Main Area Display ---
    if run_screen:
        st.subheader(f"Screening Results: {selected_univ}")
        
        with st.spinner(f"Scanning {len(target_tickers)} stocks..."):
            results = []
            progress_bar = st.progress(0)
            
            for i, ticker in enumerate(target_tickers):
                data = get_ticker_data(ticker)
                
                if data:
                    # Extract Data
                    price = data.get('price', 0)
                    pe = data.get('pe_ratio', 'N/A')
                    peg = data.get('peg_ratio', 'N/A')
                    mcap = data.get('market_cap', 0)
                    beta = data.get('beta', 'N/A')
                    sector = data.get('sector', 'N/A')
                    div_yield = data.get('dividend_yield', 0) # Now available from scanner.py
                    if div_yield is None: div_yield = 0
                    
                    target = data.get('target_mean_price', 0)
                    rec = data.get('recommendation_key', 'N/A')
                    
                    # numeric conversions
                    try: pe_val = float(pe)
                    except: pe_val = 999
                    try: peg_val = float(peg)
                    except: peg_val = 999
                    try: mcap_b = mcap / 1_000_000_000
                    except: mcap_b = 0
                    try: beta_val = float(beta)
                    except: beta_val = 1.0
                    
                    upside = 0
                    if price > 0 and target > 0:
                        upside = ((target - price) / price) * 100
                        
                    # --- Filter Logic ---
                    passes = True
                    
                    # Sector Filter
                    if selected_sectors:
                        # Simple substring match or exact match
                        match_sector = False
                        for s in selected_sectors:
                            if s.lower() in sector.lower():
                                match_sector = True
                                break
                        if not match_sector: passes = False
                        
                    # Market Cap Class
                    if mcap_class == "Mega (>$200B)" and mcap_b < 200: passes = False
                    elif mcap_class == "Large ($10B-$200B)" and not (10 <= mcap_b < 200): passes = False
                    elif mcap_class == "Mid ($2B-$10B)" and not (2 <= mcap_b < 10): passes = False
                    elif mcap_class == "Small (<$2B)" and mcap_b >= 2: passes = False
                    
                    # Beta Filter
                    if beta_filter == "Low Volatility (< 1.0)" and beta_val >= 1.0: passes = False
                    elif beta_filter == "High Volatility (> 1.2)" and beta_val <= 1.2: passes = False
                    elif beta_filter == "Negative Beta (Hedge)" and beta_val >= 0: passes = False

                    # Existing Filters
                    if pe_val > max_pe: passes = False
                    if peg_val > max_peg: passes = False
                    if (div_yield * 100) < min_div: passes = False # Compare percentage
                    if upside < min_upside: passes = False
                    
                    if rec_filter == "Buy/Strong Buy":
                        if "buy" not in rec.lower(): passes = False
                    
                    if passes:
                        results.append({
                            "Ticker": ticker,
                            "Price": f"${price}",
                            "P/E": pe,
                            "PEG": peg,
                            "Sector": sector,
                            "Market Cap ($B)": f"{mcap_b:.1f}",
                            "Beta": f"{beta_val:.2f}",
                            "Yield (%)": f"{div_yield*100:.2f}%",
                            "Upside": f"{upside:.2f}%",
                            "Consensus": rec.replace('_', ' ').title()
                        })
                
                progress_bar.progress((i + 1) / len(target_tickers))
                
            progress_bar.empty()
            
            if results:
                st.success(f"Found {len(results)} matches!")
                st.dataframe(pd.DataFrame(results))
                st.markdown("Select a ticker in the **Analysis** tab to view details.")
            else:
                st.warning("No stocks matched your criteria.")
    else:
        st.info("Adjust filters in the sidebar and click **Run Screener**.")
        st.write("Current Universe Tickers:", ", ".join(target_tickers))


def render_single_ticker_analysis():
    # Helper to allow passing ticker from session state or other tabs
    default_ticker = st.session_state.selected_ticker
    
    c1, c2 = st.columns([3, 1])
    with c1:
        ticker_input = st.text_input("Enter Ticker Symbol", default_ticker).upper()
    with c2:
         # Just spacing
         pass
         
    # Update session state if changed
    st.session_state.selected_ticker = ticker_input

    if st.button("Analyze Ticker") or ticker_input:
        with st.spinner(f"Analyzing {ticker_input}..."):
            data = get_ticker_data(ticker_input)
            
            if not data:
                st.error(f"Could not find data for {ticker_input}")
            else:
                # 1. Header
                render_header(data)

                # 2. Key Stats
                render_key_stats(data)

                # 3. Actions & Ownership
                render_actions_ownership(data)

                # 4. Charting (Moved per user request)
                render_charting(ticker_input)

                # 5. Momentum
                render_momentum_analysts(data)

                # 6. Financial Health (Returns financials for reuse)
                financials = render_financial_health(ticker_input, data['market_cap'])

                # 7. Media
                render_media(ticker_input)

                # 8. Guru Analysis
                render_guru_analysis(data, financials)
                
                st.markdown("---")
                st.caption("Disclaimer: This is for educational purposes only. Not financial advice.")

def render_comparison_tool():
    st.header("Stock Comparison Tool")
    st.markdown("Compare the performance of multiple stocks over time.")
    
    # Inputs
    c1, c2, c3 = st.columns([3, 1, 1])
    with c1:
        comp_tickers = st.text_input("Enter Tickers (comma separated)", "NVDA, AMD, INTC, MSFT")
    with c2:
        comp_period = st.selectbox("Comparison Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y", "max"], index=3)
    with c3:
        comp_metric = st.selectbox("Metric", ["Price Performance (%)", "RSI (14)", "MACD (Histogram)"])
        
    if st.button("Compare Stocks") or comp_tickers:
        tickers = [t.strip().upper() for t in comp_tickers.split(",") if t.strip()]
        
        if not tickers:
            st.warning("Please enter at least one ticker.")
        else:
            with st.spinner(f"Fetching data for: {', '.join(tickers)}..."):
                # Fetch data and normalize
                comp_data = pd.DataFrame()
                
                for t in tickers:
                    hist = get_historical_data(t, period=comp_period)
                    if hist is not None and not hist.empty:
                        
                        # Process based on Metric
                        if comp_metric == "Price Performance (%)":
                            start_price = hist['Close'].iloc[0]
                            comp_data[t] = ((hist['Close'] - start_price) / start_price) * 100
                            
                        elif comp_metric == "RSI (14)":
                            hist = calculate_rsi(hist)
                            comp_data[t] = hist['RSI']
                            
                        elif comp_metric == "MACD (Histogram)":
                            hist = calculate_macd(hist)
                            comp_data[t] = hist['Hist']
                            
                    else:
                        st.warning(f"Could not fetch data for {t}")
                
                if not comp_data.empty:
                    st.line_chart(comp_data)
                    st.caption(f"{comp_metric} over the last {comp_period}")
                    
                    if comp_metric == "RSI (14)":
                        st.markdown("Overbought > 70 | Oversold < 30")
                        st.markdown("---")

                    # Display latest values
                    st.subheader(f"Current {comp_metric}")
                    latest = comp_data.iloc[-1].sort_values(ascending=False)
                    for t, val in latest.items():
                        if comp_metric == "Price Performance (%)":
                            if val > 0:
                                st.metric(t, f"+{val:.2f}%")
                            else:
                                st.metric(t, f"{val:.2f}%")
                        else:
                             st.metric(t, f"{val:.2f}")
                             
                else:
                    st.error("No data available to plot.")

def main():
    st.title("Market Scanner & Guru Analyst")
    st.markdown("Find stocks, analyze financials, and get expert opinions.")

    # Sidebar
    st.sidebar.markdown("### Navigation")
    # Using sidebar to just show info, actual nav is tabs
    st.sidebar.info("Use the tabs above to navigate between Discovery, Analysis, and Comparison.")

    # Main Tabs
    tab1, tab2, tab3 = st.tabs(["Discovery / Screener", "Deep Dive Analysis", "Multi-Ticker Comparison"])

    with tab1:
        render_discovery_tool()

    with tab2:
        render_single_ticker_analysis()
    
    with tab3:
        render_comparison_tool()

if __name__ == "__main__":
    main()
