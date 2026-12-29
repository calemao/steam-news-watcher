@echo off
cd /d "%~dp0"
python vigia.py >> vigia.log 2>&1
