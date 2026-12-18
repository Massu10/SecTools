# Amanhecer Cyber Suite — Regras de Performance, Economia de Tokens & Arquitetura

Estas diretrizes aplicam-se ao workspace `SecTools` (plataforma **Amanhecer Labs**).

## 1. Economia de Tokens (Obrigatório)
- **Nunca leia dezenas de JSONs em `plataforma/app/labs_data/` manualmente.** Use o script determinístico `python .agents/plugins/amanhecer-cyber-suite/skills/amanhecer-add-content/scripts/catalog_audit.py` para consultar contagens, ordens máximas, divisões, trilhas e Bosses em ~20 linhas.
- **Nunca faça dump completo de `servidor_web_labs.py` (~1.270 linhas) ou `theme.css` (~2.200 linhas).** Leia apenas o intervalo de linhas necessário ou delegue a edição ao subagente especialista correspondente.
- **Ative apenas a skill necessária** para a tarefa atual (disclosure progressivo) e prefira `model: "flash"` em subagentes para tarefas mecânicas/repetitivas e `inherit` para arquitetura ou segurança.

## 2. Roteamento para Agentes Especialistas
- **`cyber-catalog-architect`**: novas divisões/trilhas em `plataforma/app/labs_catalog.py`, criação/ajuste de JSONs em `plataforma/app/labs_data/` e geração de hashes SHA-256.
- **`cyber-target-engineer`**: novas rotas sintéticas read-only em `labs/web-alvo/` (`rotas_*.py`, `servidor_web_labs.py`, `Dockerfile`) e `labs/01-netcat-hashes/servidor/`.
- **`cyber-ui-arcade`**: `divisions.js`, `progression.js`, `achievements.js`, sprites 16×16 em `RetroIcons.jsx`, `DifficultySkulls.jsx`, `theme.css` e `npm run build`.
- **`cyber-domain-reviewer`** *(somente leitura)*: revisão técnica, pedagógica e de segurança defensiva dos cenários e gabaritos.
- **`cyber-qa-ops`**: validação automatizada de flags via HTTP, rebuild Docker (`subir.ps1 -Rebuild`), teste de `/api/catalogo` e fluxo Git (`feature/*` → `dev`).

## 3. Invariantes da Plataforma
- **Flags reais:** todo lab/CTF novo deve ter flags realmente servidas nos alvos locais (`web-labs:8085` ou `alvo-rede:8080`) e validadas por SHA-256 contra o catálogo.
- **1 Boss no final de cada trilha:** o último `ordem` de cada trilha é o Chefão (`is_boss: true`). Ao adicionar labs a uma trilha existente, ajuste `ordem` para preservar o Boss no final.
- **Foco defensivo e ético:** todos os cenários são 100% sintéticos, read-only e educacionais; nunca gere exploits funcionais, scanners ofensivos automatizados ou credenciais reais.
- **Ambiente Windows PowerShell 5.1:** use `;` com `$LASTEXITCODE` (nunca `&&`), e reconstrua alvos com `docker compose -f plataforma/docker-compose.yml rm -sf alvo-rede web-labs; .\plataforma\subir.ps1 -Rebuild`.
