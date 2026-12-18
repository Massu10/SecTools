# Amanhecer Labs — Plataforma Docker de Trilhas & CTF

Plataforma local de cibersegurança em **React + Vite + FastAPI + MongoDB**, empacotada com **Docker Compose** (build multi-estágio). Reúne **20 divisões, 78 trilhas, 552 labs/CTFs, 1.652 flags SHA-256 validadas ao vivo, 186 questões de quiz (100% dos Bosses)**, **Cyber Range / Capstone multi-container (até 4 nós simultâneos)** e **4 carreiras com exames cronometrados e certificados verificáveis (`AMNH-...`)**.

## Arquitetura & Containers

Um único comando sobe a plataforma e prepara os **6 containers alvo** em **standby** (apenas 1 alvo roda por vez para economizar RAM):

| Container | Hostname / IP Docker | Portas | Função |
|---|---|---|---|
| `amanhecer-plataforma` | `plataforma` | `127.0.0.1:8000` | Interface React CRT Dark Arcade + API FastAPI + controle 1-clique Docker (iniciar, parar, reiniciar e **resetar limpo**) |
| `amanhecer-mongodb` | `mongodb` | `127.0.0.1:27017` | Persistência de contas, flags, combos, First Blood, write-ups, SRS, exames e certificados (com fallback JSON local) |
| `amanhecer-lab01-alvo` | `alvo-rede` (`172.29.0.20`) | TCP `2121`, `8080`, `9001`, `9002`, `4444` · UDP `9090` | Alvo multisserviço de rede/hashes (Lab 01 e diagnóstico) |
| `amanhecer-web-labs` | `web-labs` (`172.29.0.30`) | TCP `8085` | Rotas web/API sintéticas, 209 rotas legadas `/legacy-lab/<id>` e **19 artefatos reais baixáveis** (`/artefatos/`: `.pcap`, `.png`, `.zip`, ELF64, `.pem`, `.eml`, `.tar.gz`, `.jsonl`, `.xml`, `.rego`, `.csv`, `.conf`, STIX 2.1, Entra ID, PKI/PQC) |
| `amanhecer-app-interativo` | `app-interativo` (`172.29.0.40`) | TCP `8086` | API SQLite com login JWT HS256, ownership check (403), comentários sanitizados e rate limit (429) |
| `amanhecer-linux-box` | `linux-box` (`172.29.0.50`) | TCP `2222` (SSH) · `8088` (HTTP) | Debian OpenSSH defensivo não-root (`analista` / `amanhecer2026`) com logs/auditoria + manifesto HTTP |
| `amanhecer-siem-lab` | `siem-lab` (`172.29.0.60`) | TCP `8087` | Motor Blue Team SIEM/Sigma/YARA ao vivo (avalia TP, FP, Precision e Recall) |
| `amanhecer-cloud-api-lab` | `cloud-api-lab` (`172.29.0.70`) | TCP `8089` | Simulador Cloud IAM/Storage, **Patch & Verify** (Dockerfile, K8s, Nginx, SQL parametrizado), OpenAPI, GraphQL e OAuth2 PKCE S256 |
| `amanhecer-lab01-atacante` *(opcional, profile `atacante`)* | `atacante` (`172.29.0.10`) | — | Container Linux opcional com `nc`, `john`, `hashcat`, `curl` e wordlist (para quem não usa VM Kali) |

## Requisitos

### Para rodar via Docker (recomendado — não exige Python/Node no host)
- **Docker Desktop** (Windows 10/11 ou macOS) ou **Docker Engine + Docker Compose v2** (Linux), em execução.
- **PowerShell 5.1+** (já incluso no Windows) para usar o atalho `subir.ps1`.
- **Git** (opcional, para clonar/atualizar o repositório).
- **VM Kali Linux** (opcional, porém recomendada para praticar os comandos dos roteiros). O script `subir.ps1` detecta automaticamente o IP do adaptador VirtualBox Host-Only (`192.168.56.x`), Hyper-V KaliNAT (`192.168.150.x`) ou LAN.
- Portas livres no host: `8000` (plataforma), `27017` (MongoDB), e portas dos alvos quando iniciados (`2121`, `2222`, `4444`, `8080`, `8085`–`8089`, `9001`, `9002`, `9090/udp`).

### Para desenvolvimento, auditoria e testes fora do Docker (opcional)
- **Python 3.12+** com `pip install -r plataforma/requirements-dev.txt` (inclui FastAPI, pytest e httpx).
- **Node.js 20 ou 22+** com `npm install` dentro de `plataforma/frontend/`.

## Comandos / instaladores disponíveis

| Script | O que faz |
|---|---|
| `plataforma\instalar.ps1` | **Verificador e instalador assistido (Windows):** checa Docker CLI, Compose v2, daemon, Git, espaço em disco, portas (`8000`, `27017`, `2121`, `2222`, `4444`, `8080`, `8085`–`8089`, `9001`, `9002`) e opcionais Python/Node. Flags: `-ApenasVerificar`, `-Instalar` (via `winget`), `-IncluirDev`, `-Subir`, `-Sim`. |
| `plataforma\subir.ps1` | **Lançador principal no Windows:** detecta o IP para o Kali, compila as imagens dos 6 alvos + plataforma, cria os 6 containers em standby e sobe `mongodb` + `plataforma` em `http://127.0.0.1:8000`. Suporta `-Rebuild` e `-Parar`. |
| `plataforma/subir.sh` | **Lançador principal no Linux / macOS:** valida Docker/Compose/daemon, detecta IP para o Kali, prepara os 6 alvos em standby e sobe a stack. Suporta `--rebuild` (`-r`), `--atacante` (`-a`) e `--parar` (`-p`). |
| `labs\01-netcat-hashes\subir-lab.ps1` / `.sh` | Subida standalone apenas do Lab 01 (verifica se o Docker está rodando, tem `-Modo Kali` e `-AbrirFirewall`). |

## Como rodar

### Windows (PowerShell)

```powershell
# 0. Verificar (ou instalar via winget) os pré-requisitos
.\plataforma\instalar.ps1
.\plataforma\instalar.ps1 -Instalar -IncluirDev   # opcional: inclui Python 3.12 + Node LTS + deps

# 1. Subir plataforma + MongoDB e preparar os 6 alvos em standby
.\plataforma\subir.ps1

# 2. Reconstruir tudo após atualizar o código (recomendado ao atualizar alvos)
docker compose -f plataforma/docker-compose.yml rm -sf alvo-rede web-labs app-interativo linux-box siem-lab cloud-api-lab; if ($LASTEXITCODE -eq 0) { .\plataforma\subir.ps1 -Rebuild }

# 3. Parar toda a stack
.\plataforma\subir.ps1 -Parar
```

### Linux / macOS

```bash
chmod +x ./plataforma/subir.sh

# Subir plataforma + MongoDB e os 6 alvos em standby
./plataforma/subir.sh

# Rebuild após atualizar o código
./plataforma/subir.sh --rebuild

# Incluir container opcional de ferramentas (para quem não usa Kali Linux)
./plataforma/subir.sh --atacante
docker compose -f plataforma/docker-compose.yml --profile atacante exec atacante bash

# Encerrar toda a stack
./plataforma/subir.sh --parar
```

Depois acesse **http://127.0.0.1:8000**, crie seu perfil, escolha qualquer trilha/lab e clique em **Iniciar Lab** (e em **Status / Diagnóstico** para testar a conectividade Kali ↔ Host em 1 clique).

## Principais Recursos da Plataforma

- **Gamificação Arcade:** Missão Diária (2× XP), Desafio Semanal, Combo de acertos, **First Blood** (+50 XP), Streak + Heatmap de 12 semanas, títulos equipáveis, sons 8-bit, Modal de **Mission Debriefing (S/A/B/C)**, Speedrun de Bosses, Favoritos ★ e **Modo Leitura Limpa (CRT Off)**.
- **Formação Completa:** Mapeamento **MITRE ATT&CK / OWASP / 9 Certificações de Mercado**, **Quizzes em 100% dos Bosses**, **Flashcards SRS (SM-2)** alimentados automaticamente por erros, **Exames Cronometrados** por carreira com **Certificado imprimível/PDF (`AMNH-...` SHA-256)** e verificador público.
- **Inteligência & Portfólio:** **Mentor Adaptativo** (gaps + próximos labs recomendados por certificação), **Write-ups Markdown** por lab, **Dossiê Técnico exportável (HTML/PDF e README)** e **Backup/Restore JSON** anti-forja.
- **Segurança de Sessão:** tokens armazenados com hash SHA-256, múltiplas sessões simultâneas (até 10 por conta), expiração automática configurável (`SESSION_TTL_HORAS`, padrão `72h`), `POST /api/auth/logout` e `POST /api/auth/logout-all` (redefinição de senha revoga todas as sessões).
- **Usabilidade Kali ↔ Plataforma:** **Cheatsheet Drawer lateral** (atalho `?`, substitui `$ALVO` automaticamente), atalhos `/` e `Esc`, filtros por status/alvo/ferramenta/framework e **Resetar Limpo 1-Clique** de containers.

## Desenvolvimento, Testes & Validação (CI)

O workflow [.github/workflows/ci.yml](../.github/workflows/ci.yml) executa automaticamente:

```powershell
# 1. Auditoria estrita do catálogo (divisões, trilhas, Bosses, flags, ordem)
python .agents/plugins/amanhecer-cyber-suite/skills/amanhecer-add-content/scripts/catalog_audit.py --strict

# 2. Validação ao vivo de todos os 552 labs e 1.652 flags por SHA-256
python .agents/plugins/amanhecer-cyber-suite/skills/amanhecer-target-labs/scripts/verify_flags.py

# 3. Suíte automatizada da API FastAPI (8 testes isolados sem depender de Mongo/Docker)
python -m pytest -v plataforma/tests

# 4. Build de produção do frontend React/Vite
Push-Location plataforma/frontend; npm run build; Pop-Location
```

### Rodar a API sem Docker (modo dev local)

```powershell
pip install -r plataforma/requirements-dev.txt
python plataforma/run.py --host 127.0.0.1 --porta 8000 --abrir
```

Sem MongoDB ativo, o backend usa automaticamente fallback local em JSON (`%LOCALAPPDATA%\AmanhecerLabs\usuarios_local.json` no Windows ou `~/.local/share/amanhecer-labs/usuarios_local.json` no Linux/macOS; configurável via `SECTOOLS_DATA_DIR`).

## Ranking Online com Google Sheets (Opcional)

1. Crie uma planilha no Google Drive (ex.: `Amanhecer Labs - Ranking`).
2. Abra **Extensões → Apps Script**, cole `plataforma/google-sheets/Code.gs` e salve.
3. Clique em **Implantar → Nova implantação → App da Web** (*Executar como: Eu*, *Quem pode acessar: Qualquer pessoa*) e copie a URL `https://script.google.com/macros/s/.../exec`.
4. Copie `plataforma/.env.example` para `plataforma/.env` e preencha `RANKING_ONLINE_URL=<sua_url>`.
5. Reinicie o container: `docker compose -f plataforma/docker-compose.yml up -d plataforma`.

Ao finalizar um lab completo, a pontuação é enviada via `POST`; ao abrir **Ranking**, a plataforma consulta o placar ao vivo via `GET`.

## Estrutura do projeto

```text
plataforma/
  Dockerfile              # Multi-stage: Node 22 (build React) -> Python 3.12 (FastAPI)
  docker-compose.yml      # Orquestra plataforma, MongoDB e os 6 alvos (+ profile atacante)
  subir.ps1               # Atalho PowerShell para Windows (standby, -Rebuild, -Parar)
  subir.sh                # Atalho Bash para Linux/macOS (--rebuild, --atacante, --parar)
  instalar.ps1            # Verificador e instalador assistido de pré-requisitos (Windows)
  requirements.txt        # Dependências Python de produção
  requirements-dev.txt    # Dependências de dev/testes (pytest, httpx)
  run.py                  # Ponto de entrada FastAPI (uvicorn)
  tests/                  # Suíte pytest da API
  app/
    labs_catalog.py       # Catálogo, frameworks, exames, missões e Mentor Adaptativo
    labs_data/            # 552 JSONs de labs/CTFs (roteiro, dicas, quiz, gabarito, flags SHA-256)
    db.py                 # Persistência MongoDB + fallback JSON local
    docker_control.py     # Allowlist, lab único e reset limpo 1-clique
    main.py               # Endpoints REST FastAPI + rate limiter
  frontend/               # Código-fonte React + Vite (CRT Dark Arcade)
```
