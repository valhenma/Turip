@echo off
REM Cambia las rutas si es necesario
SET OLLAMA_PATH=C:\Users\marti\AppData\Local\Programs\Ollama\ollama.exe
SET PYTHON_PATH=C:\Users\marti\AppData\Local\Programs\Python\Python312\python.exe
SET ROBOT_PATH=C:\Users\marti\OneDrive\Escritorio\Robot

REM 1️⃣ Abrir Ollama en una ventana nueva
start cmd /k "%OLLAMA_PATH% serve"

REM Esperar 3 segundos para que Ollama inicie
timeout /t 3

REM 2️⃣ Abrir robot.py en otra ventana nueva
start cmd /k "cd /d %ROBOT_PATH% && %PYTHON_PATH% robot.py"