#!/usr/bin/env python3
"""
validar_lab.py — Teste automatizado ponta a ponta do Lab 01 (Netcat + Hashes).

Uso:
  python3 testes/validar_lab.py --host 127.0.0.1 --callback-ip 127.0.0.1
  python3 testes/validar_lab.py --host 172.28.0.20 --callback-ip 172.28.0.10
"""

from __future__ import annotations

import argparse
import socket
import sys
import threading
from pathlib import Path

SERVIDOR_DIR = Path(__file__).resolve().parent.parent / "servidor"
if str(SERVIDOR_DIR) not in sys.path:
    sys.path.insert(0, str(SERVIDOR_DIR))

from gerar_artefatos import md5_hex, ntlm_hex, sha256_hex  # noqa: E402


def http_get_raw(host: str, port: int, path: str) -> str:
    with socket.create_connection((host, port), timeout=5.0) as sock:
        req = f"GET {path} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n"
        sock.sendall(req.encode("ascii"))
        chunks = []
        while True:
            data = sock.recv(4096)
            if not data:
                break
            chunks.append(data)
    resp = b"".join(chunks).decode("utf-8", errors="replace")
    assert "200 OK" in resp.splitlines()[0], f"HTTP {path} retornou: {resp.splitlines()[0]}"
    return resp.split("\r\n\r\n", 1)[1]


def recv_until(sock: socket.socket, marker: bytes, timeout: float = 5.0) -> bytes:
    sock.settimeout(timeout)
    buf = bytearray()
    while marker not in buf:
        chunk = sock.recv(1024)
        if not chunk:
            break
        buf.extend(chunk)
    return bytes(buf)


def validar(host: str, callback_ip: str) -> None:
    # 1) 2121/TCP Banner
    with socket.create_connection((host, 2121), timeout=5.0) as s:
        banner = recv_until(s, b"QUIT:")
        text = banner.decode("utf-8", errors="replace")
        assert "LAB-SECMON 1.0" in text, f"Banner inesperado: {text}"
        s.sendall(b"QUIT\n")
    print("[OK] 1/6 — Banner grabbing (2121/tcp)")

    # 2) 8080/TCP HTTP + Hashes
    indice = http_get_raw(host, 8080, "/")
    assert "/backup/hashes-md5.txt" in indice
    notas = http_get_raw(host, 8080, "/notas.txt")
    assert "9001/tcp" in notas

    md5_body = http_get_raw(host, 8080, "/backup/hashes-md5.txt")
    assert f"operador:{md5_hex('superman')}" in md5_body
    assert f"backup:{md5_hex('Dragon!')}" in md5_body

    pin_body = http_get_raw(host, 8080, "/backup/pin-md5.txt").strip()
    assert pin_body == md5_hex("7392")

    sha_body = http_get_raw(host, 8080, "/backup/hashes-sha256.txt")
    assert f"auditor:{sha256_hex('shadow')}" in sha_body
    assert f"suporte:{sha256_hex('amizade')}" in sha_body
    print("[OK] 2/6 — HTTP manual e hashes MD5/SHA-256/PIN (8080/tcp)")

    # 3) 9001/TCP PIN Gate
    with socket.create_connection((host, 9001), timeout=5.0) as s:
        recv_until(s, b"PIN: ")
        s.sendall(b"7392\n")
        resp = recv_until(s, b"John.\n").decode("utf-8", errors="replace")
        assert "FLAG{nc_stage2_pin_7392}" in resp, f"Flag PIN ausente: {resp}"
    print("[OK] 3/6 — Portao de PIN (9001/tcp)")

    # 4) 9002/TCP Transferencia ZIP
    with socket.create_connection((host, 9002), timeout=5.0) as s:
        chunks = []
        while True:
            data = s.recv(4096)
            if not data:
                break
            chunks.append(data)
        payload = b"".join(chunks)
        assert payload.startswith(b"PK\x03\x04") or b"zip" in payload.lower(), (
            "Transferencia 9002/tcp nao retornou ZIP valido nem fallback esperado"
        )
    print("[OK] 4/6 — Transferencia binaria cofre-rede.zip (9002/tcp)")

    # 5) 9090/UDP Diagnostico & NTLM
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as u:
        u.settimeout(5.0)
        u.sendto(b"PING\n", (host, 9090))
        pong, _ = u.recvfrom(4096)
        assert b"PONG" in pong

        u.sendto(b"HASH\n", (host, 9090))
        hash_resp, _ = u.recvfrom(4096)
        assert f"ntlm_operador:{ntlm_hex('freedom')}".encode("ascii") in hash_resp
    print("[OK] 5/6 — Servico UDP e hash NTLM (9090/udp)")

    # 6) 4444/TCP Console + Callback Netcat Listener
    received: list[bytes] = []
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind(("0.0.0.0", 0))
    listener.listen(1)
    listener.settimeout(10.0)
    cb_port = listener.getsockname()[1]

    def _accept_cb() -> None:
        try:
            conn, _ = listener.accept()
            with conn:
                while True:
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    received.append(chunk)
        finally:
            listener.close()

    t = threading.Thread(target=_accept_cb, daemon=True)
    t.start()

    with socket.create_connection((host, 4444), timeout=5.0) as s:
        recv_until(s, b"Usuario: ")
        s.sendall(b"cofre_admin\n")
        recv_until(s, b"Senha: ")
        s.sendall(b"ninja\n")
        welcome = recv_until(s, b"~$ ").decode("utf-8", errors="replace")
        assert "FLAG{shadow_console_ninja}" in welcome

        s.sendall(b"cat README-defesa.txt\n")
        defesa = recv_until(s, b"~$ ").decode("utf-8", errors="replace")
        assert "Argon2id" in defesa

        cmd = f"enviar {callback_ip} {cb_port} freedom\n".encode("ascii")
        s.sendall(cmd)
        envio_resp = recv_until(s, b"~$ ").decode("utf-8", errors="replace")
        assert "[OK]" in envio_resp, f"Falha no comando enviar: {envio_resp}"
        s.sendall(b"exit\n")

    t.join(timeout=5.0)
    cb_text = b"".join(received).decode("utf-8", errors="replace")
    assert "FLAG{lab01_netcat_hashes_completo}" in cb_text, (
        f"Flag final nao recebida no listener callback: {cb_text}"
    )
    print("[OK] 6/6 — Console de auditoria e callback Netcat (4444/tcp)")
    print("\n[SUCESSO] Todos os 6 estagios do Lab 01 passaram na validacao.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Valida todos os servicos do Lab 01.")
    parser.add_argument("--host", default="127.0.0.1", help="IP do alvo (padrao: 127.0.0.1)")
    parser.add_argument(
        "--callback-ip",
        default="127.0.0.1",
        help="IP que o alvo deve alcancar para o callback TCP (padrao: 127.0.0.1)",
    )
    args = parser.parse_args()
    validar(args.host, args.callback_ip)


if __name__ == "__main__":
    main()
