@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo ========================================================
echo   Touhou Hero of Ice Fairy - Build Russian Patch
echo ========================================================
python "Translation_Toolkit\build_patch.py"
echo.
pause
