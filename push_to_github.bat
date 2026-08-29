@echo off
title Push OpenClaw Turbo Plugin V2 vers GitHub
cd /d "%~dp0"
echo ========================================================
echo   PUSH OPENCLAW TURBO PLUGIN V2 VERS GITHUB
echo ========================================================
echo.
echo Cible : https://github.com/rvigoo/openclaw-turbo-bundle5.git
echo Branche : main
echo.
git push -u origin main
echo.
if %ERRORLEVEL% EQU 0 (
    echo [SUCCES] Le plugin est en ligne sur votre GitHub !
) else (
    echo [INFO] Si le depot n'existe pas encore sur GitHub :
    echo 1. Creez un nouveau depot nomme : openclaw-turbo-bundle5 sur https://github.com/new
    echo 2. Relancez ce fichier push_to_github.bat !
)
pause
