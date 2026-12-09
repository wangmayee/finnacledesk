@echo off
cd /d "c:\Users\Admin\Workspaces\FinnacleDesk"
uv run pytest tests/test_module2.py > test_output.txt 2>&1
