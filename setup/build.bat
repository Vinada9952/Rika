@echo off
rem Construit Rika en local pour Windows : compilation Nuitka puis installeur .msi (WiX 5).
rem
rem   setup\build.bat           compile puis cree dist\Rika-<version>-x64.msi
rem   setup\build.bat --skip-compile  reutilise build\dist deja compile
rem
rem Prerequis : Git/Python ne sont pas requis (uv gere Python 3.12). Un compilateur C est necessaire :
rem Visual Studio Build Tools, ou MinGW telecharge automatiquement par Nuitka.
rem uv et WiX sont installes automatiquement s'ils manquent (WiX demande le SDK .NET).
setlocal EnableExtensions
cd /d "%~dp0.."

set "SKIP_COMPILE=0"
if /i "%~1"=="--skip-compile" set "SKIP_COMPILE=1"
set "WIX_VERSION=5.0.2"

where uv >nul 2>nul
if errorlevel 1 (
    echo Installation de uv...
    powershell -NoProfile -ExecutionPolicy ByPass -Command "irm https://astral.sh/uv/install.ps1 | iex"
    if errorlevel 1 goto :fail
    set "PATH=%USERPROFILE%\.local\bin;%PATH%"
)
where uv >nul 2>nul
if errorlevel 1 (
    echo uv est introuvable : relancez ce terminal ou installez-le : https://docs.astral.sh/uv/
    goto :fail
)

set "VERSION="
for /f "delims=" %%v in ('uv run --no-project python setup\scripts\get_version.py') do set "VERSION=%%v"
if not defined VERSION (
    echo Impossible de lire la version.
    goto :fail
)
echo == Rika %VERSION% ==

where wix >nul 2>nul
if errorlevel 1 (
    where dotnet >nul 2>nul
    if errorlevel 1 (
        echo Le SDK .NET est requis pour installer WiX.
        echo Installation : winget install --id Microsoft.DotNet.SDK.8 -e   puis relancez ce terminal et setup\build.bat.
        goto :fail
    )
    echo Installation de WiX %WIX_VERSION%...
    dotnet tool install --global wix --version %WIX_VERSION%
    if errorlevel 1 goto :fail
    set "PATH=%PATH%;%USERPROFILE%\.dotnet\tools"
)
where wix >nul 2>nul
if errorlevel 1 (
    echo wix est introuvable apres installation : ouvrez un nouveau terminal puis relancez setup\build.bat.
    goto :fail
)

call uv sync --group dev
if errorlevel 1 goto :fail

if "%SKIP_COMPILE%"=="1" (
    if not exist build\dist\rika.exe (
        echo --skip-compile : build\dist\rika.exe n'existe pas encore.
        goto :fail
    )
    echo Compilation ignoree ^(build\dist reutilise^).
) else (
    call uv run python setup\scripts\build_nuitka.py
    if errorlevel 1 goto :fail
)

if not exist dist mkdir dist
wix build setup\packaging\windows\rika.wxs -arch x64 -d Version=%VERSION% -d "SourceDir=%CD%\build\dist" -o "dist\Rika-%VERSION%-x64.msi"
if errorlevel 1 goto :fail

echo.
echo MSI genere : dist\Rika-%VERSION%-x64.msi
endlocal
exit /b 0

:fail
echo.
echo ECHEC de la construction.
endlocal
exit /b 1
