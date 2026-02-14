from dataclasses import dataclass
import numpy_financial as npf
import pandas as pd
import numpy as np

@dataclass
class DCFInputs:
    current_fcf: float
    growth_rate: float
    discount_rate: float
    terminal_growth: float
    projection_years: int = 5

@dataclass
class DCFOutputs:
    df: pd.DataFrame
    terminal_value: float
    pv_terminal_value: float
    enterprise_value: float

def calculate_dcf(inputs: DCFInputs) -> DCFOutputs:
    # 1. Project Future Cash Flows
    years = list(range(1, inputs.projection_years + 1))
    future_fcfs = []
    
    current_val = inputs.current_fcf
    for _ in years:
        current_val *= (1 + inputs.growth_rate)
        future_fcfs.append(current_val)
        
    # 2. Calculate Terminal Value (Gordon Growth Model)
    last_fcf = future_fcfs[-1]
    terminal_value = last_fcf * (1 + inputs.terminal_growth) / (inputs.discount_rate - inputs.terminal_growth)
    
    # 3. Discount Cash Flows to Present Value
    discount_factors = [(1 + inputs.discount_rate) ** y for y in years]
    pv_fcfs = [fcf / df for fcf, df in zip(future_fcfs, discount_factors)]
    
    pv_terminal_value = terminal_value / ((1 + inputs.discount_rate) ** inputs.projection_years)
    
    # 4. Sum it up
    enterprise_value = sum(pv_fcfs) + pv_terminal_value
    
    # Create DataFrame for visualization
    data = {
        "Year": years,
        "Nominal FCF": future_fcfs,
        "Discount Factor": discount_factors,
        "Present Value": pv_fcfs
    }
    
    df = pd.DataFrame(data)
    
    return DCFOutputs(
        df=df,
        terminal_value=terminal_value,
        pv_terminal_value=pv_terminal_value,
        enterprise_value=enterprise_value
    )
