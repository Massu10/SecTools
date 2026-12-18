---
name: amanhecer-arcade-ui
description: >-
  Use this skill when modifying the Amanhecer Labs React/Vite CRT Dark Arcade
  frontend: adding division cards, 16x16 retro pixel art sprites, difficulty
  skulls, achievements, CSS division themes, or compiling static assets.
---

# UI CRT Dark Arcade — Sprites, Divisões & Build

Consulte [ui-tokens.md](./references/ui-tokens.md) para a paleta completa do `BASE_PALETTE` (sprites 16×16) e o template dos 5 seletores CSS de divisão.

## Checklist de Nova Divisão ou Trilha na UI
1. **`plataforma/frontend/src/utils/divisions.js`**: adicione o objeto de metadados em `DIVISIONS` (`progression.js` herda `DIVISION_IDS` automaticamente).
2. **`plataforma/frontend/src/components/Common/RetroIcons.jsx`**:
   - Para nova divisão: crie um sprite 16×16 válido em `SPRITES` (16 strings × 16 chars) e registre em `RetroDivisionIcon`.
   - Para nova trilha: registre em `TRACK_ICON_MAP`.
3. **`plataforma/frontend/src/components/Common/DifficultySkulls.jsx`**: adicione a trilha em `mapaTrilha` (nível `1` a `6`).
4. **`plataforma/frontend/src/utils/achievements.js`**: adicione medalha de conclusão da trilha inicial (ex.: `trilhasOk.has("<trilha_id>")`).
5. **`plataforma/frontend/src/styles/theme.css`**: adicione os 5 blocos de cor para a nova divisão (`.track-retro-icon-box.team-<id>`, `.team-tab.<id>`, `.badge.team-<id>`, `.team-section-header.<id>`, `.track-card.team-<id>`).

## Build & Verificação (PowerShell 5.1)
```powershell
Set-Location plataforma\frontend; npm run build
```
Confirme saída limpa em `plataforma/static/` (`vite build` sem erros).
