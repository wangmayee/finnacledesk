@echo off
cd /d "c:\Users\Admin\Workspaces\FinnacleDesk"
uv run ask.py "What is my meal limit?" --as E012 > ask1_output.txt 2>&1
