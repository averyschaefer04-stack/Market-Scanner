from src.dcf import DCFInputs, calculate_dcf

def test_dcf():
    inputs = DCFInputs(
        current_fcf=100,
        growth_rate=0.05,
        discount_rate=0.10,
        terminal_growth=0.02,
        projection_years=5
    )
    
    outputs = calculate_dcf(inputs)
    
    print(f"Enterprise Value: {outputs.enterprise_value}")
    
    # Quick sanity check
    assert outputs.enterprise_value > 0
    assert len(outputs.df) == 5
    print("Basic assertions passed!")

if __name__ == "__main__":
    test_dcf()
