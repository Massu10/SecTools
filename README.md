# Ferramentas de segurança

Ferramentas para proteger e conferir o Windows, montar um laboratório Kali Linux no Hyper-V para estudar
cibersegurança e recuperar celulares Xiaomi infectados. Tudo em português, comentado, sem programas de terceiros
escondidos: scripts PowerShell, bash e Python que dá para ler antes de rodar.

| Pasta | O que é |
|---|---|
| [seguranca/](seguranca/) | **Windows**: relatório de segurança, blindagem (com desfazer), linha de base do que roda sozinho e rotina de manutenção |
| [seguranca/kali-acesso/](seguranca/kali-acesso/) | **Kali no Hyper-V**: como montar, abrir com um clique, entrar sem paradas e mudar o Kali pelo Windows |
| [seguranca/kali-visual/](seguranca/kali-visual/) | **Tema "Máscara verde"** para o terminal do Kali: chuva de código nos resultados, cores originais na hora, papéis de parede |
| [seguranca/kali-itachi/](seguranca/kali-itachi/) | **Tema "Itachi"** para o Kali inteiro, só visual: terminal, prompt com o Sharingan, papel de parede, janelas, pastas, painel, foto, login, genjutsu (o resultado dos comandos chega como um bando de corvos), modo `tsukuyomi`, descanso de tela `corvos`, comando `tema` (troca com a Máscara verde na hora) e ícone do atalho (com desfazer) |
| [plataforma/](plataforma/) | **Amanhecer Labs (Docker + React + FastAPI + MongoDB)**: plataforma local de estudos e CTF com **19 divisões, 63 trilhas, 462 labs/CTFs, 1.381 flags SHA-256**, controle 1-clique dos 6 containers alvo, exames cronometrados com certificado verificável, Flashcards SRS (SM-2), Mentor Adaptativo e ranking |
| [labs/](labs/) | **Infraestrutura dos Labs**: os 6 containers/servidores isolados (`alvo-rede`, `web-labs`, `app-interativo`, `linux-box`, `siem-lab`, `cloud-api-lab`), 8 artefatos reais baixáveis (`.pcap`, `.png`, `.zip`, ELF, `.pem`, `.eml`, `.tar.gz`, `.jsonl`) e wordlist usados pela Amanhecer Labs |
| [recuperar-redmi/](recuperar-redmi/) | **Celular**: reinstala a ROM oficial de Xiaomi/Redmi/POCO pelo modo MIAssistant e apaga os vírus |

Cada pasta tem o seu README com o passo a passo.

## Começo rápido

1. Baixe: `git clone <endereço deste repositório>` ou **Code > Download ZIP**. Se baixou o ZIP, desbloqueie os arquivos
   uma vez (PowerShell, dentro da pasta): `Get-ChildItem -Recurse | Unblock-File`.
   > **Atenção:** o desenvolvimento da **Amanhecer Labs** está na branch `dev` (enquanto a `main` mantém apenas as ferramentas iniciais caso ainda não tenha sido promovida).
   > ```powershell
   > git checkout dev
   > ```
2. **Amanhecer Labs** (detalhes completos, portas e troubleshooting em [plataforma/README.md](plataforma/README.md)):
   ```powershell
   # Windows (PowerShell): prepara imagens, deixa os 6 alvos em standby e sobe em http://127.0.0.1:8000
   .\plataforma\subir.ps1

   # Rebuild após atualizar o código
   .\plataforma\subir.ps1 -Rebuild

   # Parar toda a stack
   .\plataforma\subir.ps1 -Parar
   ```
   ```bash
   # Linux / macOS
   cd plataforma
   docker compose build alvo-rede web-labs app-interativo linux-box siem-lab cloud-api-lab plataforma
   docker compose create alvo-rede web-labs app-interativo linux-box siem-lab cloud-api-lab
   docker compose up -d mongodb plataforma
   ```
3. Relatório de segurança do Windows (só lê; pergunta antes de mudar qualquer coisa):
   ```
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\seguranca\seguranca.ps1 -Pausar
   ```
4. Kali: monte a máquina como em [seguranca/kali-acesso/](seguranca/kali-acesso/) e depois:
   ```
   .\seguranca\kali-acesso\instalar-atalho.ps1      # "Kali Linux" de um clique
   .\seguranca\kali-visual\instalar-tema.ps1        # tema, chuva de código e cores
   ```
   Ou o tema Itachi, passo a passo em [seguranca/kali-itachi/](seguranca/kali-itachi/).

## Requisitos

- **Windows 10 ou 11** com o PowerShell 5.1 (já vem). Os scripts pedem administrador sozinhos quando precisam.
- **Para a Amanhecer Labs:** **Docker Desktop** (Windows/macOS) ou **Docker Engine + Docker Compose v2** (Linux) em execução. O build Docker já embute Node 22 e Python 3.12 — não é obrigatório instalar Python/Node localmente apenas para rodar a plataforma.
  - **Opcional (desenvolvimento/testes locais):** Python 3.12+ (`pip install -r plataforma/requirements-dev.txt`) e Node.js 20/22+ (`npm install` em `plataforma/frontend/`).
  - **Opcional (prática nos labs):** VM Kali Linux (recomendado) ou o container opcional `docker compose --profile atacante up -d atacante` dentro de `plataforma/`.
- **Para o Kali:** Hyper-V (ou VirtualBox) e WSL 2 com um Linux (`wsl --install -d Ubuntu`). Os nomes padrão são a máquina `Kali` e o usuário `kali`; para outros, `-Maquina` e `-Usuario`.
- **Para o recuperador de celular** (e opcional para gerar as artes do tema): Python 3.9 ou mais novo.
- **Edge ou Chrome** para gerar os papéis de parede do tema (todo Windows tem o Edge).

> **Instaladores / atalhos existentes hoje:** já existe o lançador automatizado [`plataforma/subir.ps1`](plataforma/subir.ps1) (sobe a plataforma, prepara os 6 alvos e detecta o IP do host para o Kali) e [`labs/01-netcat-hashes/subir-lab.ps1`](labs/01-netcat-hashes/subir-lab.ps1) (modo isolado do Lab 01 com verificação de Docker). Ainda **não há** instalador automático de pré-requisitos (ex.: instalar Docker Desktop/Python/Node) nem equivalente `subir.sh` para Linux/macOS.

## Onde as ferramentas guardam coisas

- `%LOCALAPPDATA%\Blindagem\relatorios`: relatórios e registros de cada execução (têm dados do PC; não vão para o git).
- `C:\ProgramData\Blindagem`: backups da blindagem, linha de base e o lançador do Kali (só administradores alteram).
- Volume Docker `amanhecer_mongo_data`: contas, flags, write-ups, exames, certificados e Flashcards SRS da Amanhecer Labs (com fallback JSON local em `%LOCALAPPDATA%\AmanhecerLabs` ou `~/.local/share/amanhecer-labs`).

## Uso responsável

Os labs e as ferramentas de teste de invasão são para o **seu** laboratório: hashes que você mesmo gerou e alvos que
você mesmo montou, numa rede isolada. Usar essas técnicas em sistemas de terceiros sem autorização por escrito é crime
(no Brasil, art. 154-A do Código Penal). Em curso, CTF ou pentest, guarde o escopo por escrito antes de qualquer teste.
O recuperador de celular só instala ROM oficial aprovada pela Xiaomi e não contorna bloqueios de conta.
