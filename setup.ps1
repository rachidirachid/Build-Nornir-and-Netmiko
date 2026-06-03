# setup.ps1 — prépare l'environnement de développement sur un nouveau PC.
# Usage : ouvrir PowerShell dans ce dossier puis :  .\setup.ps1
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $here

if (-not (Test-Path ".\.venv")) {
    Write-Host "Création du venv .venv ..."
    python -m venv .venv
}
Write-Host "Installation des dépendances ..."
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
Write-Host "OK. Lance la collecte avec :  .\.venv\Scripts\python.exe collect.py --help"
