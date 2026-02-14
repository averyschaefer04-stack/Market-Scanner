"""
Guru Analysis Logic
Simulates the investment philosophies of famous traders.
"""

def analyze_lynch(data: dict) -> dict:
    """
    Peter Lynch: Growth at a Reasonable Price (GARP).
    Likes: PEG ratio < 1, strong earnings growth, low debt.
    """
    score = 0
    reasons = []
    
    pe = data.get('pe_ratio')
    if not isinstance(pe, (int, float)):
        return {"verdict": "Neutral", "reason": "Missing P/E Data"}

    # Mock PEG (PE / Growth Rate) - assuming generic growth for demo if missing
    # In real app, fetch growth rate.
    growth_rate = 15 # Placeholder assumption 15%
    peg = pe / growth_rate
    
    if peg < 1.0:
        score += 2
        reasons.append("PEG Ratio < 1.0 (Undervalued based on growth)")
    elif peg < 1.5:
        score += 1
        reasons.append("PEG Ratio reasonable")
    else:
        score -= 1
        reasons.append("PEG Ratio high (> 1.5)")
        
    if score > 1:
        verdict = "Bullish"
    elif score < 0:
        verdict = "Bearish"
    else:
        verdict = "Neutral"
        
    return {"verdict": verdict, "reason": "; ".join(reasons)}

def analyze_buffett(data: dict) -> dict:
    """
    Warren Buffett: Value, Moat, Quality.
    Likes: Consistent earnings, high ROE (not available in simple info usually), reasonable valuation.
    """
    reasons = []
    
    # Sector preference (Historical)
    sector = data.get('sector', '')
    if 'Financial' in sector or 'Consumer' in sector:
        reasons.append("In circle of competence (Financials/Consumer)")
    elif 'Technology' in sector:
        reasons.append("Tech sector (historically cautious, but evolving)")
        
    pe = data.get('pe_ratio')
    if isinstance(pe, (int, float)) and pe > 25:
        reasons.append("High P/E suggests low margin of safety")
    
    return {"verdict": "Cautious/Neutral", "reason": "; ".join(reasons)}

def get_guru_opinions(data: dict) -> dict:
    return {
        "Lynch": analyze_lynch(data),
        "Buffett": analyze_buffett(data)
    }
