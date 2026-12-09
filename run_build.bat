@echo off
cd /d "c:\Users\Admin\Workspaces\FinnacleDesk"
uv run build_index.py > build_output.txt 2>&1
