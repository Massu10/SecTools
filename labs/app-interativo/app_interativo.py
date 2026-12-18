#!/usr/bin/env python3
"""
app_interativo.py — Serviço REST/SQLite didático isolado da Amanhecer Labs (porta 8086/tcp).

Demonstra na prática boas práticas de desenvolvimento seguro de APIs:
- Consultas SQLite parametrizadas
- Emissão e verificação de token assinado (HMAC-SHA256)
- Validação de ownership por registro (retorna 403 em recurso de outro usuário)
- Persistência de notas com escape HTML e CSP
- Rate limiting real em janela deslizante (HTTP 429)
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import html
import json
import sqlite3
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

DB_PATH = str(Path(tempfile.gettempdir()) / "amanhecer_interativo.db")
SIGNING_KEY = b"amanhecer-lab-local-demo-hmac-key-2026"
DB_LOCK = threading.Lock()
RATE_LOCK = threading.Lock()
RATE_BUCKET: dict[str, list[float]] = {}

DEMO_USER = "analista"
DEMO_PASS = "AmanhecerLab2026!"


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _b64url_decode(texto: str) -> bytes:
    pad = "=" * ((4 - len(texto) % 4) % 4)
    return base64.urlsafe_b64decode(texto + pad)


def _criar_jwt(payload: dict[str, Any]) -> str:
    hdr = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode("utf-8"))
    pld = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    msg = f"{hdr}.{pld}".encode("ascii")
    sig = _b64url_encode(hmac.new(SIGNING_KEY, msg, hashlib.sha256).digest())
    return f"{hdr}.{pld}.{sig}"


def _validar_jwt(token: str) -> dict[str, Any] | None:
    partes = token.split(".")
    if len(partes) != 3:
        return None
    msg = f"{partes[0]}.{partes[1]}".encode("ascii")
    esperada = _b64url_encode(hmac.new(SIGNING_KEY, msg, hashlib.sha256).digest())
    if not hmac.compare_digest(esperada, partes[2]):
        return None
    try:
        return json.loads(_b64url_decode(partes[1]).decode("utf-8"))
    except Exception:
        return None


def _init_db() -> None:
    with DB_LOCK:
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS faturas ("
            "id INTEGER PRIMARY KEY, dono_id INTEGER NOT NULL, descricao TEXT NOT NULL, valor TEXT NOT NULL)"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS comentarios ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, autor TEXT NOT NULL, texto TEXT NOT NULL, criado_em TEXT NOT NULL)"
        )
        cur.execute("SELECT COUNT(*) FROM faturas")
        if cur.fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO faturas (id, dono_id, descricao, valor) VALUES (?, ?, ?, ?)",
                [
                    (1, 101, "Assinatura Lab Mensal — analista", "R$ 0,00 (simulado)"),
                    (2, 102, "Relatorio Interno — auditor", "R$ 0,00 (restrito)"),
                ],
            )
        cur.execute("SELECT COUNT(*) FROM comentarios")
        if cur.fetchone()[0] == 0:
            cur.execute(
                "INSERT INTO comentarios (autor, texto, criado_em) VALUES (?, ?, ?)",
                ("sistema", "Mural didatico inicializado com escape HTML e consultas parametrizadas.", "2026-12-18"),
            )
        con.commit()
        con.close()


class AppInterativoHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return

    def _json(self, status: int, body: dict[str, Any], headers: dict[str, str] | None = None) -> None:
        raw = json.dumps(body, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'")
        if headers:
            for k, v in headers.items():
                self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(raw)

    def _ler_json_body(self) -> dict[str, Any]:
        try:
            n = min(int(self.headers.get("Content-Length", "0")), 8192)
            raw = self.rfile.read(n).decode("utf-8") if n > 0 else "{}"
            data = json.loads(raw)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _usuario_bearer(self) -> dict[str, Any] | None:
        auth = self.headers.get("Authorization", "")
        if not auth.lower().startswith("bearer "):
            return None
        return _validar_jwt(auth[7:].strip())

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]

        if path in ("/", "/health"):
            self._json(
                200,
                {
                    "servico": "amanhecer-app-interativo",
                    "status": "online",
                    "porta": 8086,
                    "endpoints": [
                        "POST /api/v1/login (usuario=analista, senha=AmanhecerLab2026!)",
                        "GET /api/v1/faturas/1 (com Bearer JWT do login)",
                        "GET /api/v1/faturas/2 (valida bloqueio 403 de ownership)",
                        "GET / POST /api/v1/comentarios (persistencia SQLite segura)",
                        "GET /api/v1/rate-check (limite de 5 req / 15s -> HTTP 429)",
                    ],
                },
            )
            return

        if path.startswith("/api/v1/faturas/"):
            claims = self._usuario_bearer()
            if not claims:
                self._json(401, {"erro": "Envie Authorization: Bearer <token> obtido em POST /api/v1/login."})
                return
            try:
                fid = int(path.rstrip("/").split("/")[-1])
            except ValueError:
                self._json(400, {"erro": "ID de fatura invalido."})
                return
            with DB_LOCK:
                con = sqlite3.connect(DB_PATH)
                row = con.execute("SELECT id, dono_id, descricao, valor FROM faturas WHERE id = ?", (fid,)).fetchone()
                con.close()
            if not row:
                self._json(404, {"erro": "Fatura nao encontrada."})
                return
            if int(row[1]) != int(claims.get("uid", -1)):
                self._json(
                    403,
                    {
                        "erro": "Acesso negado: controle de propriedade (ownership) bloqueou leitura de recurso de outro usuario.",
                        "controle_ativo": "Verificacao server-side uid == dono_id",
                    },
                )
                return
            self._json(
                200,
                {
                    "fatura": {"id": row[0], "dono_id": row[1], "descricao": row[2], "valor": row[3]},
                    "controle_ativo": "Ownership validado no servidor com consulta SQLite parametrizada.",
                    "hardening_hex": b"FLAG{inter_bola_safe_379}".hex(),
                },
            )
            return

        if path == "/api/v1/comentarios":
            with DB_LOCK:
                con = sqlite3.connect(DB_PATH)
                rows = con.execute("SELECT id, autor, texto, criado_em FROM comentarios ORDER BY id DESC LIMIT 20").fetchall()
                con.close()
            self._json(
                200,
                {
                    "comentarios": [
                        {"id": r[0], "autor": r[1], "texto": r[2], "criado_em": r[3]} for r in rows
                    ],
                },
            )
            return

        if path == "/api/v1/rate-check":
            ip = self.client_address[0]
            agora = time.time()
            with RATE_LOCK:
                janela = [t for t in RATE_BUCKET.get(ip, []) if agora - t <= 15.0]
                janela.append(agora)
                RATE_BUCKET[ip] = janela
                qtd = len(janela)
            if qtd > 5:
                self._json(
                    429,
                    {
                        "status": "rate_limit_ativo",
                        "mensagem": "Limite de 5 requisicoes em 15s atingido (HTTP 429). Controle anti-abuso funcionando!",
                        "hardening_hex": b"FLAG{inter_api_arena_380}".hex(),
                    },
                    headers={
                        "Retry-After": "15",
                        "X-RateLimit-Remaining": "0",
                        "X-RateLimit-Audit": "FLAG{inter_ratelimit_429_380}",
                    },
                )
                return
            self._json(
                200,
                {
                    "status": "ok",
                    "requisicao_na_janela": qtd,
                    "limite": 5,
                    "dica": "Envie mais requisicoes em menos de 15 segundos para testar o bloqueio HTTP 429.",
                },
                headers={"X-RateLimit-Remaining": str(max(0, 5 - qtd))},
            )
            return

        self._json(404, {"erro": "Rota nao encontrada.", "rota": path})

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        body = self._ler_json_body()

        if path == "/api/v1/login":
            user = str(body.get("usuario", "")).strip()
            pwd = str(body.get("senha", ""))
            if user == DEMO_USER and hmac.compare_digest(pwd, DEMO_PASS):
                token = _criar_jwt(
                    {
                        "uid": 101,
                        "sub": DEMO_USER,
                        "role": "analista",
                        "audit_flag": "FLAG{inter_jwt_claim_379}",
                    }
                )
                self._json(
                    200,
                    {
                        "ok": True,
                        "token": token,
                        "uso": "Use Authorization: Bearer <token> em GET /api/v1/faturas/1 e /api/v1/faturas/2",
                    },
                    headers={
                        "Set-Cookie": "sessao_lab=demo_v1; Path=/; HttpOnly; SameSite=Lax",
                        "X-Auth-Audit": "FLAG{inter_login_jwt_379}",
                    },
                )
                return
            self._json(401, {"erro": "Credenciais de demonstracao invalidas. Use analista / AmanhecerLab2026!."})
            return

        if path == "/api/v1/comentarios":
            autor = html.escape(str(body.get("autor", "anonimo")).strip()[:40] or "anonimo")
            texto = html.escape(str(body.get("texto", "")).strip()[:240])
            if not texto:
                self._json(400, {"erro": "Informe o campo 'texto' no JSON."})
                return
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            with DB_LOCK:
                con = sqlite3.connect(DB_PATH)
                con.execute("INSERT INTO comentarios (autor, texto, criado_em) VALUES (?, ?, ?)", (autor, texto, ts))
                con.commit()
                rows = con.execute("SELECT id, autor, texto, criado_em FROM comentarios ORDER BY id DESC LIMIT 10").fetchall()
                con.close()
            self._json(
                201,
                {
                    "ok": True,
                    "mensagem": "Comentario persistido com consulta parametrizada e escape HTML.",
                    "comentarios": [{"id": r[0], "autor": r[1], "texto": r[2], "criado_em": r[3]} for r in rows],
                },
                headers={"X-State-Audit": "FLAG{inter_sqlite_post_380}"},
            )
            return

        self._json(404, {"erro": "Rota POST nao encontrada."})


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor REST/SQLite didatico da Amanhecer Labs.")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--porta", type=int, default=8086)
    args = parser.parse_args()
    _init_db()
    srv = ThreadingHTTPServer((args.host, args.porta), AppInterativoHandler)
    print(f"[ok] amanhecer-app-interativo ativo em http://{args.host}:{args.porta}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
