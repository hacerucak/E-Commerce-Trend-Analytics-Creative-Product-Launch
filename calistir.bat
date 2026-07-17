@echo off
REM Bu dosyanın bulunduğu klasöre geç (sabit yol yok — taşınabilir)
cd /d "%~dp0"
python etsy_toplayici.py
REM Task Scheduler'da çalışırken pencerenin hemen kapanmaması için:
REM pause
