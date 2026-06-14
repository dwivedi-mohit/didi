@echo off
REM SIOP Pipeline Daily Run
cd /d "E:\DIDI PROJECT 3"
call .venv\Scripts\activate.bat
python -m pipeline.run --all --env prod >> logs\scheduled_run.log 2>&1
