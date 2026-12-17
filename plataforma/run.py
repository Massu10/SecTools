#!/usr/bin/env python3
"""
run.py — Ponto de entrada da plataforma Amanhecer Labs (Python ou executável .exe).
"""

from __future__ import annotations

import argparse
import threading
import time
import webbrowser

import uvicorn

from app.main import app


def _abrir_navegador_depois(url: str) -> None:
    time.sleep(1.1)
    webbrowser.open(url)


def main() -> None:
    parser = argparse.ArgumentParser(description="Inicia a plataforma Amanhecer Labs.")
    parser.add_argument("--host", default="127.0.0.1", help="Endereço de escuta (padrão: 127.0.0.1)")
    parser.add_argument("--porta", type=int, default=8000, help="Porta HTTP (padrão: 8000)")
    parser.add_argument("--abrir", action="store_true", help="Abre o navegador automaticamente")
    args = parser.parse_args()

    url = f"http://{args.host}:{args.porta}"
    print(f"[ok] Amanhecer Labs ativa em: {url}")
    if args.abrir:
        threading.Thread(target=_abrir_navegador_depois, args=(url,), daemon=True).start()

    uvicorn.run(app, host=args.host, port=args.porta, log_level="info")


if __name__ == "__main__":
    main()
