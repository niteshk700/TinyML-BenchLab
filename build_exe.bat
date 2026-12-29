@echo off
REM One-click builder for Windows desktop executable: TinyML_BenchLab.exe
cd /d "%~dp0"
echo Installing dependencies...
python -m pip install --upgrade pip pyinstaller pyserial numpy scipy pandas reportlab openpyxl
echo Building TinyML_BenchLab.exe ...
python -m PyInstaller --noconfirm --onefile --windowed --name TinyML_BenchLab --hidden-import benchlab --hidden-import benchlab.config --hidden-import benchlab.db --hidden-import benchlab.hardware --hidden-import benchlab.firmware --hidden-import benchlab.feasibility --hidden-import benchlab.stats_engine --hidden-import benchlab.reports --hidden-import benchlab.ui_html app.py
echo.
if exist "dist\TinyML_BenchLab.exe" (
    echo DONE! Double-click: dist\TinyML_BenchLab.exe
) else (
    echo Build failed. Check messages above.
)
pause
