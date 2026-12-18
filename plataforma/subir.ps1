<#
.SYNOPSIS
    Sobe ou encerra a stack Docker da Amanhecer Labs (Plataforma + MongoDB) e deixa
    os alvos dos labs em standby, prontos para iniciar com 1 clique pelo botão e acessíveis
    pela sua VM Kali.
.EXAMPLE
    .\plataforma\subir.ps1
    .\plataforma\subir.ps1 -Rebuild
    .\plataforma\subir.ps1 -Parar
#>
param(
    [switch]$Parar,
    [switch]$Rebuild
)

$ErrorActionPreference = 'Stop'
$PlataformaDir = Split-Path -Parent $MyInvocation.MyCommand.Path

function Obter-IpHostParaKali {
    $ips = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object {
        $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' -and $_.PrefixOrigin -ne 'WellKnown'
    }
    # Prioriza adaptadores de VM (VirtualBox Host-Only 192.168.56.x ou Hyper-V KaliNAT 192.168.150.x)
    $vmIp = $ips | Where-Object {
        $_.InterfaceAlias -match 'Kali|VirtualBox|VMware|Host-Only' -or
        $_.IPAddress -like '192.168.56.*' -or
        $_.IPAddress -like '192.168.150.*'
    } | Select-Object -First 1 -ExpandProperty IPAddress
    if ($vmIp) { return $vmIp }

    $lanIp = $ips | Where-Object { $_.IPAddress -like '192.168.*' -or $_.IPAddress -like '10.*' } |
        Select-Object -First 1 -ExpandProperty IPAddress
    if ($lanIp) { return $lanIp }
    return '127.0.0.1'
}

Push-Location $PlataformaDir
try {
    if ($Parar) {
        Write-Host '[info] Encerrando containers da Amanhecer Labs...' -ForegroundColor Yellow
        docker compose down
        return
    }

    $kaliHostIp = Obter-IpHostParaKali
    $env:HOST_KALI_IP = $kaliHostIp
    $env:LAB_BIND_IP = '0.0.0.0'

    Write-Host '[info] Preparando imagens dos alvos (standby) e subindo Amanhecer Labs...' -ForegroundColor Cyan
    docker compose build alvo-rede web-labs app-interativo linux-box siem-lab cloud-api-lab plataforma
    docker compose create alvo-rede web-labs app-interativo linux-box siem-lab cloud-api-lab | Out-Null
    if ($Rebuild) {
        docker compose up --build -d mongodb plataforma
    } else {
        docker compose up -d mongodb plataforma
    }

    Write-Host ''
    Write-Host '[ok] Amanhecer Labs rodando em:  http://127.0.0.1:8000' -ForegroundColor Green
    Write-Host "[ok] IP alvo para sua VM Kali:   $kaliHostIp (portas liberadas ao clicar em Iniciar Lab)" -ForegroundColor Green
    Write-Host '[ok] MongoDB ativo em:           mongodb://127.0.0.1:27017' -ForegroundColor Green
    Write-Host '[ok] Alvos dos labs em standby:  inicie/pare qualquer lab com 1 clique pelo botao Iniciar Lab' -ForegroundColor Cyan
} finally {
    Pop-Location
}
