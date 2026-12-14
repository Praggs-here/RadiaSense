@echo off
cd /d %~dp0
python -m pip install -r backend\requirements.txt
start "RadiaSense API" cmd /k "cd backend && python -m uvicorn main:app --port 8001"
cd frontend && call npm install && start "RadiaSense UI" cmd /k "npm run dev -- --host 127.0.0.1"
timeout /t 8 >nul & start http://127.0.0.1:5174
