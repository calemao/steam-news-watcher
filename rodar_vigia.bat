@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
python vigia.py >> vigia.log 2>&1
