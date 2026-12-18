# Referência de Tokens UI — CRT Dark Arcade

## `BASE_PALETTE` válida para sprites 16×16 (`RetroIcons.jsx`)
- Estrutura: `.` (transparente), `k` (`#0B0E14` contorno), `w` (`#E2E8F0` brilho), `d` (`#131823` escuro), `s` (`#232C3F` borda), `g` (`#8B9BB4` cinza), `l` (`#CBD5E1` prata)
- Vermelho/Rosa: `r` (`#FF2A6D`), `R` (`#FF6B9A`), `x` (`#B5174B`)
- Ciano: `c` (`#05D9E8`), `C` (`#7CF0FA`), `b` (`#038EA0`)
- Roxo: `p` (`#9D4EDD`), `P` (`#CFA2FA`), `v` (`#6928A8`)
- Verde Menta: `e` (`#00F090`), `E` (`#7CFFD0`), `f` (`#00A866`)
- Ouro/Laranja: `y` (`#FFC857`), `Y` (`#FFE49E`), `a` (`#C48A18`), `o` (`#FF9F43`), `O` (`#FFC68A`)
- Magenta: `m` (`#E056FD`), `M` (`#F5B8FF`), `q` (`#9B25B8`)

> Regra: cada sprite em `SPRITES` deve ter exatamente **16 linhas** de **16 caracteres**, usando somente as chaves acima (case-sensitive).

## Template dos 5 Blocos CSS em `plataforma/frontend/src/styles/theme.css`
Substitua `<id>`, `<hex>` e `<rgb>` (ex.: `56, 189, 248`):

```css
.track-retro-icon-box.team-<id> { border-color: rgba(<rgb>, 0.6); background: rgba(<rgb>, 0.1); }
.team-tab.<id> .div-mini-fill { background: linear-gradient(90deg, <hex>, var(--reward)); }
.badge.team-<id> { color: <hex>; border-color: rgba(<rgb>, 0.6); background: rgba(<rgb>, 0.14); }
.team-tab.<id> .team-tab-icon { color: <hex>; border-color: rgba(<rgb>, 0.58); background: rgba(<rgb>, 0.12); }
.team-tab.<id>:hover, .team-tab.<id>.active { border-color: <hex>; background: linear-gradient(135deg, rgba(<rgb>, 0.17), var(--surface)); box-shadow: 0 0 16px rgba(<rgb>, 0.2), var(--shadow-pixel); }
.team-tab.<id>.active .team-tab-meta { color: <hex>; }
.team-section-header.<id> { border-color: rgba(<rgb>, 0.58); background: linear-gradient(90deg, rgba(<rgb>, 0.16), var(--surface)); }
.team-section-header.<id> h3 { color: <hex>; }
.track-card.team-<id> { border-left: 4px solid <hex>; }
.track-card.team-<id>.is-collapsed:hover, .track-card.team-<id>.is-open { border-color: rgba(<rgb>, 0.68); }
```
