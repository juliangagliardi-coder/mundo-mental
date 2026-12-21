@echo off
rem Abre el cerebro 3D de Mundo Mental en el navegador. Cierra esta ventana (o Ctrl+C) para apagarlo.
cd /d "%~dp0"
python -m mundo_mental visor --proyecto "%~dp0."
pause
