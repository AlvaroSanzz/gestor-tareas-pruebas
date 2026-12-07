<#
.SYNOPSIS
    Instala el entorno de pruebas del gestor de tareas.

.DESCRIPTION
    1. Comprueba que Python está disponible.
    2. Crea el entorno virtual .venv (o reutiliza el existente).
    3. Instala las dependencias de requirements-dev.txt (aplicación + pruebas).
    4. Descarga Chromium para las pruebas de interfaz con Playwright.

    Compatible con Windows PowerShell 5.1 y PowerShell 7.

.PARAMETER Python
    Comando o ruta del intérprete de Python con el que crear el entorno.
    Por defecto, "python".

.PARAMETER Recrear
    Borra el entorno virtual existente y lo crea de nuevo.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1 -Recrear
#>
[CmdletBinding()]
param(
    [string]$Python = "python",
    [switch]$Recrear
)

$ErrorActionPreference = "Stop"

# Carpeta raíz del proyecto (la que contiene la carpeta scripts).
$raiz = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $raiz ".venv"
$pythonVenv = Join-Path $venv "Scripts\python.exe"

function Write-Paso([string]$texto) {
    Write-Host ""
    Write-Host "==> $texto" -ForegroundColor Cyan
}

function Assert-CodigoSalida([string]$queFallo) {
    # Los programas externos (python, pip) no lanzan excepciones: se
    # comprueba su código de salida.
    if ($LASTEXITCODE -ne 0) {
        throw "$queFallo (código de salida $LASTEXITCODE)."
    }
}

Push-Location $raiz
try {
    Write-Paso "Comprobando Python"
    if (-not (Get-Command $Python -ErrorAction SilentlyContinue)) {
        throw "No se encuentra '$Python'. Instala Python 3.10 o superior y marca 'Add python.exe to PATH', o indica la ruta con -Python."
    }
    & $Python --version
    Assert-CodigoSalida "No se ha podido ejecutar Python"

    if ((Test-Path $venv) -and $Recrear) {
        Write-Paso "Borrando el entorno virtual existente"
        Remove-Item -Recurse -Force $venv
    }

    if (Test-Path $pythonVenv) {
        Write-Paso "Reutilizando el entorno virtual existente (.venv). Usa -Recrear para crearlo de nuevo."
    }
    else {
        Write-Paso "Creando el entorno virtual (.venv)"
        & $Python -m venv $venv
        Assert-CodigoSalida "No se ha podido crear el entorno virtual"
    }

    Write-Paso "Instalando las dependencias de requirements-dev.txt"
    & $pythonVenv -m pip install -r (Join-Path $raiz "requirements-dev.txt")
    Assert-CodigoSalida "No se han podido instalar las dependencias"

    Write-Paso "Descargando Chromium para Playwright (la primera vez tarda unos minutos)"
    & $pythonVenv -m playwright install chromium
    Assert-CodigoSalida "No se ha podido descargar Chromium"

    Write-Paso "Versiones instaladas"
    & $pythonVenv -m pip list 2>$null |
        Select-String -Pattern "^(Flask|pytest|pytest-cov|coverage|pytest-playwright|playwright) "

    Write-Host ""
    Write-Host "Entorno de pruebas instalado. Para ejecutar las pruebas:" -ForegroundColor Green
    Write-Host "    powershell -ExecutionPolicy Bypass -File scripts\probar.ps1"
}
finally {
    Pop-Location
}
