@echo off
setlocal
cd /d "%~dp0"
if not exist "outputs" mkdir "outputs"
set "GUI=sumo-gui.exe"
if defined SUMO_HOME if exist "%SUMO_HOME%\bin\sumo-gui.exe" set "GUI=%SUMO_HOME%\bin\sumo-gui.exe"
"%GUI%" -c "B_CANDIDATE.sumocfg"
if errorlevel 1 (
  echo.
  echo If SUMO-GUI was not found, install SUMO 1.27.1 and set SUMO_HOME,
  echo or open B_CANDIDATE.sumocfg manually using File ^> Open in SUMO-GUI.
  pause
)
