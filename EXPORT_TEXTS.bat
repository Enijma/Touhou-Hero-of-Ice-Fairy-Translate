@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo ========================================================
echo   Touhou Hero of Ice Fairy - Export Texts
echo ========================================================
python "Translation_Toolkit\export_translation.py"
echo.
pause
