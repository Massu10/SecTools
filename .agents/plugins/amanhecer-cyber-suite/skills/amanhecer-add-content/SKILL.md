---
name: amanhecer-add-content
description: >-
  Use this skill when adding new divisions, tracks (trilhas), or labs/CTFs to
  the Amanhecer Labs platform in SecTools. Provides the token-efficient
  end-to-end procedure, catalog audit script, and file checklist.
---

# Adicionar Divisões, Trilhas e Labs na Amanhecer Labs

Siga este fluxo enxuto para evitar leitura desnecessária de centenas de JSONs.

## 1. Diagnóstico Instantâneo (Economia de Tokens)
Execute primeiro o auditor de catálogo para descobrir `max_ordem`, divisões, trilhas curtas e Bosses em 1 comando:
```powershell
python .agents/plugins/amanhecer-cyber-suite/skills/amanhecer-add-content/scripts/catalog_audit.py
```

## 2. Mapa de Arquivos por Tipo de Expansão
Consulte [architecture-map.md](./references/architecture-map.md) somente quando precisar do schema JSON completo ou da lista exata de pontos de integração.

- **Novos labs em trilha existente:**
  1. Adicione rotas/artefatos reais via skill `amanhecer-target-labs` (ou delegue para `cyber-target-engineer`).
  2. Crie os JSONs em `plataforma/app/labs_data/<ordem>-<id>.json` com hashes SHA-256 calculados por script Python (nunca manualmente).
  3. Se a trilha já tiver um Boss, atualize o `ordem` do Boss para continuar sendo o último lab da trilha.
- **Nova trilha em divisão existente:** adicione em `TRILHAS` (`plataforma/app/labs_catalog.py`), `TRACK_ICON_MAP` (`RetroIcons.jsx`) e `mapaTrilha` (`DifficultySkulls.jsx`).
- **Nova divisão inteira:** além dos itens acima, atualize `trilhas_desbloqueadas_para_usuario` (`labs_catalog.py`) e acione `cyber-ui-arcade` (`divisions.js`, `achievements.js`, sprite 16×16 em `RetroIcons.jsx`, 5 seletores em `theme.css`).

## 3. Validação Obrigatória
```powershell
python .agents/plugins/amanhecer-cyber-suite/skills/amanhecer-add-content/scripts/catalog_audit.py --strict
python .agents/plugins/amanhecer-cyber-suite/skills/amanhecer-target-labs/scripts/verify_flags.py
```
Em seguida, execute a skill `amanhecer-docker-release` se o usuário quiser aplicar nos containers.
