"""
gerador_artefatos_web.py — Gerador puro em stdlib Python de artefatos binários reais e válidos
para análise defensiva (PCAP, PNG com metadados tEXt, ZIP com SHA256SUMS e amostra ELF64 sintética).

Todos os arquivos são construídos em memória, 100% read-only, seguros e verificáveis
com ferramentas padrão de linha de comando (tshark, wireshark, exiftool, strings, file, readelf, unzip, sha256sum).
"""

from __future__ import annotations

import hashlib
import io
import socket
import struct
import zipfile
import zlib


def _checksum_ipv4_tcp(dados: bytes) -> int:
    """Calcula checksum de complemento de 1 (16 bits) usado em cabeçalhos IPv4 e TCP."""
    if len(dados) % 2 == 1:
        dados += b"\x00"
    total = 0
    for i in range(0, len(dados), 2):
        total += (dados[i] << 8) + dados[i + 1]
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF


def _montar_quadro_eth_ipv4_tcp(
    src_mac: bytes,
    dst_mac: bytes,
    src_ip: str,
    dst_ip: str,
    src_port: int,
    dst_port: int,
    seq: int,
    ack: int,
    payload: bytes,
    ip_id: int,
) -> bytes:
    """Monta um quadro Ethernet + IPv4 + TCP válido com checksums corretos."""
    src_ip_b = socket.inet_aton(src_ip)
    dst_ip_b = socket.inet_aton(dst_ip)

    # Cabeçalho TCP (20 bytes, flags PSH+ACK = 0x18)
    data_offset_flags = (5 << 12) | 0x018
    tcp_sem_csum = struct.pack(
        ">HHIIHHHH",
        src_port,
        dst_port,
        seq,
        ack,
        data_offset_flags,
        65535,
        0,
        0,
    )
    pseudo_hdr = src_ip_b + dst_ip_b + struct.pack(">BBH", 0, 6, len(tcp_sem_csum) + len(payload))
    tcp_csum = _checksum_ipv4_tcp(pseudo_hdr + tcp_sem_csum + payload)
    tcp_hdr = struct.pack(
        ">HHIIHHHH",
        src_port,
        dst_port,
        seq,
        ack,
        data_offset_flags,
        65535,
        tcp_csum,
        0,
    )
    tcp_segmento = tcp_hdr + payload

    # Cabeçalho IPv4 (20 bytes, sem opções)
    total_len = 20 + len(tcp_segmento)
    ip_sem_csum = struct.pack(
        ">BBHHHBBH4s4s",
        0x45,
        0,
        total_len,
        ip_id,
        0x4000,
        64,
        6,
        0,
        src_ip_b,
        dst_ip_b,
    )
    ip_csum = _checksum_ipv4_tcp(ip_sem_csum)
    ip_hdr = struct.pack(
        ">BBHHHBBH4s4s",
        0x45,
        0,
        total_len,
        ip_id,
        0x4000,
        64,
        6,
        ip_csum,
        src_ip_b,
        dst_ip_b,
    )

    # Quadro Ethernet (14 bytes, EtherType 0x0800 = IPv4)
    eth_hdr = dst_mac + src_mac + struct.pack(">H", 0x0800)
    return eth_hdr + ip_hdr + tcp_segmento


def _gerar_captura_pcap() -> bytes:
    """Gera arquivo libpcap v2.4 (little-endian, bytes mágicos d4 c3 b2 a1) com troca HTTP GET/200."""
    # Cabeçalho global libpcap v2.4 (24 bytes):
    # magic_number 0xa1b2c3d4 em little-endian => bytes no arquivo: d4 c3 b2 a1
    pcap_global = struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1)

    mac_cliente = bytes.fromhex("0242ac1d000a")
    mac_servidor = bytes.fromhex("0242ac1d001e")

    http_req = (
        b"GET /auditoria/relatorio HTTP/1.1\r\n"
        b"Host: web-labs:8085\r\n"
        b"User-Agent: Amanhecer-Sensor/1.0\r\n"
        b"Accept: text/plain\r\n"
        b"Connection: close\r\n\r\n"
    )
    corpo_resp = (
        b"AMANHECER_PCAP_AUDIT_V1\n"
        b"origem=web-labs:8085\n"
        b"checkpoint=FLAG{pcap_tshark_real_375}\n"
        b"status=verificado\n"
    )
    http_resp = (
        b"HTTP/1.1 200 OK\r\n"
        b"Server: Amanhecer-WebLab/2.1\r\n"
        b"Content-Type: text/plain; charset=utf-8\r\n"
        + f"Content-Length: {len(corpo_resp)}\r\n".encode("ascii")
        + b"Connection: close\r\n\r\n"
        + corpo_resp
    )

    frame_1 = _montar_quadro_eth_ipv4_tcp(
        src_mac=mac_cliente,
        dst_mac=mac_servidor,
        src_ip="172.29.0.10",
        dst_ip="172.29.0.30",
        src_port=49152,
        dst_port=8085,
        seq=1000,
        ack=2000,
        payload=http_req,
        ip_id=0x1A01,
    )
    frame_2 = _montar_quadro_eth_ipv4_tcp(
        src_mac=mac_servidor,
        dst_mac=mac_cliente,
        src_ip="172.29.0.30",
        dst_ip="172.29.0.10",
        src_port=8085,
        dst_port=49152,
        seq=2000,
        ack=1000 + len(http_req),
        payload=http_resp,
        ip_id=0x1A02,
    )

    rec_1 = struct.pack("<IIII", 1766000000, 120000, len(frame_1), len(frame_1)) + frame_1
    rec_2 = struct.pack("<IIII", 1766000000, 125500, len(frame_2), len(frame_2)) + frame_2
    return pcap_global + rec_1 + rec_2


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def _gerar_evidencia_png() -> bytes:
    """Gera PNG 1x1 RGB válido com chunks tEXt (Author, GPS, Comment) legíveis por exiftool/strings/file."""
    assinatura = b"\x89PNG\r\n\x1a\n"
    ihdr = _png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
    txt_author = _png_chunk(b"tEXt", b"Author\x00clara.mendes")
    txt_gps = _png_chunk(b"tEXt", b"GPS\x00-25.4284,-49.2733")
    txt_comment = _png_chunk(b"tEXt", b"Comment\x00FLAG{png_exif_real_376}")
    # Scanline 1x1 RGB: byte de filtro 0x00 + pixel roxo (#6d28d9)
    idat = _png_chunk(b"IDAT", zlib.compress(b"\x00\x6d\x28\xd9", level=9))
    iend = _png_chunk(b"IEND", b"")
    return assinatura + ihdr + txt_author + txt_gps + txt_comment + idat + iend


def _gerar_pacote_zip() -> bytes:
    """Gera arquivo ZIP real contendo relatorio.txt, flag-integridade.txt e SHA256SUMS.txt."""
    relatorio_bytes = (
        "AMANHECER LABS — PACOTE DE AUDITORIA DE INTEGRIDADE\n"
        "===================================================\n"
        "Escopo: verificacao de cadeia de custodia e hashes SHA-256.\n"
        "Arquivos do lote: relatorio.txt, flag-integridade.txt, SHA256SUMS.txt\n"
        "Recomendacao: validar sempre sha256sum -c SHA256SUMS.txt antes de ingerir artefatos.\n"
    ).encode("utf-8")
    flag_bytes = b"FLAG{zip_integridade_real_377}\n"

    sha_relatorio = hashlib.sha256(relatorio_bytes).hexdigest()
    sha_flag = hashlib.sha256(flag_bytes).hexdigest()
    sha256sums_bytes = (
        f"{sha_relatorio}  relatorio.txt\n"
        f"{sha_flag}  flag-integridade.txt\n"
    ).encode("utf-8")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for nome, conteudo in (
            ("relatorio.txt", relatorio_bytes),
            ("flag-integridade.txt", flag_bytes),
            ("SHA256SUMS.txt", sha256sums_bytes),
        ):
            info = zipfile.ZipInfo(filename=nome, date_time=(2026, 12, 18, 12, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, conteudo)
    return buf.getvalue()


def _gerar_amostra_elf64() -> bytes:
    """Gera cabeçalho ELF64 x86_64 little-endian válido (64 bytes) seguido de strings ASCII defensivas."""
    e_ident = b"\x7fELF\x02\x01\x01\x00" + (b"\x00" * 8)
    elf_header = struct.pack(
        "<16sHHIQQQIHHHHHH",
        e_ident,
        2,          # e_type = ET_EXEC
        0x3E,       # e_machine = EM_X86_64
        1,          # e_version = EV_CURRENT
        0x401000,   # e_entry
        0,          # e_phoff
        0,          # e_shoff
        0,          # e_flags
        64,         # e_ehsize
        56,         # e_phentsize
        0,          # e_phnum
        64,         # e_shentsize
        0,          # e_shnum
        0,          # e_shstrndx
    )
    assert len(elf_header) == 64

    secao_texto = (
        b"\x00.rodata.amanhecer\x00"
        b"AMANHECER_ELF_AUDIT_V1\x00"
        b"BUILD_MODE=STATIC_TRIAGE_SAFE_ONLY\x00"
        b"FLAG{elf_strings_real_378}\x00"
        b"DEFENSIVE_NOTE: Artefato sintetico nao-executavel para treino de file, readelf -h e strings.\x00"
        b"RECOMMENDATION: Inspecione magic bytes, arquitetura alvo, strings e SHA-256 em sandbox isolada.\x00"
    )
    return elf_header + secao_texto


def construir_artefatos_binarios() -> dict[str, tuple[str, bytes]]:
    """Retorna mapa {rota: (content_type, bytes)} dos 4 artefatos binários reais."""
    return {
        "/artefatos/captura-rede.pcap": ("application/vnd.tcpdump.pcap", _gerar_captura_pcap()),
        "/artefatos/evidencia-exif.png": ("image/png", _gerar_evidencia_png()),
        "/artefatos/auditoria-pacote.zip": ("application/zip", _gerar_pacote_zip()),
        "/artefatos/amostra-elf64.bin": ("application/octet-stream", _gerar_amostra_elf64()),
    }
