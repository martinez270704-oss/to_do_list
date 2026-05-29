@echo off
if not exist .tools\start.ps1 (
    echo No se encontro el script .tools\start.ps1
    exit /b 1
)
powershell -ExecutionPolicy Bypass -File .tools\start.ps1
