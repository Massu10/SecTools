"""
labs_catalog.py — Catálogo autossuficiente da plataforma Amanhecer Labs.

Todas as informações dos laboratórios (roteiro, como rodar, dicas, gabarito
e flags SHA-256) ficam armazenadas em plataforma/app/labs_data/*.json.
Para adicionar um novo lab, basta criar um novo arquivo JSON nessa pasta.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

LABS_DATA_DIR = Path(__file__).resolve().parent / "labs_data"

TRILHAS: list[dict[str, Any]] = [
    {
        "id": "trilha-fundamentos",
        "titulo": "Trilha 1 — Fundamentos de Rede & Hashes",
        "descricao": "Primeiros passos em ambiente isolado: portas TCP, banners, HTTP manual, arquivos protegidos e formatos de hash.",
        "nivel": "Nível 1 · Iniciante",
        "cor": "#b84dff",
    },
    {
        "id": "trilha-investigacao",
        "titulo": "Trilha 2 — Web, Metadados & Logs",
        "descricao": "Higiene de publicação web, revisão de metadados EXIF, triagem de logs e análise inicial de tráfego.",
        "nivel": "Nível 2 · Básico",
        "cor": "#22d3ee",
    },
    {
        "id": "trilha-redes-pacotes",
        "titulo": "Trilha 3 — Redes, DNS & Análise de Pacotes",
        "descricao": "Diagnóstico DNS, reconstrução de fluxos TCP/UDP, validação TLS, segmentação e revisão de protocolos legados.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#a78bfa",
    },
    {
        "id": "trilha-appsec-web",
        "titulo": "Trilha 4 — Segurança de Aplicações Web",
        "descricao": "Cabeçalhos HTTP de segurança, sessões e JWT, controle de acesso, validação de entradas, APIs e uploads seguros.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#f472b6",
    },
    {
        "id": "trilha-linux-forense",
        "titulo": "Trilha 5 — Linux, Forense & Resposta a Incidentes",
        "descricao": "Permissões POSIX, auditoria de processos/serviços, integridade por hashes, cron, linha do tempo e hardening SSH.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#34d399",
    },
    {
        "id": "trilha-caixa-preta",
        "titulo": "Trilha 6 — Operações Caixa-Preta & Arquitetura Defensiva",
        "descricao": "Desafios completos sem roteiro fixo para consolidar metodologia de investigação, correlação e mitigação.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#fbbf24",
    },
    {
        "id": "trilha-web-inspecao",
        "titulo": "Trilha 7 — Páginas Web na Rede Interna: Inspeção & HTML",
        "descricao": "Analise páginas web hospedadas exclusivamente na rede local (127.0.0.1:8085): comentários HTML, robots.txt, sitemaps, backups e sourcemaps.",
        "nivel": "Nível 2 · Básico",
        "cor": "#38bdf8",
    },
    {
        "id": "trilha-web-headers-apis",
        "titulo": "Trilha 8 — Páginas Web na Rede Interna: Headers, Cookies & APIs",
        "descricao": "Audite cabeçalhos de segurança (CSP, HSTS, CORS), cookies, tokens JWT e endpoints JSON locais na intranet isolada.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#c084fc",
    },
    {
        "id": "trilha-web-forense",
        "titulo": "Trilha 9 — Forense Web, OSINT Local & Investigação Corporativa",
        "descricao": "Investigue portais fictícios da intranet, changelogs, métricas, logs HTTP, diretórios internos e feeds XML na rede local.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#f472b6",
    },
    {
        "id": "trilha-web-operacoes",
        "titulo": "Trilha 10 — Operações Web & Rede Avançadas (Caixa-Preta)",
        "descricao": "12 operações finais combinando inspeção de páginas web internas, APIs, cabeçalhos, logs e hardening completo.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#fbbf24",
    },
]


def carregar_labs_brutos() -> list[dict[str, Any]]:
    """Carrega todos os arquivos JSON de plataforma/app/labs_data/ ordenados por 'ordem'."""
    if not LABS_DATA_DIR.exists():
        return []
    registros: list[dict[str, Any]] = []
    for arquivo in sorted(LABS_DATA_DIR.glob("*.json")):
        try:
            dado = json.loads(arquivo.read_text(encoding="utf-8"))
            if isinstance(dado, dict) and dado.get("id"):
                dado["_arquivo"] = arquivo.name
                registros.append(dado)
        except (OSError, json.JSONDecodeError):
            continue
    registros.sort(key=lambda item: (int(item.get("ordem", 999)), str(item.get("id", ""))))
    return registros


def obter_lab_por_id(lab_id: str) -> dict[str, Any] | None:
    for item in carregar_labs_brutos():
        if item["id"] == lab_id:
            return item
    return None


def mapa_trilhas_labs() -> dict[str, list[str]]:
    """Retorna { trilha_id: [lab_id, ...] } para cálculo automático de trilhas concluídas e nível."""
    mapa: dict[str, list[str]] = {t["id"]: [] for t in TRILHAS}
    for lab in carregar_labs_brutos():
        tid = lab.get("trilha_id", "")
        if tid in mapa:
            mapa[tid].append(lab["id"])
    return mapa


def mapa_flags_todos_labs() -> dict[str, list[dict[str, Any]]]:
    """Retorna { lab_id: [ {id, titulo, descricao, pontos, sha256}, ... ] } para validação server-side."""
    out: dict[str, list[dict[str, Any]]] = {}
    for lab in carregar_labs_brutos():
        flags = [
            f
            for f in lab.get("flags", [])
            if isinstance(f, dict) and f.get("id") and f.get("sha256")
        ]
        out[lab["id"]] = flags
    return out


def carregar_catalogo() -> dict[str, Any]:
    labs_publicos: list[dict[str, Any]] = []
    for lab in carregar_labs_brutos():
        flags_brutas = [
            f
            for f in lab.get("flags", [])
            if isinstance(f, dict) and f.get("id") and f.get("sha256")
        ]
        # Nunca expõe o hash sha256 na resposta pública do catálogo
        flags_publicas = [
            {
                "id": f["id"],
                "titulo": f.get("titulo", f["id"]),
                "descricao": f.get("descricao", ""),
                "pontos": int(f.get("pontos", 0)),
            }
            for f in flags_brutas
        ]
        total_pontos = sum(f["pontos"] for f in flags_publicas)

        labs_publicos.append(
            {
                "id": lab["id"],
                "codigo": lab.get("codigo", ""),
                "trilha_id": lab.get("trilha_id", ""),
                "titulo": lab.get("titulo", lab["id"]),
                "resumo": lab.get("resumo", ""),
                "modo": lab.get("modo", "Guiado"),
                "pontos": total_pontos,
                "flags": flags_publicas,
                "como_rodar": lab.get("como_rodar", {"resumo": "", "comandos": [], "portas": []}),
                "dicas": lab.get("dicas", []),
                "comandos_dicas": lab.get("comandos_dicas", []),
                "conteudo": lab.get("conteudo", ""),
                "gabarito": lab.get("gabarito", ""),
                "arquivo_fonte": f"plataforma/app/labs_data/{lab.get('_arquivo', '')}",
            }
        )
    return {"trilhas": TRILHAS, "labs": labs_publicos}
