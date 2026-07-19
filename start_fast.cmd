@echo off
setlocal
echo Starting application on http://127.0.0.1:8000 ...
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 3000 --reload
endlocal
