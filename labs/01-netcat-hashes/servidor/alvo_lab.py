#!/usr/bin/env python3
"""
alvo_lab.py — Servidor multisserviço do Lab 01 (Netcat + Quebra de Hashes).

Executa 6 listeners simultâneos em Python puro (biblioteca padrão), sem executar
comandos de shell:
  - 2121/tcp : Banner grabbing e descoberta de serviços
  - 8080/tcp : Servidor HTTP mínimo tolerante a Netcat manual (hashes MD5/SHA256/PIN)
  - 9001/tcp : Portão de autenticação por PIN de 4 dígitos
  - 9002/tcp : Transferência binária pura do arquivo cofre-rede.zip
  - 9090/udp : Diagnóstico UDP e exposição de hash NTLM legado
  - 4444/tcp : Console simulado de auditoria + envio reverso para listener Netcat
"""

from __future__ import annotations

import argparse
import ipaddress
import signal
import socket
import sys
import threading
import time
from pathlib import Path

SERVIDOR_DIR = Path(__file__).resolve().parent
if str(SERVIDOR_DIR) not in sys.path:
    sys.path.insert(0, str(SERVIDOR_DIR))

from gerar_artefatos import gerar_tudo  # noqa: E402


LOG_LOCK = threading.Lock()


def log(msg: str) -> None:
    ts = time.strftime("%H:%M:%S")
    with LOG_LOCK:
        print(f"[{ts}] {msg}", flush=True)


def recv_line(conn: socket.socket, max_bytes: int = 1024) -> str | None:
    """Lê uma linha terminada em \\n (ou \\r\\n) sem usar shell."""
    buf = bytearray()
    while len(buf) < max_bytes:
        try:
            chunk = conn.recv(1)
        except OSError:
            return None
        if not chunk:
            if not buf:
                return None
            break
        if chunk == b"\n":
            break
        if chunk != b"\r":
            buf.extend(chunk)
    return buf.decode("utf-8", errors="replace").strip()


def send_text(conn: socket.socket, text: str) -> None:
    conn.sendall(text.encode("utf-8"))


# ---------------------------------------------------------------------------
# 1) 2121/TCP — Banner Grabbing & Descoberta
# ---------------------------------------------------------------------------
def handle_banner(conn: socket.socket, addr: tuple[str, int]) -> None:
    log(f"[2121/tcp] Conexao de {addr[0]}:{addr[1]}")
    try:
        conn.settimeout(60.0)
        banner = (
            "220 LAB-SECMON 1.0 (Servidor de Treino Netcat + Hashes)\n"
            "[INFO] Servicos ativos neste alvo: 2121/tcp, 8080/tcp, 9001/tcp, 9002/tcp, 4444/tcp, 9090/udp\n"
            "[DICA] Inspecione o HTTP na porta 8080 via nc: printf 'GET / HTTP/1.1\\r\\nHost: alvo\\r\\n\\r\\n' | nc <IP> 8080\n"
            "[DICA] Conta operacional identificada nos logs: operador\n"
            "Digite HELP, INFO ou QUIT:\n"
        )
        send_text(conn, banner)
        while True:
            line = recv_line(conn)
            if line is None:
                break
            cmd = line.upper()
            if cmd == "HELP":
                send_text(conn, "Comandos: HELP | INFO | QUIT\n")
            elif cmd == "INFO":
                send_text(
                    conn,
                    "Alvo isolado Lab 01. Comece enumerando http://<IP>:8080/ e 9090/udp.\n",
                )
            elif cmd in ("QUIT", "EXIT"):
                send_text(conn, "221 Encerrando conexao.\n")
                break
            else:
                send_text(conn, "500 Comando desconhecido. Use HELP, INFO ou QUIT.\n")
    except OSError:
        pass
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 2) 8080/TCP — Servidor HTTP mínimo tolerante a Netcat interativo
# ---------------------------------------------------------------------------
def _http_response(status: str, body: str) -> bytes:
    body_bytes = body.encode("utf-8")
    headers = (
        f"HTTP/1.1 {status}\r\n"
        "Server: LabSecMon-HTTP/1.0\r\n"
        "Content-Type: text/plain; charset=utf-8\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    return headers.encode("ascii") + body_bytes


def handle_http(conn: socket.socket, addr: tuple[str, int], dados_dir: Path) -> None:
    log(f"[8080/tcp] Requisicao HTTP de {addr[0]}:{addr[1]}")
    try:
        conn.settimeout(30.0)
        raw = bytearray()
        while len(raw) < 8192:
            chunk = conn.recv(1024)
            if not chunk:
                break
            raw.extend(chunk)
            if b"\r\n\r\n" in raw or b"\n\n" in raw:
                break
        if not raw:
            return

        first_line = raw.decode("utf-8", errors="replace").splitlines()[0]
        parts = first_line.split()
        if len(parts) < 2:
            conn.sendall(_http_response("400 Bad Request", "Requisicao HTTP invalida.\n"))
            return

        method, path = parts[0].upper(), parts[1].split("?", 1)[0]
        if method not in ("GET", "HEAD"):
            conn.sendall(_http_response("405 Method Not Allowed", "Apenas GET/HEAD suportados.\n"))
            return

        routes: dict[str, Path] = {
            "/notas.txt": dados_dir / "notas.txt",
            "/auditoria-rede.txt": dados_dir / "auditoria-rede.txt",
            "/backup/hashes-md5.txt": dados_dir / "backup" / "hashes-md5.txt",
            "/backup/pin-md5.txt": dados_dir / "backup" / "pin-md5.txt",
            "/backup/hashes-sha256.txt": dados_dir / "backup" / "hashes-sha256.txt",
        }

        if path in ("/", "/index.txt"):
            index_body = (
                "=== INDICE DE ARQUIVOS — 8080/tcp ===\n"
                "/notas.txt\n"
                "/auditoria-rede.txt\n"
                "/backup/hashes-md5.txt\n"
                "/backup/pin-md5.txt\n"
                "/backup/hashes-sha256.txt\n"
            )
            resp = _http_response("200 OK", "" if method == "HEAD" else index_body)
        elif path in routes and routes[path].is_file():
            content = routes[path].read_text(encoding="utf-8")
            resp = _http_response("200 OK", "" if method == "HEAD" else content)
        else:
            resp = _http_response("404 Not Found", "404 - Recurso nao encontrado.\n")

        conn.sendall(resp)
    except OSError:
        pass
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 3) 9001/TCP — Portão de PIN de 4 dígitos
# ---------------------------------------------------------------------------
def handle_pin(conn: socket.socket, addr: tuple[str, int]) -> None:
    log(f"[9001/tcp] Tentativa no portao de PIN por {addr[0]}:{addr[1]}")
    try:
        conn.settimeout(60.0)
        send_text(
            conn,
            "=== COFRE DA REDE (9001/tcp) ===\n"
            "Informe o PIN de 4 digitos (ou QUIT):\n"
            "PIN: ",
        )
        for tentativa in range(1, 6):
            line = recv_line(conn)
            if line is None or line.upper() in ("QUIT", "EXIT"):
                break
            if line == "7392":
                log(f"[9001/tcp] PIN valido informado por {addr[0]}:{addr[1]}")
                send_text(
                    conn,
                    "[OK] PIN aceito!\n"
                    "FLAG{nc_stage2_pin_7392}\n"
                    "Proximo passo: baixe o cofre protegido na porta 9002/tcp via Netcat:\n"
                    "  nc -w 3 <IP_ALVO> 9002 > cofre-rede.zip\n"
                    "Depois extraia o hash com zip2john e quebre a senha com o John.\n",
                )
                return
            log(f"[9001/tcp] PIN invalido ({tentativa}/5) de {addr[0]}:{addr[1]}")
            if tentativa < 5:
                send_text(conn, "[ERRO] PIN invalido.\nPIN: ")
            else:
                send_text(conn, "[ERRO] Limite de tentativas atingido.\n")
    except OSError:
        pass
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 4) 9002/TCP — Transferência binária pura do ZIP (sem banner)
# ---------------------------------------------------------------------------
def handle_zip_transfer(conn: socket.socket, addr: tuple[str, int], dados_dir: Path) -> None:
    log(f"[9002/tcp] Transferencia do cofre iniciada para {addr[0]}:{addr[1]}")
    try:
        conn.settimeout(30.0)
        zip_file = dados_dir / "cofre-rede.zip"
        fallback_file = dados_dir / "cofre-rede-sem-zip.txt"
        if zip_file.is_file():
            conn.sendall(zip_file.read_bytes())
        elif fallback_file.is_file():
            conn.sendall(fallback_file.read_bytes())
        else:
            send_text(conn, "Erro: cofre nao encontrado no servidor.\n")
    except OSError:
        pass
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 5) 9090/UDP — Diagnóstico UDP + Hash NTLM legado
# ---------------------------------------------------------------------------
def serve_udp(
    host: str,
    port: int,
    dados_dir: Path,
    stop_event: threading.Event,
) -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((host, port))
    sock.settimeout(1.0)
    log(f"[*] Listener UDP ativo em {host}:{port}")

    ntlm_path = dados_dir / "ntlm-udp.txt"
    try:
        while not stop_event.is_set():
            try:
                data, addr = sock.recvfrom(4096)
            except socket.timeout:
                continue
            except OSError:
                break

            cmd = data.decode("utf-8", errors="replace").strip().upper()
            log(f"[9090/udp] Datagrama '{cmd}' de {addr[0]}:{addr[1]}")

            if cmd == "PING":
                reply = "PONG (9090/udp ativo)\n"
            elif cmd == "STATUS":
                reply = (
                    "STATUS: OK | Portas TCP: 2121, 8080, 9001, 9002, 4444 | "
                    "Envie HASH para diagnostico legado.\n"
                )
            elif cmd == "HASH":
                ntlm_line = ntlm_path.read_text(encoding="utf-8").strip()
                reply = (
                    f"{ntlm_line}\n"
                    "DICA: Hash NTLM (John: --format=nt | Hashcat: -m 1000). "
                    "Use a senha quebrada no console (4444/tcp): enviar <seu_ip> <porta> <senha_ntlm>\n"
                )
            else:
                reply = "Comandos UDP aceitos: PING | STATUS | HASH\n"

            try:
                sock.sendto(reply.encode("utf-8"), addr)
            except OSError:
                pass
    finally:
        sock.close()


# ---------------------------------------------------------------------------
# 6) 4444/TCP — Console simulado de auditoria + callback Netcat listener
# ---------------------------------------------------------------------------
def _enviar_para_listener(ip_str: str, port_str: str, senha_ntlm: str) -> str:
    if senha_ntlm != "freedom":
        return "[ERRO] Senha NTLM incorreta. Quebre o hash da porta 9090/udp primeiro.\n"

    try:
        addr = ipaddress.ip_address(ip_str)
    except ValueError:
        return "[ERRO] Endereco IP invalido.\n"

    if not (addr.is_private or addr.is_loopback):
        return (
            "[BLOQUEADO] Por seguranca do lab, o callback 'enviar' aceita apenas "
            "IPs privados (RFC1918) ou loopback (127.0.0.1).\n"
        )

    try:
        porta = int(port_str)
    except ValueError:
        return "[ERRO] Porta invalida.\n"

    if not (1 <= porta <= 65535):
        return "[ERRO] Porta fora do intervalo 1-65535.\n"

    payload = (
        "=== ENTREGA FINAL DO LAB 01 ===\n"
        "Status: AUDITORIA CONCLUIDA VIA NETCAT LISTENER\n"
        "FLAG{lab01_netcat_hashes_completo}\n\n"
        "Resumo defensivo:\n"
        "1. Evite MD5/SHA256/NTLM sem sal; adote Argon2id, bcrypt ou yescrypt.\n"
        "2. Nao exponha backups de hashes em HTTP nem banners verbosos.\n"
        "3. Proteja arquivos ZIP/SSH com frases-senha fortes.\n"
        "4. Restrinja portas administrativas e monitore conexoes de saida.\n"
    )

    try:
        with socket.create_connection((str(addr), porta), timeout=5.0) as cb:
            cb.sendall(payload.encode("utf-8"))
        return f"[OK] Relatorio e flag final enviados para {addr}:{porta}.\n"
    except OSError as exc:
        return (
            f"[ERRO] Nao foi possivel conectar em {addr}:{porta} ({exc}). "
            "Verifique se o listener 'nc -lvnp <porta>' esta rodando e acessivel.\n"
        )


def handle_console(conn: socket.socket, addr: tuple[str, int], dados_dir: Path) -> None:
    log(f"[4444/tcp] Conexao no console de auditoria por {addr[0]}:{addr[1]}")
    console_files = {
        "relatorio-final.txt": dados_dir / "console" / "relatorio-final.txt",
        "README-defesa.txt": dados_dir / "console" / "README-defesa.txt",
    }

    try:
        conn.settimeout(120.0)
        send_text(conn, "=== CONSOLE DE AUDITORIA (4444/tcp) ===\n")

        autenticado = False
        for tentativa in range(1, 4):
            send_text(conn, "Usuario: ")
            usuario = recv_line(conn)
            if usuario is None:
                return
            send_text(conn, "Senha: ")
            senha = recv_line(conn)
            if senha is None:
                return
            if usuario == "cofre_admin" and senha == "ninja":
                autenticado = True
                break
            log(f"[4444/tcp] Falha de login ({tentativa}/3) de {addr[0]}:{addr[1]}")
            send_text(conn, "[ERRO] Credenciais invalidas.\n")

        if not autenticado:
            send_text(conn, "Encerrando sessao.\n")
            return

        log(f"[4444/tcp] Login bem-sucedido de cofre_admin ({addr[0]}:{addr[1]})")
        send_text(
            conn,
            "[OK] Autenticado como cofre_admin!\n"
            "FLAG{shadow_console_ninja}\n"
            "Digite 'help' para listar os comandos simulados.\n",
        )

        while True:
            send_text(conn, "auditoria@alvo-rede:~$ ")
            line = recv_line(conn)
            if line is None:
                break
            if not line:
                continue

            parts = line.split()
            cmd = parts[0].lower()

            if cmd == "help":
                send_text(
                    conn,
                    "Comandos disponiveis:\n"
                    "  help                                 Mostra esta ajuda\n"
                    "  whoami                               Mostra o usuario atual\n"
                    "  ls                                   Lista arquivos do diretorio\n"
                    "  cat <arquivo>                        Le um arquivo permitido\n"
                    "  enviar <ip> <porta> <senha_ntlm>     Envia o relatorio final ao seu listener nc\n"
                    "  exit | quit                          Encerra a sessao\n",
                )
            elif cmd == "whoami":
                send_text(conn, "cofre_admin (console simulado de auditoria - sem shell do SO)\n")
            elif cmd == "ls":
                send_text(conn, "relatorio-final.txt\nREADME-defesa.txt\n")
            elif cmd == "cat":
                if len(parts) != 2:
                    send_text(conn, "Uso: cat <arquivo>\n")
                elif parts[1] in console_files and console_files[parts[1]].is_file():
                    send_text(conn, console_files[parts[1]].read_text(encoding="utf-8"))
                else:
                    send_text(conn, "Arquivo nao encontrado. Use 'ls' para listar.\n")
            elif cmd == "enviar":
                if len(parts) != 4:
                    send_text(conn, "Uso: enviar <seu_ip> <porta> <senha_ntlm>\n")
                else:
                    resultado = _enviar_para_listener(parts[1], parts[2], parts[3])
                    log(f"[4444/tcp] Callback para {parts[1]}:{parts[2]} -> {resultado.strip()}")
                    send_text(conn, resultado)
            elif cmd in ("exit", "quit"):
                send_text(conn, "Sessao encerrada.\n")
                break
            else:
                send_text(conn, f"Comando nao reconhecido: '{cmd}'. Digite 'help'.\n")
    except OSError:
        pass
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Infraestrutura de servidor TCP genérica
# ---------------------------------------------------------------------------
def serve_tcp(
    host: str,
    port: int,
    handler,
    stop_event: threading.Event,
    *handler_args,
) -> None:
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, port))
    srv.listen(32)
    srv.settimeout(1.0)
    log(f"[*] Listener TCP ativo em {host}:{port}")

    try:
        while not stop_event.is_set():
            try:
                conn, addr = srv.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            t = threading.Thread(
                target=handler,
                args=(conn, addr, *handler_args),
                daemon=True,
            )
            t.start()
    finally:
        srv.close()


def main() -> None:
    default_dados = SERVIDOR_DIR.parent / "dados"
    parser = argparse.ArgumentParser(
        description="Servidor multisserviço do Lab 01 (Netcat + Quebra de Hashes)."
    )
    parser.add_argument("--host", default="0.0.0.0", help="IP de bind (padrao: 0.0.0.0)")
    parser.add_argument("--dados", default=str(default_dados), help="Diretorio dos artefatos")
    parser.add_argument("--porta-banner", type=int, default=2121)
    parser.add_argument("--porta-http", type=int, default=8080)
    parser.add_argument("--porta-pin", type=int, default=9001)
    parser.add_argument("--porta-zip", type=int, default=9002)
    parser.add_argument("--porta-console", type=int, default=4444)
    parser.add_argument("--porta-udp", type=int, default=9090)
    args = parser.parse_args()

    dados_dir = gerar_tudo(args.dados)
    log(f"[*] Artefatos prontos em: {dados_dir}")

    stop_event = threading.Event()

    def _request_stop(signum, _frame) -> None:
        log(f"[*] Sinal {signum} recebido; encerrando listeners...")
        stop_event.set()

    signal.signal(signal.SIGINT, _request_stop)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _request_stop)

    threads = [
        threading.Thread(
            target=serve_tcp,
            args=(args.host, args.porta_banner, handle_banner, stop_event),
            daemon=True,
        ),
        threading.Thread(
            target=serve_tcp,
            args=(args.host, args.porta_http, handle_http, stop_event, dados_dir),
            daemon=True,
        ),
        threading.Thread(
            target=serve_tcp,
            args=(args.host, args.porta_pin, handle_pin, stop_event),
            daemon=True,
        ),
        threading.Thread(
            target=serve_tcp,
            args=(args.host, args.porta_zip, handle_zip_transfer, stop_event, dados_dir),
            daemon=True,
        ),
        threading.Thread(
            target=serve_tcp,
            args=(args.host, args.porta_console, handle_console, stop_event, dados_dir),
            daemon=True,
        ),
        threading.Thread(
            target=serve_udp,
            args=(args.host, args.porta_udp, dados_dir, stop_event),
            daemon=True,
        ),
    ]

    for t in threads:
        t.start()

    log("[*] Lab 01 pronto! Pressione Ctrl+C para parar.")
    try:
        while not stop_event.is_set():
            stop_event.wait(0.5)
    except KeyboardInterrupt:
        stop_event.set()

    for t in threads:
        t.join(timeout=2.0)
    log("[*] Servidor encerrado.")


if __name__ == "__main__":
    main()
