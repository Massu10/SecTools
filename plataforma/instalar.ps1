<#
.SYNOPSIS
    Verifica e (opcionalmente) instala os pre-requisitos da Amanhecer Labs no Windows.
.DESCRIPTION
    Sem parametros, executa um diagnostico completo somente leitura (Docker, Compose,
    daemon, Git, disco, portas e opcionais de desenvolvimento). Com -Instalar, oferece
    instalar itens ausentes via winget (com confirmacao interativa, ou automatico com -Sim).
.EXAMPLE
    .\plataforma\instalar.ps1
    .\plataforma\instalar.ps1 -ApenasVerificar
    .\plataforma\instalar.ps1 -Instalar
    .\plataforma\instalar.ps1 -Instalar -IncluirDev -Subir
#>
[CmdletBinding()]
param(
    [switch]$ApenasVerificar,
    [switch]$Instalar,
    [switch]$IncluirDev,
    [switch]$Subir,
    [switch]$Sim
)

$ErrorActionPreference = 'Stop'
$PlataformaDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $PlataformaDir

function Write-Check {
    param(
        [ValidateSet('OK', 'AVISO', 'FALTA')]
        [string]$Status,
        [string]$Item,
        [string]$Detalhe = ''
    )
    $color = switch ($Status) {
        'OK'    { 'Green' }
        'AVISO' { 'Yellow' }
        default { 'Red' }
    }
    $prefix = ('[{0,-5}]' -f $Status)
    if ($Detalhe) {
        Write-Host "$prefix $Item - $Detalhe" -ForegroundColor $color
    } else {
        Write-Host "$prefix $Item" -ForegroundColor $color
    }
}

function Confirmar-Acao {
    param([string]$Mensagem)
    if ($Sim) { return $true }
    $resp = Read-Host "$Mensagem [s/N]"
    return ($resp -match '^(s|sim|y|yes)$')
}

function Test-Comando {
    param([string]$Nome)
    return ($null -ne (Get-Command $Nome -ErrorAction SilentlyContinue))
}

function Instalar-ComWinget {
    param(
        [string]$WingetId,
        [string]$NomeAmigavel
    )
    if (-not (Test-Comando 'winget')) {
        Write-Check 'FALTA' $NomeAmigavel 'winget nao encontrado. Instale manualmente ou atualize o App Installer da Microsoft Store.'
        return $false
    }
    if (-not (Confirmar-Acao "Instalar $NomeAmigavel ($WingetId) via winget agora?")) {
        Write-Check 'AVISO' $NomeAmigavel 'Instalacao pulada pelo usuario.'
        return $false
    }
    Write-Host "[info] Instalando $NomeAmigavel ($WingetId)..." -ForegroundColor Cyan
    & winget install --id $WingetId -e --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) {
        Write-Check 'FALTA' $NomeAmigavel "Falha no winget (codigo $LASTEXITCODE)."
        return $false
    }
    Write-Check 'OK' $NomeAmigavel 'Instalado! Reabra o PowerShell se o comando nao aparecer no PATH imediatamente.'
    return $true
}

function Get-EspacoLivreGB {
    param([string]$Caminho)
    try {
        $drive = (Get-Item $Caminho).PSDrive.Name
        $info = Get-PSDrive -Name $drive -ErrorAction Stop
        return [math]::Round(($info.Free / 1GB), 1)
    } catch {
        return -1
    }
}

Write-Host ''
Write-Host '=== Amanhecer Labs - Verificador & Instalador de Pre-requisitos ===' -ForegroundColor Cyan
Write-Host ''

$errosObrigatorios = 0

# 1. PowerShell & winget
$psVer = $PSVersionTable.PSVersion.ToString()
Write-Check 'OK' 'PowerShell' "versao $psVer"

$temWinget = Test-Comando 'winget'
if ($temWinget) {
    Write-Check 'OK' 'winget' 'disponivel para instalacao assistida'
} else {
    Write-Check 'AVISO' 'winget' 'nao disponivel (instalacao automatica indisponivel)'
}

# 2. Git (recomendado)
$temGit = Test-Comando 'git'
if ($temGit) {
    $gitOut = @(& git --version 2>$null)
    $gitVer = if ($gitOut.Count -gt 0) { "$($gitOut[0])".Trim() } else { 'instalado' }
    Write-Check 'OK' 'Git' "$gitVer"
} else {
    Write-Check 'AVISO' 'Git' 'nao encontrado (opcional para rodar ZIP, recomendado para clonar/atualizar)'
    if ($Instalar -and -not $ApenasVerificar) {
        $null = Instalar-ComWinget -WingetId 'Git.Git' -NomeAmigavel 'Git'
    }
}

# 3. Docker CLI (obrigatorio)
$temDocker = Test-Comando 'docker'
if ($temDocker) {
    $dockerOut = @(& docker --version 2>$null)
    $dockerVer = if ($dockerOut.Count -gt 0) { "$($dockerOut[0])".Trim() } else { 'instalado' }
    Write-Check 'OK' 'Docker CLI' "$dockerVer"
} else {
    Write-Check 'FALTA' 'Docker Desktop / CLI' 'obrigatorio para rodar a plataforma e os 6 containers alvo'
    $errosObrigatorios += 1
    if ($Instalar -and -not $ApenasVerificar) {
        $instalado = Instalar-ComWinget -WingetId 'Docker.DockerDesktop' -NomeAmigavel 'Docker Desktop'
        if ($instalado) {
            Write-Host '[info] Apos instalar o Docker Desktop, reinicie o Windows se solicitado e abra o app antes de rodar subir.ps1.' -ForegroundColor Yellow
        }
    }
}

# 4. Docker Compose v2 (obrigatorio)
$temCompose = $false
if ($temDocker) {
    $composeVer = ''
    try {
        $prevEap = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        $composeOut = @(& docker compose version --short 2>$null)
        $composeEc = $LASTEXITCODE
        $ErrorActionPreference = $prevEap
        if ($composeEc -eq 0 -and $composeOut.Count -gt 0 -and -not [string]::IsNullOrWhiteSpace("$($composeOut[0])")) {
            $composeVer = "$($composeOut[0])".Trim()
            $temCompose = $true
        }
    } catch { }
    if ($temCompose) {
        Write-Check 'OK' 'Docker Compose v2' "v$composeVer"
    } else {
        Write-Check 'FALTA' 'Docker Compose v2' 'plugin compose nao encontrado (atualize o Docker Desktop)'
        $errosObrigatorios += 1
    }
}

# 5. Docker Daemon em execucao (obrigatorio para subir)
$daemonAtivo = $false
if ($temDocker) {
    $srvVer = ''
    try {
        $prevEap = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        $srvOut = @(& docker info --format '{{.ServerVersion}}' 2>$null)
        $srvEc = $LASTEXITCODE
        $ErrorActionPreference = $prevEap
        if ($srvEc -eq 0 -and $srvOut.Count -gt 0 -and -not [string]::IsNullOrWhiteSpace("$($srvOut[0])")) {
            $srvVer = "$($srvOut[0])".Trim()
            $daemonAtivo = $true
        }
    } catch { }
    if ($daemonAtivo) {
        Write-Check 'OK' 'Docker Daemon' "ativo (engine $srvVer)"
    } else {
        Write-Check 'FALTA' 'Docker Daemon' 'Docker Desktop parece fechado ou ainda inicializando'
        $errosObrigatorios += 1
    }
}

# 6. Espaco em disco
$livreGB = Get-EspacoLivreGB -Caminho $RepoRoot
if ($livreGB -ge 8) {
    Write-Check 'OK' 'Espaco em disco' "$livreGB GB livres (recomendado >= 8 GB)"
} elseif ($livreGB -ge 0) {
    Write-Check 'AVISO' 'Espaco em disco' "apenas $livreGB GB livres (recomendado >= 8 GB para imagens Docker)"
}

# 7. Arquivo .env (opcional para ranking online)
$envPath = Join-Path $PlataformaDir '.env'
if (Test-Path $envPath) {
    Write-Check 'OK' 'Configuracao .env' 'plataforma/.env encontrado'
} else {
    Write-Check 'AVISO' 'Configuracao .env' 'opcional (copie plataforma/.env.example se usar ranking Google Sheets)'
}

# 8. Portas TCP principais
$portasPlataforma = @(8000, 27017)
$portasAlvos = @(2121, 2222, 4444, 8080, 8085, 8086, 8087, 8088, 8089, 9001, 9002)
$ocupadasPlat = @()
$ocupadasAlvos = @()
try {
    $emEscuta = Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty LocalPort -Unique
    if ($emEscuta) {
        foreach ($p in $portasPlataforma) { if ($emEscuta -contains $p) { $ocupadasPlat += $p } }
        foreach ($p in $portasAlvos)      { if ($emEscuta -contains $p) { $ocupadasAlvos += $p } }
    }
} catch { }

if ($ocupadasPlat.Count -eq 0) {
    Write-Check 'OK' 'Portas da plataforma' '8000 e 27017 livres'
} else {
    Write-Check 'AVISO' 'Portas da plataforma' ("em uso: " + ($ocupadasPlat -join ', ') + ' (normal se a Amanhecer Labs ja estiver rodando)')
}

if ($ocupadasAlvos.Count -eq 0) {
    Write-Check 'OK' 'Portas dos 6 alvos' 'livres (2121, 2222, 4444, 8080, 8085-8089, 9001, 9002)'
} else {
    Write-Check 'AVISO' 'Portas dos 6 alvos' ("em uso: " + ($ocupadasAlvos -join ', '))
}

# 9. Opcionais de desenvolvimento (Python / Node)
$temPython = Test-Comando 'python'
$temNode = Test-Comando 'node'
$temNpm = Test-Comando 'npm'

if ($temPython) {
    $pyOut = @(& python --version 2>$null)
    $pyVer = if ($pyOut.Count -gt 0) { "$($pyOut[0])".Trim() } else { 'instalado' }
    Write-Check 'OK' 'Python (dev/testes)' "$pyVer"
} else {
    $stPy = if ($IncluirDev) { 'FALTA' } else { 'AVISO' }
    Write-Check $stPy 'Python (opcional)' 'nao necessario no Docker; exigido apenas para pytest/auditoria local'
    if ($IncluirDev -and $Instalar -and -not $ApenasVerificar) {
        $null = Instalar-ComWinget -WingetId 'Python.Python.3.12' -NomeAmigavel 'Python 3.12'
        $temPython = Test-Comando 'python'
    }
}

if ($temNode -and $temNpm) {
    $nodeOut = @(& node --version 2>$null)
    $npmOut = @(& npm --version 2>$null)
    $nodeVer = if ($nodeOut.Count -gt 0) { "$($nodeOut[0])".Trim() } else { 'ok' }
    $npmVer = if ($npmOut.Count -gt 0) { "$($npmOut[0])".Trim() } else { 'ok' }
    Write-Check 'OK' 'Node.js / npm (dev)' "node $nodeVer / npm $npmVer"
} else {
    $stNode = if ($IncluirDev) { 'FALTA' } else { 'AVISO' }
    Write-Check $stNode 'Node.js / npm (opcional)' 'nao necessario no Docker; exigido apenas para editar o frontend React'
    if ($IncluirDev -and $Instalar -and -not $ApenasVerificar) {
        $null = Instalar-ComWinget -WingetId 'OpenJS.NodeJS.LTS' -NomeAmigavel 'Node.js LTS'
        $temNode = Test-Comando 'node'
        $temNpm = Test-Comando 'npm'
    }
}

# Dependencias de dev (pip + npm) quando -IncluirDev -Instalar
if ($IncluirDev -and $Instalar -and -not $ApenasVerificar) {
    $reqDev = Join-Path $PlataformaDir 'requirements-dev.txt'
    $feDir = Join-Path $PlataformaDir 'frontend'
    if ($temPython -and (Test-Path $reqDev)) {
        if (Confirmar-Acao 'Instalar dependencias Python de dev (requirements-dev.txt)?') {
            & python -m pip install -r $reqDev
            if ($LASTEXITCODE -eq 0) {
                Write-Check 'OK' 'Dependencias Python dev' 'instaladas'
            } else {
                Write-Check 'AVISO' 'Dependencias Python dev' "pip retornou codigo $LASTEXITCODE"
            }
        }
    }
    if ($temNpm -and (Test-Path $feDir)) {
        if (Confirmar-Acao 'Executar npm install em plataforma/frontend?') {
            Push-Location $feDir
            try {
                & npm install
                if ($LASTEXITCODE -eq 0) {
                    Write-Check 'OK' 'Dependencias frontend' 'node_modules instalado'
                } else {
                    Write-Check 'AVISO' 'Dependencias frontend' "npm retornou codigo $LASTEXITCODE"
                }
            } finally {
                Pop-Location
            }
        }
    }
}

Write-Host ''
if ($errosObrigatorios -eq 0) {
    Write-Host '[ok] Ambiente pronto para rodar a Amanhecer Labs!' -ForegroundColor Green
    if ($Subir) {
        Write-Host '[info] Iniciando plataforma via subir.ps1...' -ForegroundColor Cyan
        & (Join-Path $PlataformaDir 'subir.ps1')
        exit $LASTEXITCODE
    } else {
        Write-Host '     Execute: .\plataforma\subir.ps1' -ForegroundColor Cyan
    }
    exit 0
} else {
    Write-Host "[!] Existem $errosObrigatorios requisito(s) obrigatorio(s) pendente(s)." -ForegroundColor Yellow
    if (-not $Instalar) {
        Write-Host '    Para instalacao assistida via winget: .\plataforma\instalar.ps1 -Instalar' -ForegroundColor Yellow
    }
    Write-Host '    Se acabou de instalar o Docker Desktop, inicie o app e rode este script novamente.' -ForegroundColor Yellow
    exit 1
}
