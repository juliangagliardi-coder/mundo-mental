@echo off
cd /d "%~dp0"

set MUNDO_MENTAL_API_KEY=7777777
set MUNDO_MENTAL_MODELO=tierra
set MUNDO_MENTAL_API_URL=http://127.0.0.1:8080/v1

if exist .mente\PARAR del .mente\PARAR

echo 1/4 Arrancando el modelo (la primera vez descarga y tarda)...
start "Modelo" cmd /k llama-server -hf Qwen/Qwen2.5-3B-Instruct-GGUF:Q4_K_M --port 8080 -c 8192 -t 6 -np 1

echo Esperando 20 segundos a que el modelo cargue...
timeout /t 20 /nobreak >nul

echo 2/4 Arrancando la voz de Tierra...
start "Voz de Tierra" cmd /k python -m mundo_mental.responder_lab --raiz .mente

echo 3/4 Arrancando el aprendizaje automatico...
start "Aprendizaje" cmd /k python -m mundo_mental.aprender_auto --raiz .mente

echo 4/4 Arrancando la pagina...
start "Pagina" cmd /k python -m mundo_mental.servidor_lab --raiz .mente --puerto 8765

timeout /t 4 /nobreak >nul
start http://127.0.0.1:8765

echo.
echo Listo. Se abren 4 ventanas negras: no las cierres mientras uses Tierra.
echo Para parar todo, cierra esas 4 ventanas.
pause
