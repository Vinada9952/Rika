@echo off
rem Installation de Rika depuis les sources (Windows) : depot, environnement, initialisation.
setlocal EnableExtensions
set "REPO_URL=https://github.com/Vinada9952/Rika.git"
if "%RIKA_SRC%"=="" (set "TARGET=%LOCALAPPDATA%\Rika-src") else (set "TARGET=%RIKA_SRC%")

where git >nul 2>nul
if errorlevel 1 (
    echo git est requis : winget install --id Git.Git -e
    exit /b 1
)
where uv >nul 2>nul
if errorlevel 1 (
    echo Installation de uv...
    powershell -NoProfile -ExecutionPolicy ByPass -Command "irm https://astral.sh/uv/install.ps1 | iex"
    set "PATH=%USERPROFILE%\.local\bin;%PATH%"
)

rem deja dans une copie du depot ? (script lance depuis setup\, ou dossier courant)
set "IN_REPO=0"
if exist "%~dp0..\pyproject.toml" (
    findstr /b /c:"name = \"rika\"" "%~dp0..\pyproject.toml" >nul 2>nul
    if not errorlevel 1 for %%I in ("%~dp0..") do set "TARGET=%%~fI" & set "IN_REPO=1"
)
if "%IN_REPO%"=="0" if exist pyproject.toml (
    findstr /b /c:"name = \"rika\"" pyproject.toml >nul 2>nul
    if not errorlevel 1 set "TARGET=%CD%" & set "IN_REPO=1"
)
rem copie locale : utilisee telle quelle ; sinon clone ou mise a jour
if "%IN_REPO%"=="0" (
    if not exist "%TARGET%\.git" (
        git clone "%REPO_URL%" "%TARGET%"
        if errorlevel 1 exit /b 1
    ) else (
        git -C "%TARGET%" pull --ff-only
    )
)

cd /d "%TARGET%"
call uv sync
if errorlevel 1 exit /b 1
call uv run rika setup
if errorlevel 1 exit /b 1
echo.
echo Installation terminee. Lancez Rika avec :  cd /d "%TARGET%" ^&^& uv run rika
endlocal
