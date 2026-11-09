<#
Leva a pasta do tema Itachi para dentro do Kali: ela fica em /home/kali/kali-itachi. Usa o
..\kali-acesso\aplicar-no-kali.ps1, que pede administrador, desliga o Kali (pergunta antes), copia com o disco
montado no WSL e liga o Kali de novo se ele estava ligado. Depois siga o README.md desta pasta dentro do Kali.

Uso (PowerShell, na pasta deste arquivo):  .\enviar-para-kali.ps1  [-Maquina Kali] [-Usuario kali] [-Simular]
#>
param(
    [string]$Maquina = 'Kali',
    [string]$Usuario = 'kali',
    [switch]$Simular
)
$ErrorActionPreference = 'Stop'
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
foreach ($f in 'instalar-itachi.sh', 'enviar-para-kali.sh', 'itachi.zsh', 'papel-itachi.svg') {
    if (-not (Test-Path (Join-Path $aqui $f))) { throw "falta $f nesta pasta" }
}
$aplicar = Join-Path $aqui '..\kali-acesso\aplicar-no-kali.ps1'
if (-not (Test-Path $aplicar)) { throw "falta $aplicar (ele vem junto no repositorio)" }
$parametros = @{ Script = (Join-Path $aqui 'enviar-para-kali.sh'); Pasta = $aqui; Maquina = $Maquina; Usuario = $Usuario }
if ($Simular) { $parametros.Simular = $true }
& $aplicar @parametros
