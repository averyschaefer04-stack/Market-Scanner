# Glass Box DCF

## The Problem
For beginners, Discounted Cash Flow (DCF) models are opaque "black boxes." They input numbers and get a result, but don't understand the mechanism—specifically, why money in the future is worth less today (Time Value of Money).

## Success Looks Like
A user can move a slider (e.g., increase the discount rate) and *visually see* the present value of future years shrink on a chart. They understand the mechanics, not just the result.

## Building On (Existing Foundations)
- **numpy-financial**: For reliable NPV/IRR calculations (standard industry logic).
- **Streamlit**: For immediate interactivity (sliders) and visualization without complex frontend code.

## The Unique Part
**"Glass Box" Education**:
1.  **Visual Transparency**: A side-by-side bar chart showing "Nominal Cash Flow" (Blue) vs. "Present Value" (Green).
2.  **Step-by-Step Explainer**: Text that dynamically updates to explain the math.
3.  **Damodaran Philosophy**: Explicitly teaching that valuation is a bridge between stories and numbers, and comparing Intrinsic Value to Market Price.

## Tech Stack
-   **Package Manager**: uv
-   **UI**: Streamlit
-   **Calculations**: numpy-financial, pandas
-   **Visualization**: Streamlit native charts (Altair/Vega-Lite)

## Open Questions
-   None at this stage.
