import streamlit as st
import pandas as pd
from src.dcf import DCFInputs, calculate_dcf

st.set_page_config(page_title="Glass Box DCF", layout="wide")

st.title("Glass Box DCF: Visualize Time Value of Money")

# Sidebar for Inputs
st.sidebar.header("Assumptions")

current_fcf = st.sidebar.number_input("Current Free Cash Flow ($)", value=100.0, step=10.0)
growth_rate = st.sidebar.slider("Growth Rate (%)", 0.0, 20.0, 5.0, 0.5) / 100.0
discount_rate = st.sidebar.slider("Discount Rate (WACC) (%)", 5.0, 20.0, 10.0, 0.5) / 100.0
terminal_growth = st.sidebar.slider("Terminal Growth Rate (%)", 0.0, 5.0, 2.0, 0.1) / 100.0

st.sidebar.markdown("---")
st.sidebar.header("Market Context")
market_price = st.sidebar.number_input("Current Market Price ($)", value=1200.0, step=10.0)

# Warning if WACC <= Terminal Growth
if discount_rate <= terminal_growth:
    st.error("Discount Rate must be higher than Terminal Growth Rate for the math to hold (Gordon Growth Model).")
    st.stop()

# Calculate
inputs = DCFInputs(
    current_fcf=current_fcf,
    growth_rate=growth_rate,
    discount_rate=discount_rate,
    terminal_growth=terminal_growth
)

outputs = calculate_dcf(inputs)

# Main Display
tab1, tab2 = st.tabs(["Valuation & Glass Box", "Damodaran Philosophy"])

with tab1:
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Visualizing the Discount")
        st.markdown("See how money in the future shrinks when brought back to today (Green Bars).")
        
        # Prepare data for stacked/grouped chart
        chart_data = outputs.df[["Year", "Nominal FCF", "Present Value"]].melt("Year", var_name="Type", value_name="Amount")
        
        st.bar_chart(
            chart_data,
            x="Year",
            y="Amount",
            color="Type",
            stack=False
        )
        
        # New Comparison Chart
        st.markdown("---")
        st.subheader("Decision: Intrinsic Value vs. Market Price")
        
        comparison_data = pd.DataFrame({
            "Metric": ["Intrinsic Value", "Market Price"],
            "Value": [outputs.enterprise_value, market_price],
            "Color": ["#00FF00" if outputs.enterprise_value > market_price else "#FF0000", "#0000FF"] # Green/Red logic handled by Streamlit color map usually, but simple approach is bar chart with color col
        })
        
        # We'll use a simple bar chart but color it by metric for now
        st.bar_chart(comparison_data, x="Metric", y="Value", color="Metric")

    with col2:
        st.subheader("Valuation Result")
        st.metric("Enterprise Value (Intrinsic)", f"${outputs.enterprise_value:,.2f}")
        st.metric("Market Price", f"${market_price:,.2f}")
        
        margin_of_safety = (outputs.enterprise_value - market_price) / outputs.enterprise_value
        
        if margin_of_safety > 0:
            st.success(f"✅ **PURSUE**\n\nUndervalued by {margin_of_safety:.1%}")
        else:
            st.error(f"❌ **PASS**\n\nOvervalued by {-margin_of_safety:.1%}")
        
        st.markdown("---")
        st.markdown(f"**Sum of PV (5 Years):** ${outputs.df['Present Value'].sum():,.2f}")
        st.markdown(f"**PV of Terminal Value:** ${outputs.pv_terminal_value:,.2f}")

    # Glass Box Explainer
    st.markdown("---")
    st.subheader("How it Works (Glass Box)")

    selected_year = st.slider("Select a year to inspect math", 1, 5, 5)
    row = outputs.df[outputs.df["Year"] == selected_year].iloc[0]

    st.markdown(f"""
    ### Year {selected_year} Explanation

    1.  **Nominal Cash Flow**: We start with **${row['Nominal FCF']:,.2f}**.
        - Comparison: This is `{((1+growth_rate)**selected_year - 1)*100:.1f}%` higher than today due to growth.
        
    2.  **The Discount**: We effectively divide by **{row['Discount Factor']:.4f}** (which is $1.10^{selected_year}$).
        - Formula: $PV = \\frac{{CF}}{{(1 + r)^t}}$
        
    3.  **Present Value**: This leaves us with **${row['Present Value']:,.2f}**.
        
    *Try increasing the Discount Rate in the sidebar and watch the Green bars (Present Values) shrink faster!*
    """)

with tab2:
    st.header("Damodaran Valuation Philosophy")
    
    st.markdown("""
    > *"Valuation is a bridge between stories and numbers."*  
    > — **Aswath Damodaran**, NYU Stern

    ### Key Principles
    
    #### 1. Intrinsic Value > Market Price
    - Calculate what the company *should* be worth based on cash flows.
    - Compare it to the market price (what people are paying).
    - Buy only if there is a **Margin of Safety**.
    
    #### 2. Assumptions Must Be Explicit
    - Every number comes from a rationale.
    - Growth rates and discount rates are not just numbers; they reflect your view of the future.
    
    #### 3. Stories Drive Numbers
    - Start with a narrative: *Is this a high-growth tech startup or a stable utility?*
    - The story determines your inputs (High growth vs. Low risk).
    """)
    
    st.subheader("Your Story")
    st.text_area("Write the narrative for this valuation (The 'Why' behind your numbers):", 
                 placeholder="e.g. I believe this company will launch a new product line that drives 20% growth for 3 years...")
