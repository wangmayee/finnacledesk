"""Run pytest programmatically"""
import subprocess
import sys

result = subprocess.run([sys.executable, "-m", "pytest", "tests/test_module4.py", "-v"], 
                       capture_output=False)
sys.exit(result.returncode)
