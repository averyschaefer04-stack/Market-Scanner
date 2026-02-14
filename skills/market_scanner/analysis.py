"""
Guru Analysis Logic
Simulates the investment philosophies of famous traders.
"""

def analyze_lynch(data: dict, financials: dict = None) -> dict:
    """
    Peter Lynch: Growth at a Reasonable Price (GARP).
    Criteria:
    1. PEG Ratio < 1.0 (Ideal), < 1.5 (Acceptable)
    2. Debt/Equity < 0.5 (Low Debt)
    3. Institutional Ownership < 80% (Not over-owned)
    """
    score = 0
    reasons = []
    
    # 1. PEG Ratio
    peg = data.get('peg_ratio')
    if isinstance(peg, (int, float)):
        if peg < 1.0:
            score += 2
            reasons.append("PEG Ratio < 1.0 (Undervalued for growth)")
        elif peg < 1.5:
            score += 1
            reasons.append("PEG Ratio reasonable (< 1.5)")
        else:
            score -= 1
            reasons.append("PEG Ratio high (> 1.5)")
    else:
        reasons.append("PEG Data missing")

    # 2. Debt/Equity (need financials)
    if financials:
        bal = financials.get('balance')
        if bal is not None and not bal.empty:
            curr_yr = bal.columns[0]
            total_debt = bal.loc['Total Debt', curr_yr] if 'Total Debt' in bal.index else 0
            equity = bal.loc['Stockholders Equity', curr_yr] if 'Stockholders Equity' in bal.index else 1
            de_ratio = total_debt / equity
            
            if de_ratio < 0.5:
                score += 1
                reasons.append(f"Low Debt/Equity ({de_ratio:.2f})")
            elif de_ratio > 1.0:
                score -= 1
                reasons.append(f"High Debt/Equity ({de_ratio:.2f})")

    # Verdict
    if score >= 2:
        verdict = "Bullish"
    elif score <= 0:
        verdict = "Bearish"
    else:
        verdict = "Neutral"
        
    return {"verdict": verdict, "reason": "; ".join(reasons)}

def analyze_buffett(data: dict, financials: dict = None) -> dict:
    """
    Warren Buffett: Value, Moat, Quality.
    Criteria:
    1. Consistent Profitability (Positive Net Income)
    2. Modest Debt
    3. Reasonable Valuation (PE not extreme)
    4. Circle of Competence (Sector)
    """
    score = 0
    reasons = []
    
    # 1. Sector
    sector = data.get('sector', '')
    if 'Financial' in sector or 'Consumer' in sector:
        score += 1
        reasons.append("Sector typically within circle of competence")
    
    # 2. Valuation
    pe = data.get('pe_ratio')
    if isinstance(pe, (int, float)):
        if pe < 20:
            score += 1
            reasons.append("P/E Ratio attractive/reasonable")
        elif pe > 30:
            score -= 1
            reasons.append("P/E Ratio high (Premium price)")
            
    # 3. Profitability & Debt (Financials)
    if financials:
        inc = financials.get('income')
        bal = financials.get('balance')
        
        if inc is not None and not inc.empty and bal is not None and not bal.empty:
            curr_yr = inc.columns[0]
            
            # Net Income positive
            ni = inc.loc['Net Income', curr_yr] if 'Net Income' in inc.index else 0
            if ni > 0:
                score += 1
                reasons.append("Profitable (Positive Net Income)")
            else:
                score -= 2
                reasons.append("Unprofitable")
                
            # Debt
            total_debt = bal.loc['Total Debt', curr_yr] if 'Total Debt' in bal.index else 0
            equity = bal.loc['Stockholders Equity', curr_yr] if 'Stockholders Equity' in bal.index else 1
            if equity > 0 and (total_debt / equity) < 0.8:
                 score += 1
                 reasons.append("Conservative leverage")
        else:
            reasons.append("Detailed financials unavailable for Profitability/Debt check")

    if score >= 3:
        verdict = "Bullish"
    elif score <= 1:
        verdict = "Bearish"
    else:
        verdict = "Neutral"
    
    return {"verdict": verdict, "reason": "; ".join(reasons)}

def analyze_graham(data: dict, financials: dict = None) -> dict:
    """
    Benjamin Graham: Defensive Value.
    Criteria:
    1. Size: Market Cap > 2B (Conservative)
    2. Strong Financial Condition: Current Ratio > 2.0
    3. Earnings Stability: Positive for last 3 years (Simulated with current)
    4. Value: P/E < 15, P/B < 1.5 (or P/E * P/B < 22.5)
    """
    score = 0
    reasons = []
    
    # 1. Size
    mcap = data.get('market_cap')
    if isinstance(mcap, (int, float)) and mcap > 2_000_000_000:
        score += 1
        reasons.append("Adequate Size (> $2B)")
        
    # 2. Value (Graham Number logic)
    pe = data.get('pe_ratio')
    pb = data.get('price_to_book')
    
    if isinstance(pe, (int, float)) and isinstance(pb, (int, float)):
        graham_val = pe * pb
        if graham_val < 22.5:
            score += 2
            reasons.append(f"Graham Value attractive (PE*PB = {graham_val:.1f} < 22.5)")
        else:
            reasons.append(f"Graham Value high ({graham_val:.1f})")
            
    # 3. Financial Condition
    if financials:
        bal = financials.get('balance')
        if bal is not None and not bal.empty:
            curr_yr = bal.columns[0]
            ca = bal.loc['Total Current Assets', curr_yr] if 'Total Current Assets' in bal.index else 0
            cl = bal.loc['Total Current Liabilities', curr_yr] if 'Total Current Liabilities' in bal.index else 1
            if cl > 0:
                cr = ca / cl
                if cr > 2.0:
                    score += 1
                    reasons.append(f"Strong Current Ratio ({cr:.1f} > 2.0)")
                elif cr > 1.5:
                    reasons.append(f"Acceptable Current Ratio ({cr:.1f})")
                else:
                    score -= 1
                    reasons.append(f"Weak Current Ratio ({cr:.1f})")
        else:
            reasons.append("Financials unavailable for Current Ratio check")

    if score >= 3:
        verdict = "Bullish"
    elif score <= 1:
        verdict = "Bearish"
    else:
        verdict = "Neutral"
        
    return {"verdict": verdict, "reason": "; ".join(reasons)}

def analyze_fisher(data: dict, financials: dict = None) -> dict:
    """
    Philip Fisher: Growth via Scuttlebutt/Qualitative (Simulated).
    Criteria:
    1. High 3-5 Year Growth (Revenue)
    2. High Margins (Competitive Advantage)
    3. Commitment to R&D (Future growth)
    """
    score = 0
    reasons = []
    
    if financials:
        inc = financials.get('income')
        if inc is not None and not inc.empty and inc.shape[1] >= 2:
            curr_yr = inc.columns[0]
            prev_yr = inc.columns[1]
            
            # 1. Revenue Growth
            rev_c = inc.loc['Total Revenue', curr_yr] if 'Total Revenue' in inc.index else 0
            rev_p = inc.loc['Total Revenue', prev_yr] if 'Total Revenue' in inc.index else 1
            growth = (rev_c - rev_p) / rev_p
            
            if growth > 0.15:
                score += 2
                reasons.append(f"Strong Revenue Growth ({growth:.1%})")
            elif growth > 0.05:
                score += 1
                reasons.append(f"Moderate Growth ({growth:.1%})")
                
            # 2. Gross Margin
            gp = inc.loc['Gross Profit', curr_yr] if 'Gross Profit' in inc.index else 0
            if rev_c > 0:
                margin = gp / rev_c
                if margin > 0.4:
                    score += 1
                    reasons.append(f"High Gross Margin ({margin:.1%})")
                    
            # 3. R&D
            rnd = inc.loc['Research And Development', curr_yr] if 'Research And Development' in inc.index else 0
            if rnd > 0:
                score += 1
                reasons.append("Invests in R&D (Future Growth)")
        else:
            reasons.append("Insufficient financial history for Fisher analysis")
                
    # 4. PEG (Fisher liked reasonably priced growth)
    peg = data.get('peg_ratio')
    if isinstance(peg, (int, float)) and peg < 1.0:
        score += 1
        reasons.append("Price reasonable for growth rate")

    if score >= 3:
        verdict = "Bullish"
    elif score <= 1:
        verdict = "Bearish"
    else:
        verdict = "Neutral"

    return {"verdict": verdict, "reason": "; ".join(reasons)}

def get_guru_opinions(data: dict, financials: dict = None) -> dict:
    return {
        "Lynch": analyze_lynch(data, financials),
        "Buffett": analyze_buffett(data, financials),
        "Graham": analyze_graham(data, financials),
        "Fisher": analyze_fisher(data, financials)
    }

def calculate_piotroski_f_score(financials: dict) -> dict:
    """
    Calculates Piotroski F-Score (0-9).
    """
    score = 0
    breakdown = []
    
    try:
        # Dataframes (Rows are metrics, Cols are dates)
        inc = financials['income']
        bal = financials['balance']
        cf = financials['cashflow']
        
        # Need at least 2 years for year-over-year comparison
        if inc.shape[1] < 2 or bal.shape[1] < 2 or cf.shape[1] < 2:
            return {"score": "N/A", "breakdown": ["Insufficient historical data"]}

        # Current vs Prior Year
        curr_yr = inc.columns[0]
        prior_yr = inc.columns[1]
        
        # 1. Net Income > 0
        ni = inc.loc['Net Income', curr_yr] if 'Net Income' in inc.index else 0
        if ni > 0:
            score += 1
            breakdown.append("Net Income is positive (+1)")
            
        # 2. Operating Cash Flow > 0
        ocf = cf.loc['Operating Cash Flow', curr_yr] if 'Operating Cash Flow' in cf.index else 0
        if ocf > 0:
            score += 1
            breakdown.append("Operating Cash Flow is positive (+1)")
            
        # 3. ROA > 0 (Net Income / Total Assets)
        assets = bal.loc['Total Assets', curr_yr] if 'Total Assets' in bal.index else 1
        roa = ni / assets
        if roa > 0:
            score += 1
            breakdown.append("ROA is positive (+1)")
            
        # 4. Operating Cash Flow > Net Income (Quality of Earnings)
        if ocf > ni:
            score += 1
            breakdown.append("Operating Cash Flow > Net Income (+1)")
            
        # 5. Long Term Debt decreased (Leverage)
        ltd_curr = bal.loc['Long Term Debt', curr_yr] if 'Long Term Debt' in bal.index else 0
        ltd_prior = bal.loc['Long Term Debt', prior_yr] if 'Long Term Debt' in bal.index else 0
        if ltd_curr < ltd_prior:
            score += 1
            breakdown.append("Long Term Debt decreased (+1)")
            
        # 6. Current Ratio increased (Liquidity)
        curr_assets_c = bal.loc['Total Current Assets', curr_yr] if 'Total Current Assets' in bal.index else 0
        curr_liab_c = bal.loc['Total Current Liabilities', curr_yr] if 'Total Current Liabilities' in bal.index else 1
        curr_assets_p = bal.loc['Total Current Assets', prior_yr] if 'Total Current Assets' in bal.index else 0
        curr_liab_p = bal.loc['Total Current Liabilities', prior_yr] if 'Total Current Liabilities' in bal.index else 1
        
        if (curr_assets_c/curr_liab_c) > (curr_assets_p/curr_liab_p):
            score += 1
            breakdown.append("Current Ratio improved (+1)")
            
        # 7. Shares Outstanding did not increase (Dilution)
        # Using Ordinary Shares Number if available
        shares_c = bal.loc['Ordinary Shares Number', curr_yr] if 'Ordinary Shares Number' in bal.index else 0
        shares_p = bal.loc['Ordinary Shares Number', prior_yr] if 'Ordinary Shares Number' in bal.index else 0
        if shares_c <= shares_p:
            score += 1
            breakdown.append("No Share Dilution (+1)")
            
        # 8. Gross Margin improved
        gp_c = inc.loc['Gross Profit', curr_yr] if 'Gross Profit' in inc.index else 0
        rev_c = inc.loc['Total Revenue', curr_yr] if 'Total Revenue' in inc.index else 1
        gp_p = inc.loc['Gross Profit', prior_yr] if 'Gross Profit' in inc.index else 0
        rev_p = inc.loc['Total Revenue', prior_yr] if 'Total Revenue' in inc.index else 1
        
        if (gp_c/rev_c) > (gp_p/rev_p):
            score += 1
            breakdown.append("Gross Margin improved (+1)")
            
        # 9. Asset Turnover improved
        avg_assets_c = (bal.loc['Total Assets', curr_yr] + bal.loc['Total Assets', prior_yr])/2
        avg_assets_p = (bal.loc['Total Assets', prior_yr] + bal.loc['Total Assets', inc.columns[2]])/2 if inc.shape[1] > 2 else avg_assets_c
        
        if (rev_c/avg_assets_c) > (rev_p/avg_assets_p):
            score += 1
            breakdown.append("Asset Turnover improved (+1)")
            
        return {"score": score, "breakdown": breakdown}
        
    except Exception as e:
        return {"score": "N/A", "breakdown": [f"Error: {str(e)}"]}

def calculate_altman_z_score(financials: dict, market_cap: float) -> dict:
    """
    Calculates Altman Z-Score for Bankruptcy Prediction.
    Z = 1.2A + 1.4B + 3.3C + 0.6D + 1.0E
    """
    try:
        inc = financials['income']
        bal = financials['balance']
        
        curr_yr = inc.columns[0]
        
        # Components
        # A: Working Capital / Total Assets
        total_assets = bal.loc['Total Assets', curr_yr]
        working_capital = bal.loc['Working Capital', curr_yr]
        A = working_capital / total_assets
        
        # B: Retained Earnings / Total Assets
        retained_earnings = bal.loc['Retained Earnings', curr_yr] if 'Retained Earnings' in bal.index else 0
        B = retained_earnings / total_assets
        
        # C: EBIT / Total Assets
        ebit = inc.loc['EBIT', curr_yr] if 'EBIT' in inc.index else 0
        C = ebit / total_assets
        
        # D: Market Value of Equity / Total Liabilities
        # Use simple market cap for equity value
        total_liab = bal.loc['Total Liabilities Net Minority Interest', curr_yr]
        D = market_cap / total_liab
        
        # E: Sales / Total Assets
        sales = inc.loc['Total Revenue', curr_yr]
        E = sales / total_assets
        
        # Z-Score Formula
        z_score = 1.2*A + 1.4*B + 3.3*C + 0.6*D + 1.0*E
        
        zone = "Safe" if z_score > 2.99 else "Grey" if z_score > 1.81 else "Distress"
        
        return {
            "score": round(z_score, 2),
            "zone": zone,
            "components": {"A": A, "B": B, "C": C, "D": D, "E": E}
        }
        
    except Exception as e:
        return {"score": "N/A", "zone": "Error", "error": str(e)}

def calculate_bollinger_bands(df, window=20, num_std=2):
    """
    Calculates Bollinger Bands and Bandwidth.
    Returns df with 'SMA', 'Upper', 'Lower', 'Bandwidth'.
    """
    if df is None or df.empty:
        return df
    
    # Ensure we work on a copy to avoid SettingWithCopy warnings if passed slice
    df = df.copy()
    
    # yfinance 'Close' might be a Series or DataFrame depending on version/fetching
    # usually Series if single ticker
    close = df['Close']
    
    sma = close.rolling(window=window).mean()
    std = close.rolling(window=window).std()
    
    upper = sma + (std * num_std)
    lower = sma - (std * num_std)
    
    # Bandwidth: (Upper - Lower) / Middle
    # Multiplied by 100 for percentage
    bandwidth = ((upper - lower) / sma) * 100 
    
    df['SMA'] = sma
    df['Upper'] = upper
    df['Lower'] = lower
    df['Bandwidth'] = bandwidth
    
    return df

def calculate_rsi(df, window=14):
    """
    Calculates Relative Strength Index (RSI).
    Returns df with 'RSI' column.
    """
    if df is None or df.empty:
        return df
    
    df = df.copy()
    delta = df['Close'].diff()
    
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    return df

def calculate_macd(df, fast=12, slow=26, signal=9):
    """
    Calculates moving average convergence divergence (MACD).
    Returns df with 'MACD', 'Signal', 'Hist' columns.
    """
    if df is None or df.empty:
        return df
    
    df = df.copy()
    # Expontential Moving Averages
    ema_fast = df['Close'].ewm(span=fast, adjust=False).mean()
    ema_slow = df['Close'].ewm(span=slow, adjust=False).mean()
    
    df['MACD'] = ema_fast - ema_slow
    df['Signal'] = df['MACD'].ewm(span=signal, adjust=False).mean()
    df['Hist'] = df['MACD'] - df['Signal']
    
    return df

