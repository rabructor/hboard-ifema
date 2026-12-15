@echo off
REM Regenera el dashboard de IFEMA en la carpeta "public" junto a este archivo.
cd /d "%~dp0"
python update_dashboard.py >> actualizar.log 2>&1
