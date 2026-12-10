@echo off
chcp 65001 >nul
title Installera Fabriken
echo ================================================
echo    Installerar Fabriken
echo ================================================
echo.

rem --- Hitta Python (py-startaren följer med installationen från python.org)
set "PY="
where py >nul 2>nul && set "PY=py"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if not defined PY goto nopython
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if errorlevel 1 goto nopython

echo Hittade Python:
%PY% -c "import sys; print('  version', sys.version.split()[0]); print('  ', sys.executable)"
echo.
echo Installerar Fabriken och pygame-ce (kräver internet) ...
echo.
set "WHEEL="
for %%f in ("%~dp0paket\fabriken-*.whl") do set "WHEEL=%%f"
if not defined WHEEL goto nowheel
%PY% -m pip install --upgrade "%WHEEL%"
if errorlevel 1 goto piperror

echo.
%PY% -c "import fabriken, pygame; print('Fabriken', fabriken.__version__, 'är installerad!')"
if errorlevel 1 goto piperror
echo.
echo ================================================
echo    KLART!
echo ================================================
echo.
echo Öppna Thonny och kontrollera att Thonny använder samma Python
echo som står ovan (Verktyg - Alternativ - Tolk).
echo Öppna sedan uppgifter\0-1_tand_lampan.py och tryck F5.
echo.
pause
exit /b 0

:nopython
echo HITTAR INTE PYTHON 3.10 ELLER NYARE.
echo.
echo Installera Python från https://www.python.org/downloads/
echo Kryssa i "Add python.exe to PATH" i installationen.
echo Kör sedan den här filen igen.
echo.
pause
exit /b 1

:nowheel
echo HITTAR INTE INSTALLATIONSFILEN I MAPPEN "paket".
echo Packa upp hela zip-filen innan du kör installera.bat.
echo.
pause
exit /b 1

:piperror
echo.
echo INSTALLATIONEN MISSLYCKADES.
echo Kontrollera att datorn är ansluten till internet och försök igen.
echo Fungerar det ändå inte: ta en skärmbild av det här fönstret och visa läraren.
echo.
pause
exit /b 1
