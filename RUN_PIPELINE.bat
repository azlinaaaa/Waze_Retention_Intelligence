@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto failed
.venv\Scripts\python.exe -m src.pipeline || goto failed
.venv\Scripts\python.exe -m src.make_assets || goto failed
.venv\Scripts\python.exe -m src.build_dashboard || goto failed
.venv\Scripts\python.exe -m unittest discover -s tests -p test_pipeline.py -v || goto failed
echo Complete. Open dashboard\index.html.
pause
exit /b 0
:failed
echo A step failed. Inspect the output and logs.
pause
exit /b 1
