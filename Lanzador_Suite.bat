@echo off
setlocal
cd /d "%~dp0"
title BLACKWELL TOOLBOX v3.2 - PORTABLE GLOBAL
color 0B

echo ======================================================
echo          BLACKWELL TOOLBOX - INSTALADOR PORTATIL
echo ======================================================

:: 1. Verificación de Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Python no detectado.
    pause
    exit /b
)

:: 2. Creación del VENV (si no existe)
if not exist "venv\Scripts\activate.bat" (
    color 0E
    echo [!] Configurando nucleos globales por primera vez...
    python -m venv venv
    call venv\Scripts\activate
    echo [!] Instalando nucleos NVIDIA Blackwell...
    pip install torch torchvision --index-url https://download.pytorch.org/whl/nightly/cu128
    pip install -r requirements.txt
    cls
    color 0B
)

:: 3. Lanzamiento
call venv\Scripts\activate
echo [OK] Iniciando Blackwell_Toolbox.py...
python Blackwell_Toolbox.py

if %errorlevel% neq 0 (
    color 0C
    echo [ALERTA] Fallo al iniciar el motor global.
    pause
)