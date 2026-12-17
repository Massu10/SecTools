<#
.SYNOPSIS
    Gerencia o Lab 01 (Netcat + Quebra de Hashes) no Windows via Docker Compose.

.EXAMPLE
    .\subir-lab.ps1
    Sobe o lab no modo isolado, publicado apenas em 127.0.0.1.

.EXAMPLE
    .\subir-lab.ps1 -Modo Kali -AbrirFirewall
    Expoe as portas apenas no KaliNAT e permite conexoes do IP do Kali configurado.

.EXAMPLE
    .\subir-lab.ps1 -ShellAtacante
    Inicia o container opcional de ferramentas e abre um terminal bash.

.EXAMPLE
    .\subir-lab.ps1 -Parar -RemoverFirewall
    Derruba os containers e remove a regra de firewall do lab.
#>
[CmdletBinding()]
param(
    [ValidateSet('Isolado', 'Kali', 'RedeLocal')]
    [string]$Modo = 'Isolado',

    [string]$BindIP,

    [string]$KaliIP = '192.168.150.10',

    [switch]$Parar,

    [switch]$Status,

    [switch]$ShellAtacante,

    [switch]$AbrirFirewall,

    [switch]$RemoverFirewall
)

$ErrorActionPreference = 'Stop'
$LabDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ComposeFile = Join-Path $LabDir 'docker-compose.yml'
$EnvFile = Join-Path $LabDir '.env'
$RegraTcp = 'SecTools-Lab05-TCP'
$RegraUdp = 'SecTools-Lab05-UDP'
$PortasTcp = @(2121, 8080, 9001, 9002, 4444)
$PortaUdp = 9090

function Test-Admin {
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($id)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Ensure-DockerRunning {
    $ver = & docker info --format '{{.ServerVersion}}' 2>$null
    if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($ver)) {
        Write-Host '[ERRO] O Docker Desktop nao esta em execucao.' -ForegroundColor Red
        Write-Host '       Inicie o Docker Desktop no Windows e aguarde o daemon ficar pronto,'
        Write-Host '       ou rode o alvo em modo standalone no Kali/Linux com:'
        Write-Host '         python3 servidor/alvo_lab.py --host 0.0.0.0' -ForegroundColor Yellow
        exit 1
    }
}

if ($RemoverFirewall) {
    if (-not (Test-Admin)) {
        Write-Host '[ERRO] Para remover regras de firewall, execute o PowerShell como Administrador.' -ForegroundColor Red
        exit 1
    }
    Remove-NetFirewallRule -DisplayName $RegraTcp -ErrorAction SilentlyContinue
    Remove-NetFirewallRule -DisplayName $RegraUdp -ErrorAction SilentlyContinue
    Write-Host '[ok] Regras de firewall do Lab 01 removidas.' -ForegroundColor Green
}

if ($Parar) {
    Ensure-DockerRunning
    & docker compose -f $ComposeFile down
    exit $LASTEXITCODE
}

if ($Status) {
    Ensure-DockerRunning
    & docker compose -f $ComposeFile ps
    exit $LASTEXITCODE
}

if ($ShellAtacante) {
    Ensure-DockerRunning
    & docker compose --profile ferramentas -f $ComposeFile up -d --build atacante
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
    & docker compose --profile ferramentas -f $ComposeFile exec atacante bash
    exit $LASTEXITCODE
}

Ensure-DockerRunning

if ([string]::IsNullOrWhiteSpace($BindIP)) {
    switch ($Modo) {
        'Kali' {
            $KaliNatIP = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
                Where-Object { $_.InterfaceAlias -eq 'vEthernet (KaliNAT)' -and $_.IPAddress -ne '127.0.0.1' } |
                Select-Object -First 1 -ExpandProperty IPAddress
            if ([string]::IsNullOrWhiteSpace($KaliNatIP)) {
                Write-Host "[ERRO] Adaptador 'vEthernet (KaliNAT)' nao encontrado. Crie-o conforme seguranca\kali-acesso\README.md ou informe -BindIP." -ForegroundColor Red
                exit 1
            }
            $BindIP = $KaliNatIP
        }
        'RedeLocal' { $BindIP = '0.0.0.0' }
        default { $BindIP = '127.0.0.1' }
    }
}

if ($AbrirFirewall) {
    if (-not (Test-Admin)) {
        Write-Host '[ERRO] Para abrir portas no firewall, execute o PowerShell como Administrador.' -ForegroundColor Red
        exit 1
    }
    if ($BindIP -eq '127.0.0.1') {
        Write-Host '[ERRO] O bind local nao aceita conexoes do Kali. Use -Modo Kali ou informe -BindIP.' -ForegroundColor Red
        exit 1
    }
}

Set-Content -Path $EnvFile -Value "LAB_BIND_IP=$BindIP" -Encoding ASCII
$env:LAB_BIND_IP = $BindIP

Write-Host "[*] Subindo Lab 01 (Modo: $Modo | Bind: $BindIP)..." -ForegroundColor Cyan
& docker compose -f $ComposeFile up -d --build
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

if ($AbrirFirewall) {
    Remove-NetFirewallRule -DisplayName $RegraTcp -ErrorAction SilentlyContinue
    Remove-NetFirewallRule -DisplayName $RegraUdp -ErrorAction SilentlyContinue
    $FirewallArgs = @{
        Direction = 'Inbound'
        Action = 'Allow'
        RemoteAddress = $KaliIP
        Profile = 'Any'
    }
    if ($BindIP -ne '0.0.0.0') {
        $FirewallArgs.LocalAddress = $BindIP
    }
    New-NetFirewallRule -DisplayName $RegraTcp -Protocol TCP -LocalPort $PortasTcp @FirewallArgs | Out-Null
    New-NetFirewallRule -DisplayName $RegraUdp -Protocol UDP -LocalPort $PortaUdp @FirewallArgs | Out-Null
    Write-Host "[ok] Firewall: portas do lab liberadas apenas para o Kali ($KaliIP)." -ForegroundColor Green
}

Write-Host ''
Write-Host '[ok] Lab 01 em execucao!' -ForegroundColor Green
Write-Host '     Alvo no Docker      : alvo-rede (rede interna; IP dinamico)'
Write-Host ''
Write-Host '     Portas TCP          : 2121, 8080, 9001, 9002, 4444'
Write-Host '     Porta UDP           : 9090'
if ($Modo -eq 'Kali') {
    Write-Host "     ALVO para o Kali    : $BindIP"
    Write-Host "     KaliIP / callback   : $KaliIP"
    Write-Host ''
    Write-Host '     No Kali, configure:'
    Write-Host "       export ALVO=$BindIP"
    Write-Host "       export MEU_IP=$KaliIP"
} elseif ($Modo -eq 'Isolado') {
    Write-Host "     Acesso somente local: $BindIP"
    Write-Host '     Para acessar do Kali, inicie com -Modo Kali.'
}
Write-Host '     Container atacante/ferramentas (opcional):'
Write-Host '       .\subir-lab.ps1 -ShellAtacante' -ForegroundColor Yellow

if ($Modo -eq 'RedeLocal') {
    Write-Host ''
    Write-Host '     Acesso exposto em todas as interfaces; enderecos locais detectados:' -ForegroundColor Yellow
    $ips = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
        Where-Object {
            $_.IPAddress -ne '127.0.0.1' -and
            $_.IPAddress -notlike '169.254.*' -and
            $_.PrefixOrigin -ne 'WellKnown'
        } |
        Select-Object -ExpandProperty IPAddress -Unique
    foreach ($ip in $ips) {
        Write-Host ("       - {0}  (teste: nc -nv {0} 2121)" -f $ip)
    }
    if (-not $AbrirFirewall) {
        Write-Host "     O firewall fica limitado a $KaliIP quando usar -AbrirFirewall."
        Write-Host '     Para outro cliente, informe o IP de origem com -KaliIP.'
        Write-Host '       .\subir-lab.ps1 -Modo RedeLocal -AbrirFirewall' -ForegroundColor Yellow
    }
}
