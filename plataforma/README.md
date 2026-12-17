# Amanhecer Labs — Plataforma Docker de Trilhas & CTF

Plataforma web em **React + FastAPI + MongoDB** empacotada integralmente com **Docker Compose** (build multi-estágio). Um único comando sobe:

- **Plataforma Web (`amanhecer-plataforma`):** React com tema roxo neon + ciano elétrico, sidebar retrátil (Hide/Show), autenticação (login, cadastro e recuperação de senha), organização por lab com **controle 1-clique dos containers** (Iniciar / Reiniciar / Parar), validação de flags SHA-256, dicas/comandos Kali por lab, gabarito e ranking com pódio Top 3 + Top 10 (`http://127.0.0.1:8000`).
- **MongoDB (`amanhecer-mongodb`):** persistência das contas, flags capturadas, labs concluídos e pontuação.
- **Alvo do Lab 01 (`amanhecer-lab01-alvo`):** servidor multisserviço isolado (`alvo-rede` / `172.29.0.20`).
- **Servidor Web Interno (`amanhecer-web-labs`):** páginas HTML, cabeçalhos, cookies, `robots.txt` e APIs fictícias exclusivamente na rede local (`http://127.0.0.1:8085` / `web-labs:8085`) para os 50 CTFs web.
- **Container Atacante (`amanhecer-lab01-atacante`):** ambiente Linux pronto com `nc`, `john`, `hashcat`, `curl` e wordlist do laboratório (`172.29.0.10`).

## Requisitos

- **Docker Desktop** (Windows/macOS) ou **Docker Engine + Docker Compose** (Linux).

## Como rodar (Docker)

Você só precisa subir a plataforma **uma única vez**. Todos os laboratórios ficam em **standby** e são iniciados, trocados ou encerrados com **1 clique pelo botão "Iniciar Lab"** dentro da própria plataforma (sem rodar comandos de subida na mão).

### Windows (PowerShell)

```powershell
# Subir a plataforma + MongoDB e preparar os containers dos labs em standby
.\plataforma\subir.ps1

# Parar tudo
.\plataforma\subir.ps1 -Parar
```

### Linux / macOS / qualquer terminal

```bash
cd plataforma
docker compose build
docker compose create alvo-rede web-labs atacante
docker compose up -d mongodb plataforma
```

Depois acesse: **http://127.0.0.1:8000**, escolha qualquer lab nas trilhas **Red Team** ou **Blue Team** e clique em **Iniciar Lab**.

Para encerrar tudo:
```bash
docker compose down
```

## Ranking Online com Google Sheets (Opcional)

Para compartilhar um ranking global online entre várias máquinas usando uma planilha no seu próprio Google Drive (sem precisar de servidor externo):

1. Crie uma planilha no Google Drive (ex.: `Amanhecer Labs - Ranking`).
2. Abra **Extensões → Apps Script**, cole o código de `plataforma/google-sheets/Code.gs` e salve.
3. Clique em **Implantar → Nova implantação → App da Web** (*Executar como: Eu*, *Quem pode acessar: Qualquer pessoa*) e copie a URL `https://script.google.com/macros/s/.../exec`.
4. Copie `plataforma/.env.example` para `plataforma/.env` e preencha `RANKING_ONLINE_URL=<sua_url>`.
5. Reinicie o container: `docker compose up -d plataforma`.

A partir daí, **ao finalizar um CTF/lab completo**, a pontuação do usuário é enviada via `POST` para a sua planilha, e **toda vez que clicar em Ranking** a plataforma faz um `GET` ao vivo para exibir o placar atualizado.

## Estrutura do projeto

```text
plataforma/
  Dockerfile           # Multi-stage: Node 22 (build React) -> Python 3.12 (FastAPI)
  docker-compose.yml   # Orquestra plataforma, MongoDB, alvo-rede e atacante
  subir.ps1            # Atalho PowerShell para Windows
  requirements.txt     # Dependências Python do backend
  app/
    labs_data/         # Conteúdo dos labs (roteiro, como rodar, dicas, gabarito e flags SHA-256)
  frontend/            # Código-fonte React + Vite componentizado
```
