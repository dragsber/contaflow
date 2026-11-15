@echo off
setlocal
cd /d "%~dp0..\.."
set "UI_PY=prototypes\ui\.venv-ui1\Scripts\python.exe"
if exist "%UI_PY%" goto run
py -3.12 -m venv prototypes\ui\.venv-ui1
if errorlevel 1 goto error
:run
"%UI_PY%" -m pip install sv-ttk==2.6.1
if errorlevel 1 goto error
"%UI_PY%" -m prototypes.ui2.run
if errorlevel 1 goto error
exit /b 0
:error
echo Avvio fallito. Consulta prototypes\ui2\README.md. Nessuna installazione globale.
pause
exit /b 1
