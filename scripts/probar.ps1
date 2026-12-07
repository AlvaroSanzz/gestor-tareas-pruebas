<#
.SYNOPSIS
    Ejecuta las pruebas del gestor de tareas y guarda la salida en logs\.

.DESCRIPTION
    Ejecuta pytest con el entorno virtual .venv (no hace falta activarlo).
    La salida se muestra en pantalla y se guarda también en un archivo
    logs\pruebas_AAAA-MM-DD_HH-mm-ss_<nivel>.log como evidencia de la
    ejecución. La carpeta logs\ no se sube a git.

    Compatible con Windows PowerShell 5.1 y PowerShell 7.

.PARAMETER Nivel
    todas (por defecto), unitarias, integracion o interfaz.

.PARAMETER Cobertura
    Mide la cobertura de líneas y ramas y genera el informe HTML en
    htmlcov\index.html. La cobertura se mide solo con las pruebas
    unitarias y de integración:
      - Con -Nivel todas: primero unitarias + integración con cobertura
        (debe alcanzar el umbral de .coveragerc) y después las de interfaz.
      - Con -Nivel unitarias o integracion: se mide, pero sin exigir el
        umbral, porque un nivel solo no cubre todo el código.
      - Con -Nivel interfaz no está permitido.

.PARAMETER Visible
    Muestra el navegador en las pruebas de interfaz y espera medio segundo
    entre acciones, para seguirlas o hacer capturas.

.PARAMETER Filtro
    Ejecuta solo las pruebas cuyo nombre coincide (opción -k de pytest).
    Ejemplo: -Filtro buscar. Con -Cobertura, la cobertura se mide pero sin
    exigir el umbral, porque solo se ejecuta una parte de las pruebas.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\probar.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\probar.ps1 -Cobertura

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\probar.ps1 -Nivel interfaz -Visible
#>
[CmdletBinding()]
param(
    [ValidateSet("todas", "unitarias", "integracion", "interfaz")]
    [string]$Nivel = "todas",
    [switch]$Cobertura,
    [switch]$Visible,
    [string]$Filtro
)

$ErrorActionPreference = "Stop"

$raiz = Split-Path -Parent $PSScriptRoot
$python = Join-Path $raiz ".venv\Scripts\python.exe"
$carpetaLogs = Join-Path $raiz "logs"

if (-not (Test-Path $python)) {
    Write-Host "No existe el entorno virtual. Ejecuta antes:" -ForegroundColor Red
    Write-Host "    powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1"
    exit 1
}
if ($Cobertura -and $Nivel -eq "interfaz") {
    Write-Host "La cobertura se mide sin las pruebas de interfaz: usa -Nivel todas, unitarias o integracion." -ForegroundColor Red
    exit 1
}

# ---------------------------------------------------------------------------
# Ejecuciones de pytest que hay que hacer (una o dos)
# ---------------------------------------------------------------------------

$marcadores = @{ unitarias = "unitaria"; integracion = "integracion"; interfaz = "interfaz" }
$argsCobertura = @("--cov", "--cov-report=term-missing", "--cov-report=html")
$argsVisible = @("--headed", "--slowmo", "500")

$ejecuciones = @()
if ($Nivel -eq "todas" -and $Cobertura) {
    $ejecuciones += , @{ Nombre = "unitarias + integración, con cobertura"
                         Args   = @("-m", "not interfaz") + $argsCobertura }
    $ejecuciones += , @{ Nombre = "interfaz"; Args = @("-m", "interfaz") }
}
elseif ($Nivel -eq "todas") {
    $ejecuciones += , @{ Nombre = "todas"; Args = @() }
}
else {
    $argumentos = @("-m", $marcadores[$Nivel])
    if ($Cobertura) {
        # Un nivel solo no cubre todo el código: se mide sin exigir el umbral.
        $argumentos += $argsCobertura + @("--cov-fail-under=0")
    }
    $ejecuciones += , @{ Nombre = $Nivel; Args = $argumentos }
}

foreach ($ejecucion in $ejecuciones) {
    if ($Visible -and ($Nivel -eq "todas" -or $Nivel -eq "interfaz")) {
        $ejecucion.Args += $argsVisible
    }
    if ($Filtro) {
        $ejecucion.Args += @("-k", $Filtro)
        # Con un filtro solo se ejecuta una parte: no se exige el umbral.
        if (($ejecucion.Args -contains "--cov") -and
            ($ejecucion.Args -notcontains "--cov-fail-under=0")) {
            $ejecucion.Args += @("--cov-fail-under=0")
        }
    }
}

# ---------------------------------------------------------------------------
# Archivo de log
# ---------------------------------------------------------------------------

New-Item -ItemType Directory -Force -Path $carpetaLogs | Out-Null
$marcaTiempo = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$log = Join-Path $carpetaLogs "pruebas_${marcaTiempo}_$Nivel.log"

$cabecera = @(
    "Gestor de tareas - ejecución de pruebas",
    "Fecha:     $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')",
    "Equipo:    $env:COMPUTERNAME",
    "Nivel:     $Nivel",
    "Cobertura: $(if ($Cobertura) { 'sí' } else { 'no' })",
    "Python:    $(& $python --version 2>&1)",
    ""
)
Set-Content -Path $log -Value $cabecera -Encoding UTF8

function Write-Linea([string]$texto, [string]$color) {
    # Muestra la línea en pantalla y la añade al log.
    if ($color) { Write-Host $texto -ForegroundColor $color } else { Write-Host $texto }
    Add-Content -Path $log -Value $texto -Encoding UTF8
}

# ---------------------------------------------------------------------------
# Ejecución
# ---------------------------------------------------------------------------

# Python escribe en UTF-8 y la consola lo lee como UTF-8, para que las
# tildes y la ñ de los nombres de las pruebas salgan bien en pantalla y en
# el log.
$env:PYTHONIOENCODING = "utf-8"
$codificacionAnterior = [Console]::OutputEncoding
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false

$resultadoFinal = 0
Push-Location $raiz
try {
    foreach ($ejecucion in $ejecuciones) {
        # Comando tal como se escribiría a mano (con comillas si hace falta)
        $textoArgs = $ejecucion.Args | ForEach-Object {
            if ($_ -match "\s") { "`"$_`"" } else { $_ }
        }
        $comando = "python -m pytest " + ($textoArgs -join " ")
        Write-Linea "==> Pruebas: $($ejecucion.Nombre)" "Cyan"
        Write-Linea "    $comando" "DarkGray"
        Write-Linea ""

        # En PowerShell 5.1, "2>&1" convierte cada línea de error de un
        # programa externo en un error de PowerShell; con "Continue" no
        # detiene el script, y "$_" lo vuelve a convertir en texto.
        $ErrorActionPreference = "Continue"
        & $python -m pytest @($ejecucion.Args) 2>&1 | ForEach-Object { Write-Linea "$_" }
        $codigo = $LASTEXITCODE
        $ErrorActionPreference = "Stop"

        # Código 5 de pytest: ninguna prueba seleccionada. Con un filtro es
        # normal que un grupo no tenga ninguna que coincida.
        if ($codigo -eq 5 -and $Filtro) {
            Write-Linea "Ninguna prueba de este grupo coincide con el filtro."
            $codigo = 0
        }

        Write-Linea ""
        Write-Linea "Código de salida: $codigo"
        Write-Linea ""
        if ($codigo -ne 0) { $resultadoFinal = $codigo }
    }
}
finally {
    Pop-Location
    [Console]::OutputEncoding = $codificacionAnterior
}

if ($resultadoFinal -eq 0) {
    Write-Linea "RESULTADO: todas las pruebas han pasado." "Green"
}
else {
    Write-Linea "RESULTADO: hay pruebas que han fallado (código $resultadoFinal)." "Red"
}
if ($Cobertura) {
    Write-Host "Informe de cobertura: htmlcov\index.html"
}
Write-Host "Log de esta ejecución: logs\$(Split-Path -Leaf $log)"
exit $resultadoFinal
