#!/usr/bin/env python3
"""
gerar_artefatos.py — Gera todos os artefatos sintéticos do Lab 01 (Netcat + Quebra de Hashes).

Todas as senhas são fictícias e derivadas da wordlist do próprio laboratório
(labs/comum/wordlist-lab.txt) + regras simples ou PIN curto, para treino offline
e em rede isolada.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import secrets
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

try:
    import crypt  # Python <= 3.12 em sistemas POSIX
except ImportError:
    crypt = None


def _left_rotate(value: int, shift: int) -> int:
    value &= 0xFFFFFFFF
    return ((value << shift) | (value >> (32 - shift))) & 0xFFFFFFFF


def md4_hex(data: bytes) -> str:
    """Implementação pura em Python do RFC 1320 (MD4) para cálculo de hash NTLM."""
    msg = bytearray(data)
    bit_len = (len(msg) * 8) & 0xFFFFFFFFFFFFFFFF
    msg.append(0x80)
    while len(msg) % 64 != 56:
        msg.append(0x00)
    msg.extend(struct.pack("<Q", bit_len))

    a = 0x67452301
    b = 0xEFCDAB89
    c = 0x98BADCFE
    d = 0x10325476

    def f(x: int, y: int, z: int) -> int:
        return (x & y) | ((~x) & z)

    def g(x: int, y: int, z: int) -> int:
        return (x & y) | (x & z) | (y & z)

    def h(x: int, y: int, z: int) -> int:
        return x ^ y ^ z

    r1_shifts = (3, 7, 11, 19)
    r2_order = (0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15)
    r2_shifts = (3, 5, 9, 13)
    r3_order = (0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15)
    r3_shifts = (3, 9, 11, 15)

    for offset in range(0, len(msg), 64):
        x = struct.unpack("<16I", msg[offset : offset + 64])
        aa, bb, cc, dd = a, b, c, d

        # Round 1
        for i in range(16):
            s = r1_shifts[i % 4]
            if i % 4 == 0:
                a = _left_rotate(a + f(b, c, d) + x[i], s)
            elif i % 4 == 1:
                d = _left_rotate(d + f(a, b, c) + x[i], s)
            elif i % 4 == 2:
                c = _left_rotate(c + f(d, a, b) + x[i], s)
            else:
                b = _left_rotate(b + f(c, d, a) + x[i], s)

        # Round 2
        for i, k in enumerate(r2_order):
            s = r2_shifts[i % 4]
            if i % 4 == 0:
                a = _left_rotate(a + g(b, c, d) + x[k] + 0x5A827999, s)
            elif i % 4 == 1:
                d = _left_rotate(d + g(a, b, c) + x[k] + 0x5A827999, s)
            elif i % 4 == 2:
                c = _left_rotate(c + g(d, a, b) + x[k] + 0x5A827999, s)
            else:
                b = _left_rotate(b + g(c, d, a) + x[k] + 0x5A827999, s)

        # Round 3
        for i, k in enumerate(r3_order):
            s = r3_shifts[i % 4]
            if i % 4 == 0:
                a = _left_rotate(a + h(b, c, d) + x[k] + 0x6ED9EBA1, s)
            elif i % 4 == 1:
                d = _left_rotate(d + h(a, b, c) + x[k] + 0x6ED9EBA1, s)
            elif i % 4 == 2:
                c = _left_rotate(c + h(d, a, b) + x[k] + 0x6ED9EBA1, s)
            else:
                b = _left_rotate(b + h(c, d, a) + x[k] + 0x6ED9EBA1, s)

        a = (a + aa) & 0xFFFFFFFF
        b = (b + bb) & 0xFFFFFFFF
        c = (c + cc) & 0xFFFFFFFF
        d = (d + dd) & 0xFFFFFFFF

    return struct.pack("<4I", a, b, c, d).hex()


def ntlm_hex(senha: str) -> str:
    return md4_hex(senha.encode("utf-16le"))


def md5_hex(senha: str) -> str:
    return hashlib.md5(senha.encode("utf-8")).hexdigest()


def sha256_hex(senha: str) -> str:
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


def _b64_crypt_24(b2: int, b1: int, b0: int, n: int) -> str:
    alphabet = "./0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    w = (b2 << 16) | (b1 << 8) | b0
    out = []
    for _ in range(n):
        out.append(alphabet[w & 0x3F])
        w >>= 6
    return "".join(out)


def _sha512_crypt_puro(senha: str, salt: str, rounds: int = 5000) -> str:
    """Implementação pura da especificação sha512crypt ($6$) de Ulrich Drepper."""
    pwd_b = senha.encode("utf-8")
    salt_b = salt[:16].encode("ascii")

    # Passos 1-3: digest B
    b_ctx = hashlib.sha512(pwd_b + salt_b + pwd_b).digest()

    # Passos 4-10: digest A
    a_ctx = hashlib.sha512()
    a_ctx.update(pwd_b)
    a_ctx.update(salt_b)
    pwd_len = len(pwd_b)
    cnt = pwd_len
    while cnt > 64:
        a_ctx.update(b_ctx)
        cnt -= 64
    a_ctx.update(b_ctx[:cnt])

    cnt = pwd_len
    while cnt > 0:
        if cnt & 1:
            a_ctx.update(b_ctx)
        else:
            a_ctx.update(pwd_b)
        cnt >>= 1
    a_dig = a_ctx.digest()

    # Passos 13-15: sequência P
    p_ctx = hashlib.sha512()
    for _ in range(pwd_len):
        p_ctx.update(pwd_b)
    p_dig = p_ctx.digest()
    p_seq = (p_dig * ((pwd_len // 64) + 1))[:pwd_len]

    # Passos 16-18: sequência S
    s_ctx = hashlib.sha512()
    for _ in range(16 + a_dig[0]):
        s_ctx.update(salt_b)
    s_dig = s_ctx.digest()
    salt_len = len(salt_b)
    s_seq = (s_dig * ((salt_len // 64) + 1))[:salt_len]

    # Passo 21: 5000 rodadas padrão
    c_dig = a_dig
    for r in range(rounds):
        c_ctx = hashlib.sha512()
        if r & 1:
            c_ctx.update(p_seq)
        else:
            c_ctx.update(c_dig)
        if r % 3:
            c_ctx.update(s_seq)
        if r % 7:
            c_ctx.update(p_seq)
        if r & 1:
            c_ctx.update(c_dig)
        else:
            c_ctx.update(p_seq)
        c_dig = c_ctx.digest()

    # Passo 22: permutação final e codificação base64 própria do crypt
    perm = [
        (0, 21, 42, 4),
        (22, 43, 1, 4),
        (44, 2, 23, 4),
        (3, 24, 45, 4),
        (25, 46, 4, 4),
        (47, 5, 26, 4),
        (6, 27, 48, 4),
        (28, 49, 7, 4),
        (50, 8, 29, 4),
        (9, 30, 51, 4),
        (31, 52, 10, 4),
        (53, 11, 32, 4),
        (12, 33, 54, 4),
        (34, 55, 13, 4),
        (56, 14, 35, 4),
        (15, 36, 57, 4),
        (37, 58, 16, 4),
        (59, 17, 38, 4),
        (18, 39, 60, 4),
        (40, 61, 19, 4),
        (62, 20, 41, 4),
        (0, 0, 63, 2),
    ]
    encoded = "".join(_b64_crypt_24(c_dig[i2], c_dig[i1], c_dig[i0], n) for i2, i1, i0, n in perm)
    return f"$6${salt_b.decode('ascii')}${encoded}"


def sha512crypt(senha: str) -> str:
    """Gera hash sha512crypt ($6$) via openssl, crypt ou implementação pura."""
    salt = secrets.token_hex(4)
    openssl_bin = shutil.which("openssl")
    if openssl_bin:
        try:
            proc = subprocess.run(
                [openssl_bin, "passwd", "-6", "-salt", salt, senha],
                check=True,
                capture_output=True,
                text=True,
            )
            out = proc.stdout.strip()
            if out.startswith("$6$"):
                return out
        except (subprocess.SubprocessError, OSError):
            pass

    if crypt is not None:
        try:
            out = crypt.crypt(senha, f"$6${salt}$")
            if out and out.startswith("$6$"):
                return out
        except OSError:
            pass

    return _sha512_crypt_puro(senha, salt)


def gerar_tudo(saida_dir: str | Path) -> Path:
    """Gera todos os arquivos do Lab 01 na pasta especificada e retorna o Path."""
    base = Path(saida_dir).resolve()
    backup_dir = base / "backup"
    console_dir = base / "console"
    backup_dir.mkdir(parents=True, exist_ok=True)
    console_dir.mkdir(parents=True, exist_ok=True)

    # 1) Notas operacionais (expostas via HTTP na porta 8080/tcp)
    notas = (
        "=== NOTAS OPERACIONAIS — LAB SECMON ===\n"
        "1. Os backups de auditoria temporarios estao em /backup/.\n"
        "   - /backup/hashes-md5.txt    (contas operador e backup)\n"
        "   - /backup/pin-md5.txt       (PIN numerico de 4 digitos do cofre)\n"
        "   - /backup/hashes-sha256.txt (contas auditor e suporte)\n"
        "2. O cofre da rede escuta na porta 9001/tcp e exige o PIN de 4 digitos.\n"
        "   Apos validar o PIN, transfira o arquivo cofre-rede.zip pela porta 9002/tcp.\n"
        "3. O servico de diagnostico UDP escuta na porta 9090/udp (comandos: PING, STATUS, HASH).\n"
        "4. O console de auditoria escuta na porta 4444/tcp (usuario obtido dentro do cofre).\n"
    )
    (base / "notas.txt").write_text(notas, encoding="utf-8", newline="\n")

    # 1b) Relatorio de auditoria de rede (Capstone da Trilha Red 01 — LAB 237)
    import base64

    evidencia_b64 = base64.b64encode(b"FLAG{red01_boss_http_237}").decode("ascii")
    fechamento_hex = b"FLAG{red01_boss_fundamentos_237}".hex()
    auditoria_rede = (
        "=== AUDITORIA DE REDE & HARDENING — CAPSTONE RED 01 (LAB 237) ===\n"
        "CHECKPOINT_BANNER: FLAG{red01_boss_banner_237}\n"
        "SERVICOS_OBSERVADOS: 2121/tcp, 8080/tcp, 9001/tcp, 9002/tcp, 4444/tcp, 9090/udp\n"
        f"EVIDENCIA_B64: {evidencia_b64}\n"
        f"FECHAMENTO_HEX: {fechamento_hex}\n"
        "MITIGACAO: Desativar banners verbosos, restringir portas administrativas por firewall\n"
        "           e substituir hashes rapidos sem sal por Argon2id/scrypt.\n"
    )
    (base / "auditoria-rede.txt").write_text(auditoria_rede, encoding="utf-8", newline="\n")

    # 2) Hashes MD5 (direto da wordlist + regra de mangling)
    hashes_md5 = (
        f"operador:{md5_hex('superman')}\n"
        f"backup:{md5_hex('Dragon!')}\n"
    )
    (backup_dir / "hashes-md5.txt").write_text(hashes_md5, encoding="utf-8", newline="\n")

    # 3) PIN MD5 de 4 digitos (7392)
    (backup_dir / "pin-md5.txt").write_text(f"{md5_hex('7392')}\n", encoding="utf-8", newline="\n")

    # 4) Hashes SHA-256
    hashes_sha256 = (
        f"auditor:{sha256_hex('shadow')}\n"
        f"suporte:{sha256_hex('amizade')}\n"
    )
    (backup_dir / "hashes-sha256.txt").write_text(hashes_sha256, encoding="utf-8", newline="\n")

    # 5) Hash NTLM para o servico UDP (9090/udp)
    (base / "ntlm-udp.txt").write_text(
        f"ntlm_operador:{ntlm_hex('freedom')}\n",
        encoding="utf-8",
        newline="\n",
    )

    # 6) Conteudo do cofre ZIP protegido (senha: sunshine)
    flag_cofre = "FLAG{zip2john_cofre_sunshine}\n"
    passwd_alvo = "cofre_admin:x:1050:1050:Admin do Cofre:/home/cofre_admin:/bin/bash\n"
    shadow_alvo = f"cofre_admin:{sha512crypt('ninja')}:19800:0:99999:7:::\n"

    zip_path = base / "cofre-rede.zip"
    zip_bin = shutil.which("zip")
    if zip_bin:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            (tmp / "flag-cofre.txt").write_text(flag_cofre, encoding="utf-8", newline="\n")
            (tmp / "passwd-alvo.txt").write_text(passwd_alvo, encoding="utf-8", newline="\n")
            (tmp / "shadow-alvo.txt").write_text(shadow_alvo, encoding="utf-8", newline="\n")
            if zip_path.exists():
                zip_path.unlink()
            subprocess.run(
                [
                    zip_bin,
                    "-q",
                    "-P",
                    "sunshine",
                    str(zip_path),
                    "flag-cofre.txt",
                    "passwd-alvo.txt",
                    "shadow-alvo.txt",
                ],
                cwd=str(tmp),
                check=True,
            )
    else:
        print(
            "[aviso] Utilitario 'zip' nao encontrado no PATH; "
            "gravando fallback texto 'cofre-rede-sem-zip.txt'."
        )
        fallback = (
            "[AVISO] Utilitario 'zip' ausente no host standalone; "
            "use Docker ou instale 'zip' para o desafio zip2john.\n\n"
            f"--- flag-cofre.txt ---\n{flag_cofre}\n"
            f"--- passwd-alvo.txt ---\n{passwd_alvo}\n"
            f"--- shadow-alvo.txt ---\n{shadow_alvo}\n"
        )
        (base / "cofre-rede-sem-zip.txt").write_text(fallback, encoding="utf-8", newline="\n")

    # 7) Arquivos simulados do console de auditoria (4444/tcp)
    relatorio = (
        "RELATORIO INTERNO DE AUDITORIA — LAB 01\n"
        "=======================================\n"
        "- Servico 2121/tcp vazou banners detalhados sem autenticacao.\n"
        "- Servico 8080/tcp expoe hashes MD5/SHA256 sem sal em /backup/.\n"
        "- Porta 9002/tcp entrega arquivo ZIP protegido apenas por senha fraca de dicionario.\n"
        "- Servico 9090/udp responde hash NTLM legado sem autenticacao de origem.\n"
        "- Proximo passo: confirme a entrega usando o comando 'enviar <seu_ip> <porta> <senha_ntlm>'\n"
        "  com um listener Netcat ativo (nc -lvnp <porta> > entrega-final.txt).\n"
    )
    defesa = (
        "BOAS PRATICAS DE DEFESA (HARDENING)\n"
        "===================================\n"
        "1. Nao exponha backups de hashes nem banners com versoes/rotas internas.\n"
        "2. Substitua MD5, SHA-256 cru e NTLM por KDFs lentos com sal (Argon2id, bcrypt, yescrypt).\n"
        "3. Use senhas longas e unicas (frases-senha) em arquivos ZIP/SSH; nunca palavras de dicionario.\n"
        "4. Restrinja portas de administracao por firewall e exija TLS/autenticacao forte (chaves SSH).\n"
        "5. Monitore conexoes repetidas e transferencias de saida inesperadas (egress filtering).\n"
    )
    (console_dir / "relatorio-final.txt").write_text(relatorio, encoding="utf-8", newline="\n")
    (console_dir / "README-defesa.txt").write_text(defesa, encoding="utf-8", newline="\n")

    return base


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Gera os artefatos sinteticos do Lab 01 (Netcat + Quebra de Hashes)."
    )
    default_out = Path(__file__).resolve().parent.parent / "dados"
    parser.add_argument(
        "--saida",
        default=str(default_out),
        help=f"Diretorio de saida dos artefatos (padrao: {default_out})",
    )
    args = parser.parse_args()
    destino = gerar_tudo(args.saida)
    print(f"[ok] Artefatos do Lab 01 gerados em: {destino}")


if __name__ == "__main__":
    main()
