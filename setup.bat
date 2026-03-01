@echo off
REM Installation script for UML Diagram Generator (Windows)

echo ========================================
echo UML Diagram Generator - Setup Script
echo ========================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)
echo.

REM Create virtual environment (optional but recommended)
echo Creating virtual environment...
python -m venv venv
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip
echo.

REM Install requirements
echo Installing required packages...
pip install -r requirements.txt
echo.

REM Download spaCy model
echo Downloading spaCy language model...
python -m spacy download en_core_web_sm
echo.

REM Run test script
echo Running system tests...
python test_system.py
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To use the system:
echo 1. Activate virtual environment: venv\Scripts\activate.bat
echo 2. Run: python main.py examples\sample_srs.txt
echo.
pause
