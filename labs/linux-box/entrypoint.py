"""
entrypoint.py — Inicializa os artefatos defensivos, inicia o servidor HTTP de manifesto (8088)
e sobe o OpenSSH (porta 2222) no container amanhecer-linux-box.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from linux_box_fixtures import HTTP_MANIFEST_FLAG, materializar_fixtures

HTTP_PORT = int(os.getenv("LINUX_BOX_HTTP_PORT", "8088"))


class AuditManifestHandler(BaseHTTPRequestHandler):
    server_version = "Amanhecer-LinuxBox-Audit/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        return

    def _send_json(self, code: int, data: dict[str, Any]) -> None:
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0].rstrip("/") or "/"
        if path in ("/", "/health"):
            self._send_json(
                200,
                {
                    "servico": "Amanhecer Linux Hardening & Forensics Box",
                    "status": "online",
                    "ssh_porta": 2222,
                    "ssh_usuario": "analista",
                    "diretorios_auditoria": ["/opt/auditoria", "/var/log/amanhecer"],
                },
            )
            return
        if path == "/auditoria/servicos":
            self._send_json(
                200,
                {
                    "host": "amanhecer-linux-box",
                    "servicos_ativos": [
                        {"nome": "sshd", "porta": 2222, "bind": "0.0.0.0", "politica": "PermitRootLogin=no"},
                        {"nome": "audit-manifest-http", "porta": HTTP_PORT, "bind": "0.0.0.0", "politica": "read-only"},
                    ],
                    "marcador_auditoria": HTTP_MANIFEST_FLAG,
                },
            )
            return
        self._send_json(404, {"erro": "Rota não encontrada no manifesto Linux Box."})


def _rodar_http() -> None:
    srv = ThreadingHTTPServer(("0.0.0.0", HTTP_PORT), AuditManifestHandler)
    print(f"[amanhecer-linux-box] Manifesto HTTP na porta {HTTP_PORT}...", flush=True)
    srv.serve_forever()


def main() -> None:
    materializar_fixtures()
    # Garante permissões somente leitura para o usuário analista em /opt/auditoria e /var/log/amanhecer
    subprocess.run(["chmod", "-R", "a+rX,go-w", "/opt/auditoria", "/var/log/amanhecer"], check=False)
    print("[amanhecer-linux-box] Iniciando OpenSSH na porta 2222 (usuário: analista)...", flush=True)
    sshd_proc = subprocess.Popen(["/usr/sbin/sshd", "-D", "-e"])

    def _encerrar(_signum: int, _frame: Any) -> None:
        sshd_proc.terminate()
        sys.exit(0)

    signal.signal(signal.SIGTERM, _encerrar)
    signal.signal(signal.SIGINT, _encerrar)
    _rodar_http()


if __name__ == "__main__":
    main()
