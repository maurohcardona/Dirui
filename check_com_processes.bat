@echo off
echo ========================================
echo Buscando procesos usando puertos COM
echo ========================================
echo.

REM Buscar procesos que puedan estar usando puertos COM
echo Procesos de LabConnect o Java:
tasklist | findstr /i "java labconnect"

echo.
echo Procesos que acceden a puertos seriales:
wmic process where "name like '%%java%%' or name like '%%labconnect%%'" get ProcessId,Name,CommandLine 2>nul

echo.
echo ========================================
echo.
echo Para cerrar un proceso, usa:
echo   taskkill /F /PID [numero_proceso]
echo.
pause
