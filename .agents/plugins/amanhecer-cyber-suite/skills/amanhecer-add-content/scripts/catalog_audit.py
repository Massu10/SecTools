#!/usr/bin/env python3
"""
catalog_audit.py — Auditoria ultracompacta do catálogo Amanhecer Labs.
Projetado para economia de tokens: resume divisões, trilhas, max_ordem e integridade em ~25 linhas.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "plataforma"))

from app.labs_catalog import (  # noqa: E402
    TRILHAS,
    carregar_catalogo,
    carregar_labs_brutos,
    mapa_flags_todos_labs,
    mapa_trilhas_labs,
    trilhas_desbloqueadas_para_usuario,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Auditoria compacta do catálogo Amanhecer Labs.")
    parser.add_argument("--strict", action="store_true", help="Retorna código 1 se encontrar anomalias.")
    parser.add_argument("--min-labs", type=int, default=6, help="Mínimo esperado de labs por trilha (padrão: 6).")
    args = parser.parse_args()

    cat = carregar_catalogo()
    brutos = carregar_labs_brutos()
    mapa = mapa_trilhas_labs()
    fmap = mapa_flags_todos_labs()

    max_ordem = max((int(d.get("ordem", 0)) for d in brutos), default=0)
    total_flags = sum(len(v) for v in fmap.values())
    trilhas_ids = {t["id"] for t in TRILHAS}

    erros: list[str] = []
    avisos: list[str] = []

    # Orfãos ou IDs duplicados
    vistos: set[str] = set()
    for d in brutos:
        lid = d["id"]
        if lid in vistos:
            erros.append(f"ID duplicado: {lid}")
        vistos.add(lid)
        if d.get("trilha_id") not in trilhas_ids:
            erros.append(f"Lab órfão sem trilha registrada: {lid} -> {d.get('trilha_id')}")

    # Agrupamento por divisão e checagem de desbloqueio inicial
    desbloq = trilhas_desbloqueadas_para_usuario([])
    por_eq: dict[str, list[tuple[str, int]]] = {}
    for t in TRILHAS:
        eq = t.get("equipe", "red")
        qtd = len(mapa.get(t["id"], []))
        por_eq.setdefault(eq, []).append((t["id"], qtd))
        if qtd == 0:
            erros.append(f"Trilha vazia: {t['id']}")
        elif qtd < args.min_labs:
            avisos.append(f"Trilha curta (<{args.min_labs}): {t['id']} ({qtd} labs)")

    for eq, lista in por_eq.items():
        primeira = lista[0][0]
        if not desbloq.get(primeira, {}).get("desbloqueada"):
            erros.append(f"Primeira trilha bloqueada em {eq}: {primeira}")

    print(
        f"AMANHECER LABS | divisoes={len(por_eq)} | trilhas={len(TRILHAS)} | "
        f"labs={len(cat['labs'])} | flags={total_flags} | max_ordem={max_ordem}"
    )
    for eq, lista in por_eq.items():
        total_eq = sum(q for _, q in lista)
        min_eq = min(q for _, q in lista)
        print(f"  {eq:10s}: {len(lista):2d} trilha(s) | {total_eq:3d} labs | min={min_eq}")

    if avisos:
        print("AVISOS:")
        for a in avisos:
            print(f"  - {a}")
    if erros:
        print("ERROS:")
        for e in erros:
            print(f"  - {e}")
        return 1 if args.strict else 0

    print("[OK] Integridade do catálogo validada.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
