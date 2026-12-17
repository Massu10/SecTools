<#
.SYNOPSIS
    Sobe, gerencia ou para toda a stack Docker da Amanhecer Labs
    (Plataforma React+FastAPI + MongoDB + Lab 01 alvo e atacante).
.EXAMPLE
    .\plataforma\subir.ps1
    .\plataforma\subir.ps1 -ShellAtacante
    .\plataforma\subir.ps1 -Parar
#>
param(
    [switch]$ShellAtacante,
    [switch]$Parar,
    [switch]$Rebuild
)

$ErrorActionPreference = 'Stop'
$PlataformaDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Push-Location $PlataformaDir
try {
    if ($Parar) {
        Write-Host '[info] Encerrando containers da Amanhecer Labs...' -ForegroundColor Yellow
        docker compose down
        return
    }

    if ($ShellAtacante) {
        Write-Host '[info] Abrindo shell do container atacante (alvo em alvo-rede / 172.29.0.20)...' -ForegroundColor Cyan
        docker exec -it amanhecer-lab01-atacante bash
        return
    }

    Write-Host '[info] Subindo Amanhecer Labs via Docker Compose...' -ForegroundColor Cyan
    if ($Rebuild) {
        docker compose up --build -d
    } else {
        docker compose up -d --build
    }

    Write-Host ''
    Write-Host '[ok] Amanhecer Labs rodando em: http://127.0.0.1:8000' -ForegroundColor Green
    Write-Host '[ok] MongoDB ativo em:         mongodb://127.0.0.1:27017' -ForegroundColor Green
    Write-Host '[ok] Alvo Lab 01 na rede:      alvo-rede (172.29.0.20)' -ForegroundColor Green
    Write-Host '[dica] Para abrir o terminal atacante: .\plataforma\subir.ps1 -ShellAtacante' -ForegroundColor Cyan
} finally {
    Pop-Location
}
