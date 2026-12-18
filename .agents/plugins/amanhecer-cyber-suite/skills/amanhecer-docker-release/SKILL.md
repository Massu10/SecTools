---
name: amanhecer-docker-release
description: >-
  Use this skill when rebuilding Docker target and platform containers,
  verifying the live /api/catalogo endpoint on Windows PowerShell 5.1, or
  committing and merging feature branches into dev for SecTools.
---

# Docker Rebuild, Smoke-Test & Fluxo Git (Windows PowerShell 5.1)

## 1. Rebuild Limpo dos Alvos & Subida da Stack
Remova os containers de alvo antigos (`alvo-rede` e `web-labs`) antes de rodar `subir.ps1 -Rebuild` para garantir que novas rotas sejam recriadas a partir das imagens novas:
```powershell
docker compose -f plataforma/docker-compose.yml rm -sf alvo-rede web-labs; if ($LASTEXITCODE -eq 0) { .\plataforma\subir.ps1 -Rebuild }
```

## 2. Verificação ao Vivo da API
Confirme dentro do container que o catálogo carregou o número exato de divisões, trilhas, labs e flags:
```powershell
docker exec amanhecer-plataforma python -c "import urllib.request, json; from collections import Counter; d=json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/catalogo', timeout=5)); eq=Counter(l['equipe'] for l in d['labs']); print('divisoes:', len(eq), '| trilhas:', len(d['trilhas']), '| labs:', len(d['labs']), '| flags:', sum(len(l['flags']) for l in d['labs']))"
```

## 3. Fluxo Git Padronizado do Repositório
- Nunca faça stage de `.vscode/`, `plataforma/.env` ou `plataforma/static/`.
- Trabalhe em `feature/<num>-<slug>` (ou `fix/<num>-<slug>`), faça commit convencional, push da branch, merge `--no-ff` em `dev` (`merge: integra <branch> na dev`) e push de `dev`.
- Nunca dê push em `main` sem solicitação explícita do usuário.
