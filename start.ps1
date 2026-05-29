$ErrorActionPreference = 'Stop'

$project = Split-Path -Parent $MyInvocation.MyCommand.Definition
$toolsScript = Join-Path $project '.tools\start.ps1'

if (-not (Test-Path $toolsScript)) {
    Write-Error 'No se encontró el script de inicio en .tools\start.ps1'
    exit 1
}

& $toolsScript
