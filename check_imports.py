
import sys
import os
from dotenv import load_dotenv

print("Python executable:", sys.executable)
print("CWD:", os.getcwd())

try:
    load_dotenv()
    print("dotenv loaded")
except ImportError:
    print("dotenv import failed")
except Exception as e:
    print(f"dotenv error: {e}")

try:
    import streamlit
    print("streamlit imported")
except ImportError:
    print("streamlit import failed")

try:
    import yfinance
    print("yfinance imported")
except ImportError:
    print("yfinance import failed")

# Check project imports
sys.path.append(os.getcwd())
try:
    from skills.market_scanner.scanner import get_ticker_data
    print("skills.market_scanner.scanner imported")
except ImportError as e:
    print(f"skills.market_scanner.scanner import failed: {e}")
except Exception as e:
    print(f"skills.market_scanner.scanner error: {e}")

try:
    from skills.market_scanner.analysis import get_guru_opinions
    print("skills.market_scanner.analysis imported")
except ImportError as e:
    print(f"skills.market_scanner.analysis import failed: {e}")
except Exception as e:
    print(f"skills.market_scanner.analysis error: {e}")

print("Done.")
