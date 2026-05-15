@echo off
setlocal

echo ============================================================
echo Abaqus mesh rajzolo Python script - inditas
echo ============================================================
echo.

REM --- Python script neve ---
set "PY_SCRIPT=draw_mesh.py"

REM --- Python ellenorzese ---
where py >nul 2>nul
if %errorlevel%==0 (
    set "PYTHON_CMD=py -3"
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        set "PYTHON_CMD=python"
    ) else (
        echo [HIBA] Nem talalhato Python.
        echo Telepitsd a Pythont, vagy ellenorizd, hogy benne van-e a PATH-ban.
        pause
        exit /b 1
    )
)

echo [OK] Python parancs: %PYTHON_CMD%
echo.

REM --- Python script letezese ---
if not exist "%PY_SCRIPT%" (
    echo [HIBA] Nem talalhato a Python script:
    echo %PY_SCRIPT%
    echo.
    echo Tedd ezt a BAT fajlt ugyanabba a mappaba, ahol a Python script van,
    echo vagy ird at a PY_SCRIPT valtozot a BAT elejen.
    pause
    exit /b 1
)

echo [OK] Python script megtalalva: %PY_SCRIPT%
echo.

REM --- Szükséges csomagok ellenorzese / telepitese ---
echo Szükséges Python csomagok ellenorzese...
%PYTHON_CMD% -c "import matplotlib, numpy" >nul 2>nul

if errorlevel 1 (
    echo [FIGYELEM] Hianyzik valamelyik csomag. Telepites indul...
    %PYTHON_CMD% -m pip install --upgrade pip
    %PYTHON_CMD% -m pip install matplotlib numpy

    if errorlevel 1 (
        echo.
        echo [HIBA] A csomagok telepitese nem sikerult.
        pause
        exit /b 1
    )
) else (
    echo [OK] matplotlib es numpy elerheto.
)

echo.

REM --- Script futtatasa ---
echo Mesh rajzolas inditasa...
echo.

%PYTHON_CMD% "%PY_SCRIPT%"

if errorlevel 1 (
    echo.
    echo [HIBA] A Python script futasa soran hiba tortent.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Kesz. Az EPS es PNG fajlok elkeszultek.
echo ============================================================
pause
endlocal