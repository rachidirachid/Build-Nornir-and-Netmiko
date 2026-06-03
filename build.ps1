# build.ps1 — produit dist\collect.exe (autonome, sans Python requis à l'exécution).
# Usage : ouvrir PowerShell dans ce dossier puis :  .\build.ps1
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $here

if (-not (Test-Path ".\.venv")) { python -m venv .venv }
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

# --collect-all embarque code + données + métadonnées des plugins Nornir/Netmiko
# (sinon la découverte des plugins échoue dans l'exe figé).
& .\.venv\Scripts\python.exe -m PyInstaller --onefile --name collect `
    --collect-all nornir `
    --collect-all nornir_netmiko `
    --collect-all netmiko `
    collect.py

Write-Host "Exe généré : dist\collect.exe"
Write-Host "Place commands\ et devices.csv à côté de dist\collect.exe, puis lance : .\dist\collect.exe"
