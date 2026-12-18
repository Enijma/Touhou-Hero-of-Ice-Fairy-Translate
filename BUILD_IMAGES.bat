@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo ========================================================
echo   Touhou Hero of Ice Fairy - Сборка картинок перевода
echo ========================================================
python "Translation_Toolkit\build_patch_images.py"
python "Translation_Toolkit\build_patch_extra_images.py"
python "Translation_Toolkit\render_dlc2_endings.py"
echo.
pause

