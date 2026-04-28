@echo off
REM Start the AI Car Fault Diagnosis Web Chatbot
cls
echo.
echo ============================================================
echo   AI Car Fault Diagnosis - Web Chatbot
echo ============================================================
echo.
if exist ".venv\Scripts\python.exe" (
	".venv\Scripts\python.exe" -c "import sys"
	if errorlevel 1 (
		echo Existing virtual environment is broken. Recreating...
		rmdir /s /q .venv
		python -m venv .venv
	)
) else (
	echo Creating local virtual environment...
	python -m venv .venv
)
echo Installing dependencies...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if not exist "models\random_forest_model.pkl" (
	echo Models not found. Training models...
	".venv\Scripts\python.exe" -m src.core.train_model
)
echo Starting Flask server...
echo.
".venv\Scripts\python.exe" -m src.web.app
pause
