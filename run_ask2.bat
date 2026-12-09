@echo off
cd /d "c:\Users\Admin\Workspaces\FinnacleDesk"
uv run ask.py "What does rule FIN-099 say?" --as E012 > ask2_output.txt 2>&1
