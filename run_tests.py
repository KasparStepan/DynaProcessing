import pytest
from pathlib import Path

if __name__ == "__main__":
    result = pytest.main([str(Path(__file__).parent / "tests" / "test_curve_analysis.py"), "-v"])
    print(f"Pytest exited with code: {result}")
