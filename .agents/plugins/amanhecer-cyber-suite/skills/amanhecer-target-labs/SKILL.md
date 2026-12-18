---
name: amanhecer-target-labs
description: >-
  Use this skill when creating, modifying, or validating local synthetic target
  routes, HTTP headers, Base64/Hex/JWT artifacts, or flag extraction on
  amanhecer-web-labs (port 8085) and amanhecer-lab01-alvo (port 8080).
---

# Engenharia de Alvos Sintéticos & Validação de Flags

## Padrão Modular para `labs/web-alvo/`
1. **Evite editar blocos gigantes em `servidor_web_labs.py`.** Crie ou atualize um módulo temático (`rotas_expansao.py`, `rotas_novas_divisoes.py`, ou `rotas_<novo_tema>.py`) que exporte `CENARIOS_*` e `construir_rotas_*() -> (ROTAS_TEXTO, ROTAS_HEADERS)`.
2. **Importe no rodapé de `servidor_web_labs.py`** dentro de `try/except ImportError` atualizando `ROTAS_TEXTO` e `ROTAS_HEADERS`.
3. **Atualize `labs/web-alvo/Dockerfile`** adicionando o novo arquivo `.py` na instrução `COPY ... /opt/web-labs/`.

## Padrão de Artefatos Verificáveis
- **Etapa 1 (Header HTTP):** devolva `FLAG{...}` via `ROTAS_HEADERS[rota]` (`X-<Tema>-*` ou `Set-Cookie`).
- **Etapa 2 (Base64 / JWT):** codifique em tempo de execução com `base64.b64encode(...)` ou Base64URL (`evidencia_b64`).
- **Etapa 3 (Hex):** codifique em tempo de execução com `.encode("utf-8").hex()` (`hardening_hex`).
- Mantenha todas as rotas **100% read-only e sintéticas**, sem chamadas de shell ou credenciais reais.

## Validação Automatizada ao Vivo
Rode o verificador que sobe `WebLabHandler` em porta efêmera local, consulta todas as rotas declaradas, decodifica as flags e confere 100% dos SHA-256 contra `plataforma/app/labs_data/`:
```powershell
python .agents/plugins/amanhecer-cyber-suite/skills/amanhecer-target-labs/scripts/verify_flags.py
```
