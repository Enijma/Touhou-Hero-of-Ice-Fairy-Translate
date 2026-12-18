@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo ========================================================
echo   Touhou Hero of Ice Fairy - Сборка видео-катсцен
echo ========================================================
python "Translation_Toolkit\build_patch_videos.py"
echo.
pause
