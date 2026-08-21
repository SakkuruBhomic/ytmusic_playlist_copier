@echo off
cd /d "%~dp0"
rem Try the 'py' launcher first, then 'python', otherwise show instructions.
where py >nul 2>&1
if %errorlevel%==0 (
	py -m pip install -r requirements.txt
	py ytmusic_playlist_copier.py
	exit /b
)

where python >nul 2>&1
if %errorlevel%==0 (
	python -m pip install -r requirements.txt
	python ytmusic_playlist_copier.py
	exit /b
)

echo Python not found. Install Python from https://www.python.org/ and enable "Add Python to PATH" during install.
pause
