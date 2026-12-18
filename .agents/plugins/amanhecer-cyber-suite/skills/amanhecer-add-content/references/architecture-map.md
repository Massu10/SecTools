# Mapa Arquitetural — Amanhecer Labs

## Pontos de Integração
| Camada | Arquivo | O que registrar |
| :--- | :--- | :--- |
| Backend catálogo | `plataforma/app/labs_catalog.py` | `TRILHAS`, tupla de equipes em `trilhas_desbloqueadas_para_usuario` |
| Dados dos labs | `plataforma/app/labs_data/<ordem>-<id>.json` | Schema de lab/CTF com `flags[].sha256` |
| Alvo Web (8085) | `labs/web-alvo/rotas_*.py`, `servidor_web_labs.py`, `Dockerfile` | Rotas `ROTAS_TEXTO` + cabeçalhos `ROTAS_HEADERS` + `COPY` |
| Alvo Rede (8080/2121) | `labs/01-netcat-hashes/servidor/gerar_artefatos.py`, `alvo_lab.py` | Artefatos gerados e rotas TCP/UDP |
| UI divisões | `plataforma/frontend/src/utils/divisions.js` | `DIVISIONS` (progression.js importa `DIVISION_IDS` automaticamente) |
| UI ícones | `plataforma/frontend/src/components/Common/RetroIcons.jsx` | `SPRITES`, `TRACK_ICON_MAP`, `RetroDivisionIcon` |
| UI dificuldade | `plataforma/frontend/src/components/Common/DifficultySkulls.jsx` | `mapaTrilha` (1 a 6) |
| UI medalhas | `plataforma/frontend/src/utils/achievements.js` | Medalha da nova divisão (`trilhasOk.has(...)`) |
| UI estilos | `plataforma/frontend/src/styles/theme.css` | 5 blocos CSS por divisão (`team-<id>` / `.team-tab.<id>`) |

## Schema Enxuto de Lab JSON (`web-labs`)
```json
{
  "ordem": 345,
  "id": "exemplo-345-slug",
  "codigo": "EX 01",
  "trilha_id": "trilha-alvo",
  "equipe": "cloud",
  "is_boss": false,
  "titulo": "EX 01 — Título Claro",
  "resumo": "Descrição objetiva do cenário defensivo.",
  "modo": "Intermediário",
  "como_rodar": {
    "resumo": "Clique em Iniciar Lab para subir o ambiente isolado e liberar a porta 8085 para sua VM Kali.",
    "containers": ["amanhecer-web-labs"],
    "alvo_host": "web-labs",
    "alvo_ip": "web-labs (172.29.0.30:8085)",
    "url_local": "http://127.0.0.1:8085/rota/exemplo",
    "portas": [{"porta": 8085, "nome": "Ambiente Local (HTTP)"}]
  },
  "dicas": ["Dica 1", "Dica 2", "Dica 3"],
  "comandos_dicas": [
    {"ferramenta": "curl + grep", "uso": "...", "parametros": "curl -sI http://$ALVO/rota/exemplo"}
  ],
  "flags": [
    {"id": "exemplo-345-slug-etapa1", "titulo": "Etapa 1", "descricao": "...", "pontos": 60, "sha256": "<sha256>"}
  ],
  "conteudo": "# Roteiro Markdown...",
  "gabarito": "# Gabarito com comandos de verificação e mitigação..."
}
```
