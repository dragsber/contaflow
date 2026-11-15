@echo off
setlocal
cd /d "%~dp0..\.."
set "UI_PY=prototypes\ui\.venv-ui1\Scripts\python.exe"
if exist "%UI_PY%" goto menu
py -3.12 -m venv prototypes\ui\.venv-ui1
if errorlevel 1 goto python_error
:menu
cls
echo ContaFlow UI-1B - SOLO DATI SINTETICI
echo 1. Tema nativo
echo 2. ttkbootstrap
echo 3. sv-ttk
echo 4. Installa/verifica temi nel solo ambiente del prototipo
echo 5. Test del prototipo
echo 0. Esci
choice /c 123450 /n /m "Scegli: "
if errorlevel 6 exit /b 0
if errorlevel 5 goto tests
if errorlevel 4 goto install
if errorlevel 3 goto sun
if errorlevel 2 goto bootstrap
"%UI_PY%" -m prototypes.ui.run --tema nativo
goto result
:sun
"%UI_PY%" -m prototypes.ui.run --tema sv-ttk
goto result
:bootstrap
"%UI_PY%" -m prototypes.ui.run --tema ttkbootstrap
goto result
:install
"%UI_PY%" -m pip install -r prototypes\ui\requirements-prototype.txt
if errorlevel 1 goto install_error
"%UI_PY%" -m pip check
goto result
:tests
"%UI_PY%" -m unittest discover -s prototypes\ui -v
:result
if errorlevel 1 echo Operazione fallita. Leggi il messaggio sopra; per i temi usa prima l'opzione 4.
pause
goto menu
:install_error
echo Installazione non riuscita. Verifica la rete e le restrizioni del PC.
echo Istruzioni manuali in prototypes\ui\README.md. Nessuna installazione globale.
pause
goto menu
:python_error
echo Serve Python 3.12 con Tcl/Tk e il launcher py. Consulta README.md.
pause
exit /b 1
