@echo off
cd /d "c:\Users\Admin\Workspaces\FinnacleDesk"
git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_" > key_check.txt 2>&1
