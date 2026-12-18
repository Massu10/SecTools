"""
gerador_artefatos_web.py — Gerador puro em stdlib Python de artefatos binários reais e válidos
para análise defensiva (PCAP, PNG com metadados tEXt, ZIP com SHA256SUMS e amostra ELF64 sintética).

Todos os arquivos são construídos em memória, 100% read-only, seguros e verificáveis
com ferramentas padrão de linha de comando (tshark, wireshark, exiftool, strings, file, readelf, unzip, sha256sum).
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import socket
import struct
import tarfile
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


def _der_len(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    enc = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(enc)]) + enc


def _der_tlv(tag: int, content: bytes) -> bytes:
    return bytes([tag]) + _der_len(len(content)) + content


def _der_oid(oid: str) -> bytes:
    parts = [int(x) for x in oid.split(".")]
    out = bytearray([40 * parts[0] + parts[1]])
    for p in parts[2:]:
        if p == 0:
            out.append(0)
        else:
            chunks = []
            while p:
                chunks.append(p & 0x7F)
                p >>= 7
            chunks.reverse()
            for i, c in enumerate(chunks):
                out.append(c | (0x80 if i < len(chunks) - 1 else 0))
    return _der_tlv(0x06, bytes(out))


def _der_name(pairs: list[tuple[str, str]]) -> bytes:
    rdns = b""
    for oid, val in pairs:
        atv = _der_tlv(0x30, _der_oid(oid) + _der_tlv(0x0C, val.encode("utf-8")))
        rdns += _der_tlv(0x31, atv)
    return _der_tlv(0x30, rdns)


def _gerar_certificado_pem() -> bytes:
    """Gera certificado X.509 v3 DER/PEM sintético legível por openssl x509 -text -noout."""
    version = _der_tlv(0xA0, _der_tlv(0x02, b"\x02"))  # v3
    serial = _der_tlv(0x02, b"\x20\x26\x12\x18\x01")
    sig_alg = _der_tlv(0x30, _der_oid("1.2.840.113549.1.1.11") + _der_tlv(0x05, b""))  # sha256WithRSAEncryption
    issuer = _der_name([("2.5.4.10", "Amanhecer Labs CA"), ("2.5.4.3", "ca.amanhecer.local")])
    validity = _der_tlv(
        0x30,
        _der_tlv(0x17, b"260101000000Z") + _der_tlv(0x17, b"280101000000Z"),
    )
    subject = _der_name(
        [
            ("2.5.4.10", "Amanhecer Labs"),
            ("2.5.4.11", "FLAG{artefato_pem_x509_openssl}"),
            ("2.5.4.3", "audit.amanhecer.local"),
        ]
    )
    # SubjectPublicKeyInfo sintético (estrutura RSA 1024-bit válida para parser X.509)
    pub_mod = b"\x00\xc1" + (b"\x5a" * 127)
    pub_exp = b"\x01\x00\x01"
    rsa_pub = _der_tlv(0x30, _der_tlv(0x02, pub_mod) + _der_tlv(0x02, pub_exp))
    spki = _der_tlv(
        0x30,
        _der_tlv(0x30, _der_oid("1.2.840.113549.1.1.1") + _der_tlv(0x05, b""))
        + _der_tlv(0x03, b"\x00" + rsa_pub),
    )
    tbs = _der_tlv(0x30, version + serial + sig_alg + issuer + validity + subject + spki)
    sig_bits = _der_tlv(0x03, b"\x00" + hashlib.sha256(tbs).digest() * 4)
    cert_der = _der_tlv(0x30, tbs + sig_alg + sig_bits)

    b64 = base64.encodebytes(cert_der).decode("ascii")
    return f"-----BEGIN CERTIFICATE-----\n{b64}-----END CERTIFICATE-----\n".encode("ascii")


def _gerar_phishing_eml() -> bytes:
    """Gera arquivo .eml RFC-5322 completo com cabeçalhos SPF/DKIM/DMARC e anexo Base64."""
    anexo_txt = (
        "AVISO DE AUDITORIA DE E-MAIL — AMANHECER LABS\n"
        "Este anexo simula uma evidencia segura em Base64.\n"
        "Marcador de triagem EML: FLAG{artefato_eml_dmarc_fail_ok}\n"
    ).encode("utf-8")
    anexo_b64 = base64.encodebytes(anexo_txt).decode("ascii").strip()
    eml = (
        "Return-Path: <bounce@fatura-alerta.invalid>\r\n"
        "Received: from mail-rogue.invalid (198.51.100.66) by mx.amanhecer.local; Fri, 18 Dec 2026 10:00:00 -0300\r\n"
        "Authentication-Results: mx.amanhecer.local; spf=fail smtp.mailfrom=fatura-alerta.invalid; dkim=fail; dmarc=fail (p=REJECT)\r\n"
        "From: \"Financeiro Amanhecer\" <financeiro@amanhecer.local>\r\n"
        "Reply-To: urgente@coleta-externa.invalid\r\n"
        "To: analista@amanhecer.local\r\n"
        "Subject: [URGENTE] Confirmacao de Boleto Pendente #9841\r\n"
        "MIME-Version: 1.0\r\n"
        "Content-Type: multipart/mixed; boundary=\"AMNH-BOUNDARY-2026\"\r\n\r\n"
        "--AMNH-BOUNDARY-2026\r\n"
        "Content-Type: text/plain; charset=\"utf-8\"\r\n\r\n"
        "Prezado colaborador, verifique o comprovante em anexo hoje mesmo.\r\n\r\n"
        "--AMNH-BOUNDARY-2026\r\n"
        "Content-Type: text/plain; name=\"comprovante-auditoria.txt\"\r\n"
        "Content-Transfer-Encoding: base64\r\n"
        "Content-Disposition: attachment; filename=\"comprovante-auditoria.txt\"\r\n\r\n"
        f"{anexo_b64}\r\n"
        "--AMNH-BOUNDARY-2026--\r\n"
    )
    return eml.encode("utf-8")


def _gerar_infra_audit_bundle() -> bytes:
    """Gera pacote .tar.gz real contendo Dockerfile, Kubernetes YAML e Terraform para auditoria IaC."""
    arquivos = {
        "infra-audit/Dockerfile": (
            "FROM python:3.12-slim\n"
            "# ACHADO: imagem rodando como root sem USER dedicado\n"
            "WORKDIR /app\n"
            "COPY . /app\n"
            "CMD [\"python\", \"server.py\"]\n"
        ),
        "infra-audit/k8s-deploy.yaml": (
            "apiVersion: apps/v1\n"
            "kind: Deployment\n"
            "metadata:\n"
            "  name: api-pagamentos\n"
            "spec:\n"
            "  template:\n"
            "    spec:\n"
            "      containers:\n"
            "        - name: api\n"
            "          image: amanhecer/api:1.4.2\n"
            "          securityContext:\n"
            "            privileged: true # ACHADO_K8S: desabilitar privileged e ativar readOnlyRootFilesystem\n"
        ),
        "infra-audit/main.tf": (
            "resource \"aws_s3_bucket\" \"relatorios\" {\n"
            "  bucket = \"amanhecer-relatorios-internos\"\n"
            "  # ACHADO_TF: exigir block_public_access = true e kms_encryption\n"
            "  tags = {\n"
            "    AuditMarker = \"FLAG{artefato_iac_bundle_targz}\"\n"
            "  }\n"
            "}\n"
        ),
    }
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for nome, texto in arquivos.items():
            raw = texto.encode("utf-8")
            info = tarfile.TarInfo(name=nome)
            info.size = len(raw)
            info.mtime = 1766059200
            info.mode = 0o644
            tf.addfile(info, io.BytesIO(raw))
    return buf.getvalue()


def _gerar_evidencias_dfir_jsonl() -> bytes:
    """Gera stream JSONL real de eventos DFIR para hunting com jq/grep."""
    eventos = [
        {"ts": "2026-12-18T11:00:01Z", "host": "ws-01", "event_id": 4624, "user": "maria", "logon_type": 2, "status": "ok"},
        {"ts": "2026-12-18T11:02:14Z", "host": "ws-09", "event_id": 4625, "user": "admin", "src_ip": "198.51.100.33", "reason": "bad_password"},
        {"ts": "2026-12-18T11:03:00Z", "host": "ws-09", "event_id": 7045, "service_name": "UpdateHelperRogue", "binary": "C:\\ProgramData\\helper.exe", "note": "FLAG{artefato_dfir_jsonl_jq}"},
        {"ts": "2026-12-18T11:04:20Z", "host": "ws-02", "event_id": 4624, "user": "joao", "logon_type": 2, "status": "ok"},
    ]
    return ("\n".join(json.dumps(e, ensure_ascii=False) for e in eventos) + "\n").encode("utf-8")


def _gerar_artefatos_abrangencia() -> dict[str, tuple[str, bytes]]:
    """11 artefatos defensivos estruturados cobrindo NetSec, Blue, CTI, DevSecOps/GRC, Mobile, AI, OT, Cloud e Crypto."""
    nft_wg = (
        "# Politica sintetica nftables + WireGuard — Amanhecer Labs (NetSec)\n"
        "table inet filter {\n"
        "  chain input {\n"
        "    type filter hook input priority 0; policy drop;\n"
        "    iif lo accept\n"
        "    ct state established,related accept\n"
        "    udp dport 51820 accept  # WireGuard VPN\n"
        "    tcp dport 22 ip saddr 10.10.0.0/16 accept\n"
        "  }\n"
        "}\n"
        "[Interface]\n"
        "PrivateKey = <GERAR_COM_WG_GENKEY_NO_HOST>\n"
        "Address = 10.99.0.1/24\n"
        "# AUDIT_MARKER=FLAG{artefato_nftables_wg_484}\n"
    )
    sysmon_xml = (
        "<Sysmon schemaversion=\"4.90\">\n"
        "  <EventFiltering>\n"
        "    <RuleGroup groupRelation=\"or\">\n"
        "      <ProcessCreate onmatch=\"include\">\n"
        "        <ParentImage condition=\"end with\">WINWORD.EXE</ParentImage>\n"
        "        <CommandLine condition=\"contains\">-EncodedCommand</CommandLine>\n"
        "      </ProcessCreate>\n"
        "      <!-- AuditTag: FLAG{artefato_sysmon_xml_498} -->\n"
        "    </RuleGroup>\n"
        "  </EventFiltering>\n"
        "</Sysmon>\n"
    )
    kql_spl = (
        "// KQL (Microsoft Sentinel) — Tentativas repetidas de autenticacao\n"
        "SigninLogs | where ResultType != 0 | summarize falhas=count() by UserPrincipalName, IPAddress, bin(TimeGenerated, 10m) | where falhas >= 10\n\n"
        "# SPL (Splunk) — Criacao de servico suspeito (EventCode 7045)\n"
        "index=windows EventCode=7045 | stats count by host, ServiceName, ImagePath\n\n"
        "# AUDIT_MARKER: FLAG{artefato_kql_spl_495}\n"
    )
    stix21 = json.dumps(
        {
            "type": "bundle",
            "id": "bundle--amanhecer-cti-2026",
            "spec_version": "2.1",
            "objects": [
                {
                    "type": "indicator",
                    "id": "indicator--11111111-2222-3333-4444-555555555555",
                    "pattern_type": "stix",
                    "pattern": "[domain-name:value = 'beacon-sintetico.invalid']",
                    "labels": ["tlp:amber", "audit:FLAG{artefato_stix21_bundle}"],
                }
            ],
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"
    rego_pol = (
        "package amanhecer.kubernetes\n\n"
        "deny[msg] {\n"
        "  input.spec.securityContext.privileged == true\n"
        "  msg := \"Containers privilegiados proibidos pela politica OPA (FLAG{artefato_opa_rego_policy})\"\n"
        "}\n"
    )
    android_manifest = (
        "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n"
        "<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\" package=\"local.amanhecer.app\">\n"
        "  <application android:allowBackup=\"false\" android:debuggable=\"false\" android:usesCleartextTraffic=\"false\">\n"
        "    <meta-data android:name=\"audit_checkpoint\" android:value=\"FLAG{artefato_android_manifest}\" />\n"
        "    <activity android:name=\".MainActivity\" android:exported=\"true\">\n"
        "      <intent-filter android:autoVerify=\"true\">\n"
        "        <action android:name=\"android.intent.action.VIEW\" />\n"
        "        <data android:scheme=\"https\" android:host=\"app.amanhecer.local\" />\n"
        "      </intent-filter>\n"
        "    </activity>\n"
        "  </application>\n"
        "</manifest>\n"
    )
    rag_jsonl = "\n".join(
        [
            json.dumps({"chunk_id": "doc-01", "classificacao": "publico", "tenant": "corp", "texto": "Manual de boas praticas de senhas com MFA/FIDO2."}, ensure_ascii=False),
            json.dumps({"chunk_id": "doc-02", "classificacao": "restrito_pii", "tenant": "rh", "texto": "ACHADO_RAG: chunk restrito sem filtro ACL por tenant | FLAG{artefato_rag_acl_515}"}, ensure_ascii=False),
        ]
    ) + "\n"
    modbus_csv = (
        "ts,src_ip,dst_ip,unit_id,function_code,register,status,audit_note\n"
        "2026-12-18T14:00:01Z,10.80.1.10,10.80.2.50,1,3,40001,ok,leitura_baseline_ihm\n"
        "2026-12-18T14:00:04Z,198.51.100.88,10.80.2.50,1,6,40005,blocked_dmz,escrita_nao_autorizada_FLAG{artefato_modbus_csv_ot}\n"
    )
    azure_entra = json.dumps(
        {
            "displayName": "CA-Exigir-MFA-Admin-e-Bloqueio-Legado",
            "state": "enabled",
            "conditions": {"clientAppTypes": ["exchangeActiveSync", "other"], "users": {"includeRoles": ["Global Administrator"]}},
            "grantControls": {"operator": "AND", "builtInControls": ["mfa", "compliantDevice"]},
            "auditCheckpoint": "FLAG{artefato_azure_entra_501}",
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"
    pki_pqc = json.dumps(
        {
            "ca_hierarquia": ["Amanhecer Root CA (offline)", "Amanhecer Intermediate CA (ACME/mTLS)"],
            "revogacao": ["OCSP Stapling", "CRL curta 24h"],
            "plano_pqc": {"kem": "ML-KEM-768 (FIPS 203)", "assinatura": "ML-DSA-65 (FIPS 204)", "crypto_agility": True},
            "audit_checkpoint": "FLAG{artefato_pki_pqc_511}",
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"
    custodia_txt = (
        "TERMO SINTETICO DE CADEIA DE CUSTODIA DIGITAL — AMANHECER LABS\n"
        "Caso: INC-2026-525 | Classificacao: TLP:AMBER\n"
        "Hash SHA-256 registrado no lacre inicial e conferido antes da analise.\n"
        "Prazo regulatorio de notificacao preliminar (LGPD/ANPD): ate 3 dias uteis / 72h conforme criticidade.\n"
        "Selo de integridade: FLAG{artefato_custodia_anpd_525}\n"
    )
    return {
        "/artefatos/politica-nftables-wg.conf": ("text/plain; charset=utf-8", nft_wg.encode("utf-8")),
        "/artefatos/sysmon-baseline.xml": ("application/xml; charset=utf-8", sysmon_xml.encode("utf-8")),
        "/artefatos/consultas-kql-spl.txt": ("text/plain; charset=utf-8", kql_spl.encode("utf-8")),
        "/artefatos/pacote-stix21.json": ("application/json; charset=utf-8", stix21.encode("utf-8")),
        "/artefatos/politica-opa.rego": ("text/plain; charset=utf-8", rego_pol.encode("utf-8")),
        "/artefatos/android-manifest.xml": ("application/xml; charset=utf-8", android_manifest.encode("utf-8")),
        "/artefatos/rag-corpus-audit.jsonl": ("application/x-ndjson; charset=utf-8", rag_jsonl.encode("utf-8")),
        "/artefatos/modbus-telemetry.csv": ("text/csv; charset=utf-8", modbus_csv.encode("utf-8")),
        "/artefatos/azure-entra-policy.json": ("application/json; charset=utf-8", azure_entra.encode("utf-8")),
        "/artefatos/pki-pqc-manifest.json": ("application/json; charset=utf-8", pki_pqc.encode("utf-8")),
        "/artefatos/incidente-laudo-custodia.txt": ("text/plain; charset=utf-8", custodia_txt.encode("utf-8")),
    }


def construir_artefatos_binarios() -> dict[str, tuple[str, bytes]]:
    """Retorna mapa {rota: (content_type, bytes)} dos 19 artefatos reais baixáveis."""
    base = {
        "/artefatos/captura-rede.pcap": ("application/vnd.tcpdump.pcap", _gerar_captura_pcap()),
        "/artefatos/evidencia-exif.png": ("image/png", _gerar_evidencia_png()),
        "/artefatos/auditoria-pacote.zip": ("application/zip", _gerar_pacote_zip()),
        "/artefatos/amostra-elf64.bin": ("application/octet-stream", _gerar_amostra_elf64()),
        "/artefatos/certificado-lab.pem": ("application/x-pem-file", _gerar_certificado_pem()),
        "/artefatos/phishing-auditoria.eml": ("message/rfc822", _gerar_phishing_eml()),
        "/artefatos/infra-audit-bundle.tar.gz": ("application/gzip", _gerar_infra_audit_bundle()),
        "/artefatos/evidencias-dfir.jsonl": ("application/x-ndjson", _gerar_evidencias_dfir_jsonl()),
    }
    base.update(_gerar_artefatos_abrangencia())
    return base
