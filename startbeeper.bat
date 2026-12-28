@echo off
title TimeBeeper
pip install -r requirements.txt -q --disable-pip-version-check 2>nul
python timebeeper.py
pause
