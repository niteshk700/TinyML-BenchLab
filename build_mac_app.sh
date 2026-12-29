#!/usr/bin/env bash
# One-click builder for macOS desktop app: TinyML_BenchLab.app
set -e
cd "$(dirname "$0")"
python3 -m pip install --upgrade pyinstaller pyserial numpy scipy pandas reportlab openpyxl
python3 -m PyInstaller --noconfirm --onedir --windowed --name TinyML_BenchLab --hidden-import benchlab --hidden-import benchlab.config --hidden-import benchlab.db --hidden-import benchlab.hardware --hidden-import benchlab.firmware --hidden-import benchlab.feasibility --hidden-import benchlab.stats_engine --hidden-import benchlab.reports --hidden-import benchlab.ui_html app.py
echo "DONE! Double-click: dist/TinyML_BenchLab.app"
