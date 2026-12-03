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

rem deja dans une copie du depot ?
if exist pyproject.toml (
    findstr /b /c:"name = \"rika\"" pyproject.toml >nul 2>nul
    if not errorlevel 1 set "TARGET=%CD%"
)
if not exist "%TARGET%\.git" (
    git clone "%REPO_URL%" "%TARGET%"
    if errorlevel 1 exit /b 1
) else (
    git -C "%TARGET%" pull --ff-only
)

cd /d "%TARGET%"
call uv sync
if errorlevel 1 exit /b 1
call uv run rika setup
if errorlevel 1 exit /b 1
echo.
echo Installation terminee. Lancez Rika avec :  cd /d "%TARGET%" ^&^& uv run rika
endlocal
