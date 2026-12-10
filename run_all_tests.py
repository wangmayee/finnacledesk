"""Run all tests and output results"""
import subprocess
import sys

print("=" * 70)
print("Running all pytest tests...")
print("=" * 70)

result = subprocess.run(
    [sys.executable, "-m", "pytest", "-v"],
    capture_output=True,
    text=True
)

print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr)

print("\nReturn code:", result.returncode)
sys.exit(result.returncode)
