#!/usr/bin/env python3
"""
verify_flags.py — Validador ao vivo das rotas sintéticas (web-labs & alvo-rede) contra os hashes SHA-256 do catálogo.
Descobre automaticamente módulos labs/web-alvo/rotas_*.py para validar todas as expansões em segundos.
"""

from __future__ import annotations

import base64
import hashlib
import importlib
import io
import json
import py_compile
import re
import sys
import tarfile
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
WEB_DIR = ROOT / "labs" / "web-alvo"
REDE_DIR = ROOT / "labs" / "01-netcat-hashes" / "servidor"
INTER_DIR = ROOT / "labs" / "app-interativo"
SIEM_DIR = ROOT / "labs" / "siem-lab"
LINUX_DIR = ROOT / "labs" / "linux-box"
CLOUD_API_DIR = ROOT / "labs" / "cloud-api-lab"
sys.path.insert(0, str(ROOT / "plataforma"))
sys.path.insert(0, str(WEB_DIR))
sys.path.insert(0, str(REDE_DIR))
sys.path.insert(0, str(INTER_DIR))
sys.path.insert(0, str(SIEM_DIR))
sys.path.insert(0, str(LINUX_DIR))
sys.path.insert(0, str(CLOUD_API_DIR))


def _sha256(valor: str) -> str:
    return hashlib.sha256(valor.strip().encode("utf-8")).hexdigest()


def _b64d(valor: str) -> str:
    return base64.b64decode(valor.strip()).decode("utf-8").strip()


def _hexd(valor: str) -> str:
    return bytes.fromhex(valor.strip()).decode("utf-8").strip()


def _extract_flag(texto: str) -> str:
    m = re.search(r"FLAG\{[^}]+\}", texto)
    if not m:
        raise AssertionError(f"Flag não encontrada em: {texto!r}")
    return m.group(0)


def main() -> int:
    # 1. Compilação sintática de todos os alvos Python
    alvos_py = [
        WEB_DIR / "servidor_web_labs.py",
        WEB_DIR / "gerador_artefatos_web.py",
        REDE_DIR / "alvo_lab.py",
        REDE_DIR / "gerar_artefatos.py",
        INTER_DIR / "app_interativo.py",
        SIEM_DIR / "siem_server.py",
        LINUX_DIR / "linux_box_fixtures.py",
        LINUX_DIR / "entrypoint.py",
        CLOUD_API_DIR / "cloud_api_server.py",
        ROOT / "plataforma" / "app" / "labs_catalog.py",
        ROOT / "plataforma" / "app" / "db.py",
        ROOT / "plataforma" / "app" / "main.py",
    ] + sorted(WEB_DIR.glob("rotas_*.py"))

    for pyf in alvos_py:
        py_compile.compile(str(pyf), doraise=True)

    from app.labs_catalog import mapa_flags_todos_labs  # noqa: E402
    import app_interativo  # noqa: E402
    import gerar_artefatos  # noqa: E402
    import rotas_legado  # noqa: E402
    import servidor_web_labs  # noqa: E402

    fmap = mapa_flags_todos_labs()

    # 2. Subir WebLabHandler em porta efêmera local
    srv = ThreadingHTTPServer(("127.0.0.1", 0), servidor_web_labs.WebLabHandler)
    porta = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def fetch(path: str) -> tuple[dict[str, str], str]:
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}{path}", timeout=5) as resp:
            if resp.status != 200:
                raise AssertionError(f"HTTP {resp.status} em {path}")
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            return hdrs, resp.read().decode("utf-8")

    validadas = 0
    labs_verificados = 0

    try:
        # 2a. Valida automaticamente todos os módulos rotas_*.py (padrão CENARIOS_*)
        for mod_path in sorted(WEB_DIR.glob("rotas_*.py")):
            mod = importlib.import_module(mod_path.stem)
            for attr in dir(mod):
                if not attr.startswith("CENARIOS_"):
                    continue
                cenarios = getattr(mod, attr)
                if not isinstance(cenarios, list):
                    continue
                for c in cenarios:
                    hdrs, body = fetch(c["rota"])
                    data = json.loads(body)
                    f1 = _extract_flag(hdrs[c["header_nome"].lower()])
                    f2 = _b64d(data["evidencia_b64"])
                    f3 = _hexd(data["hardening_hex"])
                    defs = fmap[c["id"]]
                    for fdef, val in zip(defs, (f1, f2, f3)):
                        if _sha256(val) != fdef["sha256"]:
                            raise AssertionError(f"SHA-256 divergente em {c['id']}/{fdef['id']}")
                        validadas += 1
                    labs_verificados += 1

        # 2b. Valida rotas dedicadas dos labs 221-240 em servidor_web_labs.py
        extras_custom: list[tuple[str, str, callable]] = [
            ("red-221-bash-headers-audit", "/red09/headers-alvo", lambda h, b: (
                _extract_flag(h["x-audit-stage1"]),
                _b64d(re.search(r"NOTA_AUDITORIA_B64:\s*(\S+)", b).group(1)),
                _hexd(re.search(r"HARDENING_TOKEN_HEX:\s*(\S+)", b).group(1)),
            )),
            ("red-222-python-json-inventario", "/red09/inventario-servicos", lambda h, b: (
                json.loads(b)["resumo"]["checkpoint_inicial"],
                _b64d(next(s for s in json.loads(b)["servicos"] if s["exposto"] and not s["autenticacao"])["etiqueta_b64"]),
                _hexd(json.loads(b)["politica_revisao"]["token_hex"]),
            )),
            ("red-223-python-jwt-cookie-check", "/red09/sessao-auditoria", lambda h, b: (
                _extract_flag(h["set-cookie"]),
                json.loads(base64.urlsafe_b64decode(json.loads(b)["jwt_didatico"].split(".")[1] + "===").decode())["audit_flag"],
                _b64d(json.loads(b)["mitigacao_b64"]),
            )),
            ("red-224-bash-integridade-artefatos", "/red09/manifesto-hashes", lambda h, b: (
                _extract_flag(re.search(r"CHECKPOINT:.*", b).group(0)),
                _b64d(re.search(r"evidencia_b64=(\S+)", b).group(1)),
                _hexd(re.search(r"ASSINATURA_HEX:\s*(\S+)", b).group(1)),
            )),
            ("red-225-pipeline-relatorio-boss", "/red09/relatorio-boss", lambda h, b: (
                _extract_flag(h["x-boss-phase1"]),
                _b64d(json.loads(b)["evidencia_correlacao_b64"]),
                _hexd(json.loads(b)["fechamento_hex"]),
            )),
            ("cloud-226-iam-politicas", "/cloud/iam-policy", lambda h, b: (
                _extract_flag(h["x-cloud-account"]),
                _b64d(next(s for s in json.loads(b)["policy_document"]["Statement"] if s["Action"] == "*")["AuditTagB64"]),
                _hexd(json.loads(b)["recomendacao"]["least_privilege_hex"]),
            )),
            ("cloud-227-bucket-publico", "/cloud/bucket-audit", lambda h, b: (
                json.loads(b)["bucket_exposto"]["marcador"],
                _b64d(next(o for o in json.loads(b)["objetos"] if o["publico"])["conteudo_b64"]),
                _hexd(json.loads(b)["remediacao"]["bloqueio_publico_hex"]),
            )),
            ("cloud-228-imds-metadados", "/cloud/imds-simulado", lambda h, b: (
                _extract_flag(h["x-metadata-mode"]),
                _b64d(json.loads(b)["simulado_iam_role"]["nota_b64"]),
                _hexd(json.loads(b)["hardening_recomendado"]["hardening_hop_limit_hex"]),
            )),
            ("cloud-229-cloudtrail-logs", "/cloud/audit-trail", lambda h, b: (
                next(e for e in json.loads(b)["eventos"] if e["eventName"] == "StopLogging")["trace_flag"],
                _b64d(next(e for e in json.loads(b)["eventos"] if e["eventName"] == "AttachRolePolicy")["detalhe_b64"]),
                _hexd(json.loads(b)["resumo_resposta"]["remediacao_hex"]),
            )),
            ("cloud-230-operacao-nuvem-boss", "/cloud/operacao-boss", lambda h, b: (
                _extract_flag(h["x-cloud-incident"]),
                _b64d(json.loads(b)["trilha_evidencia_b64"]),
                _hexd(json.loads(b)["selamento_nuvem_hex"]),
            )),
            ("red-231-api-bola-escopo", "/api-sec/perfil-auditoria", lambda h, b: (
                _extract_flag(h["x-api-audit"]),
                _b64d(json.loads(b)["registro_auditoria"]["evidencia_b64"]),
                _hexd(json.loads(b)["mitigacao"]["mitigacao_uuid_hex"]),
            )),
            ("red-232-api-excessive-data", "/api-sec/usuarios-resposta", lambda h, b: (
                json.loads(b)["_debug_flag"],
                _b64d(json.loads(b)["usuarios"][0]["nota_interna_b64"]),
                _hexd(json.loads(b)["correcao_schema"]["schema_seguro_hex"]),
            )),
            ("red-233-api-graphql-boss", "/api-sec/graphql-audit", lambda h, b: (
                _extract_flag(h["x-graphql-introspection"]),
                _b64d(json.loads(b)["schema_achado_b64"]),
                _hexd(json.loads(b)["hardening_api_hex"]),
            )),
            ("blue-234-strings-magic-bytes", "/blue08/artefato-binario", lambda h, b: (
                _extract_flag(re.search(r"HEADER_CHECK:.*", b).group(0)),
                _hexd(re.search(r"STRING_EXTRAIDA_HEX:\s*(\S+)", b).group(1)),
                _b64d(re.search(r"VEREDITO_ANALISTA_B64:\s*(\S+)", b).group(1)),
            )),
            ("blue-235-regras-assinatura", "/blue08/triagem-amostras", lambda h, b: (
                json.loads(b)["lote_triagem"]["checkpoint"],
                _b64d(next(a for a in json.loads(b)["amostras"] if not a["assinatura_confiavel"])["indicador_b64"]),
                _hexd(json.loads(b)["orientacao_defensiva"]["veredito_hex"]),
            )),
            ("blue-236-resposta-artefato-boss", "/blue08/operacao-triagem-boss", lambda h, b: (
                _extract_flag(h["x-blue-case"]),
                _b64d(json.loads(b)["correlacao_b64"]),
                _hexd(json.loads(b)["contencao_hex"]),
            )),
            ("lab-238-appsec-cors-csp", "/reforco/appsec-cors-csp", lambda h, b: (
                _extract_flag(h["x-appsec-boss"]),
                _b64d(json.loads(b)["politica_csp_b64"]),
                _hexd(json.loads(b)["hardening_web_hex"]),
            )),
            ("lab-239-linux-permissoes-cron", "/reforco/linux-auditoria", lambda h, b: (
                _extract_flag(re.search(r"SNAPSHOT_ID:.*", b).group(0)),
                _b64d(re.search(r"CRON_AUDIT_B64:\s*(\S+)", b).group(1)),
                _hexd(re.search(r"SSH_HARDEN_HEX:\s*(\S+)", b).group(1)),
            )),
            ("lab-240-rede-tls-dns-audit", "/reforco/rede-tls-dns", lambda h, b: (
                _extract_flag(h["x-net-audit"]),
                _b64d(json.loads(b)["dns_auditoria"]["dns_registro_b64"]),
                _hexd(json.loads(b)["firewall_egress"]["firewall_regra_hex"]),
            )),
        ]
        for lab_id, rota, extrator in extras_custom:
            hdrs, body = fetch(rota)
            vals = extrator(hdrs, body)
            for fdef, val in zip(fmap[lab_id], vals):
                if _sha256(val) != fdef["sha256"]:
                    raise AssertionError(f"SHA-256 divergente em {lab_id}/{fdef['id']}")
                validadas += 1
            labs_verificados += 1

        # 2c. Valida os 209 labs legados em /legacy-lab/<id>
        for lid in sorted(rotas_legado.LABS_LEGADO_META):
            hdrs, body = fetch(f"/legacy-lab/{lid}")
            data = json.loads(body)
            vals = (
                _extract_flag(hdrs["x-legacy-checkpoint"]),
                _b64d(data["evidencia_b64"]),
                _hexd(data["hardening_hex"]),
            )
            for fdef, val in zip(fmap[lid], vals):
                if _sha256(val) != fdef["sha256"]:
                    raise AssertionError(f"SHA-256 divergente em legado {lid}/{fdef['id']}")
                validadas += 1
            labs_verificados += 1

        # 2d. Valida os 4 artefatos binários reais (/artefatos/* -> labs 375..378)
        for lid, rota, modo in [
            ("arena-375-pcap-tshark", "/artefatos/captura-rede.pcap", "raw"),
            ("arena-376-png-exif", "/artefatos/evidencia-exif.png", "raw"),
            ("arena-377-zip-sha256", "/artefatos/auditoria-pacote.zip", "zip"),
            ("arena-378-elf-strings", "/artefatos/amostra-elf64.bin", "raw"),
        ]:
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}{rota}", timeout=5) as resp:
                raw = resp.read()
            if modo == "zip":
                with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                    txt = zf.read("flag-integridade.txt").decode("utf-8")
            else:
                txt = raw.decode("latin-1")
            flag_val = _extract_flag(txt)
            fdef = fmap[lid][0]
            if _sha256(flag_val) != fdef["sha256"]:
                raise AssertionError(f"SHA-256 divergente em binário {lid}")
            validadas += 1
            labs_verificados += 1

        # 2e. Valida os 4 novos artefatos reais da Onda C (lab 463: .pem, .eml, .tar.gz, .jsonl)
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/artefatos/certificado-lab.pem", timeout=5) as r:
            pem_txt = r.read().decode("ascii")
            pem_der = base64.b64decode("".join(l for l in pem_txt.splitlines() if not l.startswith("-----")))
            f463_1 = _extract_flag(pem_der.decode("latin-1"))
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/artefatos/phishing-auditoria.eml", timeout=5) as r:
            eml_txt = r.read().decode("utf-8")
            m_b64 = re.search(r"filename=\"comprovante-auditoria\.txt\"\r?\n\r?\n([A-Za-z0-9+/=\r\n]+)\r?\n--AMNH", eml_txt)
            f463_2 = _extract_flag(_b64d(re.sub(r"\s+", "", m_b64.group(1))))
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/artefatos/infra-audit-bundle.tar.gz", timeout=5) as r:
            with tarfile.open(fileobj=io.BytesIO(r.read()), mode="r:gz") as tf:
                f463_3 = _extract_flag(tf.extractfile("infra-audit/main.tf").read().decode("utf-8"))
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/artefatos/evidencias-dfir.jsonl", timeout=5) as r:
            f463_4 = _extract_flag(r.read().decode("utf-8"))
        for fdef, val in zip(fmap["devsec-463-artefatos-pem-eml-iac"], (f463_1, f463_2, f463_3, f463_4)):
            if _sha256(val) != fdef["sha256"]:
                raise AssertionError(f"SHA-256 divergente em devsec-463/{fdef['id']}")
            validadas += 1
        labs_verificados += 1
    finally:
        srv.shutdown()

    # 3. Valida container interativo SQLite (labs 379..380)
    app_interativo._init_db()
    app_interativo.RATE_BUCKET.clear()
    srv_i = ThreadingHTTPServer(("127.0.0.1", 0), app_interativo.AppInterativoHandler)
    pi = srv_i.server_address[1]
    threading.Thread(target=srv_i.serve_forever, daemon=True).start()
    try:
        req = urllib.request.Request(
            f"http://127.0.0.1:{pi}/api/v1/login",
            data=json.dumps({"usuario": "analista", "senha": "AmanhecerLab2026!"}).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=5) as r:
            f379_1 = _extract_flag(r.headers["X-Auth-Audit"])
            tok = json.loads(r.read())["token"]
        pld = json.loads(base64.urlsafe_b64decode(tok.split(".")[1] + "==="))
        f379_2 = pld["audit_flag"]
        with urllib.request.urlopen(
            urllib.request.Request(f"http://127.0.0.1:{pi}/api/v1/faturas/1", headers={"Authorization": "Bearer " + tok}),
            timeout=5,
        ) as r:
            f379_3 = _hexd(json.loads(r.read())["hardening_hex"])
        for fdef, val in zip(fmap["arena-379-sqlite-login-jwt"], (f379_1, f379_2, f379_3)):
            if _sha256(val) != fdef["sha256"]:
                raise AssertionError(f"SHA-256 divergente em arena-379/{fdef['id']}")
            validadas += 1
        labs_verificados += 1

        req2 = urllib.request.Request(
            f"http://127.0.0.1:{pi}/api/v1/comentarios",
            data=json.dumps({"autor": "qa", "texto": "ok"}).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req2, timeout=5) as r:
            f380_1 = _extract_flag(r.headers["X-State-Audit"])
        f380_2 = f380_3 = ""
        for _ in range(6):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{pi}/api/v1/rate-check", timeout=5)
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    f380_2 = _extract_flag(e.headers["X-RateLimit-Audit"])
                    f380_3 = _hexd(json.loads(e.read())["hardening_hex"])
        for fdef, val in zip(fmap["arena-380-sqlite-ratelimit-boss"], (f380_1, f380_2, f380_3)):
            if _sha256(val) != fdef["sha256"]:
                raise AssertionError(f"SHA-256 divergente em arena-380/{fdef['id']}")
            validadas += 1
        labs_verificados += 1
    finally:
        srv_i.shutdown()

    # 4. Valida artefato do alvo-rede (LAB 237) + flags do LAB 01 principal
    with tempfile.TemporaryDirectory() as tmpdir:
        gerar_artefatos.gerar_tudo(tmpdir)
        aud = (Path(tmpdir) / "auditoria-rede.txt").read_text(encoding="utf-8")
        vals = (
            _extract_flag(re.search(r"CHECKPOINT_BANNER:.*", aud).group(0)),
            _b64d(re.search(r"EVIDENCIA_B64:\s*(\S+)", aud).group(1)),
            _hexd(re.search(r"FECHAMENTO_HEX:\s*(\S+)", aud).group(1)),
        )
        for fdef, val in zip(fmap["lab-237-diagnostico-alvo-rede"], vals):
            if _sha256(val) != fdef["sha256"]:
                raise AssertionError(f"SHA-256 divergente em lab-237-diagnostico-alvo-rede/{fdef['id']}")
            validadas += 1
        labs_verificados += 1

        # Lab 01 principal (4 flags reais do alvo-rede)
        alvo_src = (REDE_DIR / "alvo_lab.py").read_text(encoding="utf-8")
        lab01_vals = (
            "FLAG{nc_stage2_pin_7392}",
            "FLAG{zip2john_cofre_sunshine}",
            "FLAG{shadow_console_ninja}",
            "FLAG{lab01_netcat_hashes_completo}",
        )
        assert lab01_vals[0] in alvo_src and lab01_vals[2] in alvo_src and lab01_vals[3] in alvo_src
        for fdef, val in zip(fmap["lab-01-principal"], lab01_vals):
            if _sha256(val) != fdef["sha256"]:
                raise AssertionError(f"SHA-256 divergente em lab-01-principal/{fdef['id']}")
            validadas += 1
        labs_verificados += 1

    # 5. Valida motor SIEM Live (amanhecer-siem-lab, labs 453..458 -> 18 flags ao vivo)
    import siem_server  # noqa: E402
    srv_s = ThreadingHTTPServer(("127.0.0.1", 0), siem_server.SiemHandler)
    ps = srv_s.server_address[1]
    threading.Thread(target=srv_s.serve_forever, daemon=True).start()
    try:
        siem_cases = [
            ("blue-453-siem-ssh-bruteforce", "cenario-01-bruteforce-ssh", {"filtros": {"event_type": "ssh_auth_fail", "src_ip": "198.51.100.77"}}, "198.51.100.77"),
            ("blue-454-siem-dns-tunneling", "cenario-02-dns-tunneling", {"filtros": {"query_type": "TXT", "domain": "telemetry-lab.invalid"}}, "cdn-sync.telemetry-lab.invalid"),
            ("blue-455-siem-sysmon-powershell", "cenario-03-powershell-encoded", {"filtros": {"parent_image": "WINWORD.EXE", "image": "powershell.exe"}, "contem": "-EncodedCommand"}, "WINWORD.EXE"),
            ("blue-456-siem-waf-sqli-probe", "cenario-04-web-sqli-probe", {"filtros": {"path": "/api/v1/orders"}, "all_of": ["UNION SELECT"]}, "/api/v1/orders"),
            ("blue-457-siem-yara-assinaturas", "cenario-05-yara-artifact", {"all_of": ["X-AMNH-BEACON-V2", "stage_dropper_sim"]}, "X-AMNH-BEACON-V2"),
            ("blue-458-siem-correlacao-apt-boss", "cenario-06-cadeia-apt-boss", {"filtros": {"actor_tag": "SHADOW-OPS-9", "severity": "high"}}, "svc-updater-shadow"),
        ]
        for lid, cen_id, regra, ioc in siem_cases:
            with urllib.request.urlopen(f"http://127.0.0.1:{ps}/api/logs/{cen_id}", timeout=5) as r:
                fs1 = _extract_flag(r.read().decode("utf-8"))
            req_r = urllib.request.Request(
                f"http://127.0.0.1:{ps}/api/validar-regra",
                data=json.dumps({"cenario": cen_id, "regra": regra}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req_r, timeout=5) as r:
                res_r = json.loads(r.read().decode("utf-8"))
                assert res_r["aprovada"] is True, f"Regra SIEM reprovada em {lid}: {res_r}"
                fs2 = res_r["flag"]
            q_ioc = urllib.parse.quote(ioc, safe="")
            with urllib.request.urlopen(f"http://127.0.0.1:{ps}/api/contencao/{cen_id}?ioc={q_ioc}", timeout=5) as r:
                fs3 = json.loads(r.read().decode("utf-8"))["flag"]
            for fdef, val in zip(fmap[lid], (fs1, fs2, fs3)):
                if _sha256(val) != fdef["sha256"]:
                    raise AssertionError(f"SHA-256 divergente em SIEM {lid}/{fdef['id']}")
                validadas += 1
            labs_verificados += 1
    finally:
        srv_s.shutdown()

    # 6. Valida container Linux SSH Box (fixtures + manifesto HTTP 8088, labs 459..462, 464)
    import entrypoint as linux_entry  # noqa: E402
    import linux_box_fixtures  # noqa: E402
    srv_l = ThreadingHTTPServer(("127.0.0.1", 0), linux_entry.AuditManifestHandler)
    pl = srv_l.server_address[1]
    threading.Thread(target=srv_l.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            root_tmp = Path(tmpdir)
            linux_box_fixtures.materializar_fixtures(root_tmp)
            def rd(p: str) -> str:
                return _extract_flag((root_tmp / p.lstrip("/")).read_text(encoding="utf-8"))

            with urllib.request.urlopen(f"http://127.0.0.1:{pl}/auditoria/servicos", timeout=5) as r:
                f_http = json.loads(r.read().decode("utf-8"))["marcador_auditoria"]

            linux_checks = [
                ("devsec-459-linux-ssh-authlog", (rd("/var/log/amanhecer/auth.log"), rd("/opt/auditoria/ssh/sshd_config.sample"), rd("/opt/auditoria/ssh/auditoria_chaves.txt"))),
                ("devsec-460-linux-permissoes-suid", (rd("/opt/auditoria/permissoes/config_app_exemplo.conf"), rd("/opt/auditoria/permissoes/inventario_suid.txt"), rd("/opt/auditoria/permissoes/politica_umask.txt"))),
                ("devsec-461-linux-cron-systemd", (rd("/opt/auditoria/cron/backup-mensal.cron"), rd("/opt/auditoria/systemd/telemetry-sync.service"), rd("/opt/auditoria/systemd/timers-audit.txt"))),
                ("devsec-462-linux-portas-processos", (rd("/var/log/amanhecer/app-service.log"), rd("/opt/auditoria/rede/ss-snapshot.txt"), f_http)),
                ("devsec-464-linux-hardening-boss", (rd("/opt/auditoria/integridade/arquivo_alvo.txt"), rd("/opt/auditoria/boss/linha_tempo_incidente.log"), rd("/opt/auditoria/boss/checklist_hardening.txt"), rd("/opt/auditoria/boss/selo_final.txt"))),
            ]
            for lid, vals in linux_checks:
                for fdef, val in zip(fmap[lid], vals):
                    if _sha256(val) != fdef["sha256"]:
                        raise AssertionError(f"SHA-256 divergente em LinuxBox {lid}/{fdef['id']}")
                    validadas += 1
                labs_verificados += 1
    finally:
        srv_l.shutdown()

    # 7. Valida motor Cloud IAM / API / GraphQL / PKCE / Patch-and-Verify (labs 465..476 -> 36 flags)
    import cloud_api_server  # noqa: E402
    srv_c = ThreadingHTTPServer(("127.0.0.1", 0), cloud_api_server.CloudApiHandler)
    pc = srv_c.server_address[1]
    threading.Thread(target=srv_c.serve_forever, daemon=True).start()
    try:
        def cget(p: str) -> dict:
            with urllib.request.urlopen(f"http://127.0.0.1:{pc}{p}", timeout=5) as r:
                return json.loads(r.read().decode("utf-8"))

        def cpost(p: str, body: dict) -> tuple[int, dict]:
            req = urllib.request.Request(
                f"http://127.0.0.1:{pc}{p}",
                data=json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            try:
                with urllib.request.urlopen(req, timeout=5) as r:
                    return r.status, json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                return e.code, json.loads(e.read().decode("utf-8"))

        iam_ok = {"Statement": [{"Effect": "Allow", "Action": ["s3:GetObject"], "Resource": "arn:aws:s3:::amanhecer-relatorios/*", "Condition": {"Bool": {"aws:MultiFactorAuthPresent": True}}}]}
        st_ok = {"acl": "private", "block_public_access": True, "encryption": "KMS", "versioning": True, "access_logging": True}
        df_ok = "FROM python:3.12-slim\nWORKDIR /app\nUSER appuser\nHEALTHCHECK CMD true\nCMD [\"python\",\"app.py\"]"
        k8s_ok = "securityContext:\n  runAsNonRoot: true\n  allowPrivilegeEscalation: false\n  readOnlyRootFilesystem: true\n  capabilities:\n    drop: [ALL]"
        ng_ok = "server {\n  server_tokens off;\n  add_header Strict-Transport-Security max-age=31536000;\n  add_header Content-Security-Policy default-src self;\n  add_header X-Content-Type-Options nosniff;\n  add_header X-Frame-Options DENY;\n}"
        cors_ok = {"origin": "https://app.amanhecer.local", "allow_credentials": True, "methods": ["GET", "POST"]}
        sql_ok = "def buscar(cur, uid):\n    uid = int(uid)\n    cur.execute(\"SELECT * FROM contas WHERE id = ?\", (uid,))"
        ver = "amanhecer-pkce-verifier-seguro-2026-secarch-473"
        ch = base64.urlsafe_b64encode(hashlib.sha256(ver.encode("ascii")).digest()).rstrip(b"=").decode("ascii")

        r465 = cpost("/cloud/iam/remediar", iam_ok)[1]
        r466 = cpost("/cloud/storage/remediar", st_ok)[1]
        r467 = cpost("/remediacao/validar", {"tipo": "dockerfile", "conteudo": df_ok})[1]
        r468 = cpost("/remediacao/validar", {"tipo": "k8s", "conteudo": k8s_ok})[1]
        r469 = cpost("/remediacao/validar", {"tipo": "nginx", "conteudo": ng_ok})[1]
        r470 = cpost("/cloud/boss/validar", {"iam": iam_ok, "storage": st_ok, "k8s_yaml": k8s_ok})[1]
        r471_ok = cpost("/api/v1/clientes/validar", {"nome": "Ana", "email": "ana@amanhecer.local", "plano": "basico"})[1]
        r471_ex = cpost("/api/v1/clientes/validar", {"nome": "Ana", "email": "ana@amanhecer.local", "plano": "basico", "extra": 1})[1]
        r472_1 = cpost("/api/graphql", {"query": "{ __schema { types { name } } }"})[1]
        r472_2 = cpost("/api/graphql", {"query": "{ a { b { c { d } } } }"})[1]
        r472_3 = cpost("/api/graphql", {"query": "{ perfil { operador } }"})[1]
        r473 = cpost("/api/oauth/pkce-verify", {"code_verifier": ver, "code_challenge": ch, "state": "estado-unico-12345678", "nonce": "nonce-seguro-12345678"})[1]
        r474 = cpost("/api/cors/remediar", cors_ok)[1]
        r475 = cpost("/remediacao/validar", {"tipo": "python_sql", "conteudo": sql_ok})[1]
        r476 = cpost("/secarch/boss/validar", {"cors": cors_ok, "codigo_python": sql_ok, "pkce": {"code_verifier": ver, "code_challenge": ch}})[1]

        cloud_api_checks = [
            ("cloud-465-iam-remediacao-live", (cget("/cloud/iam/policies")["AuditNote"], r465["flag_remediacao"], r465["flag_mfa"])),
            ("cloud-466-storage-hardening-live", (cget("/cloud/storage/buckets")["AuditNote"], r466["flag_remediacao"], r466["flag_governanca"])),
            ("cloud-467-patch-dockerfile-live", (cget("/remediacao/amostras/dockerfile")["audit_flag"], r467["flag_remediacao"], r467["flag_healthcheck"])),
            ("cloud-468-patch-k8s-live", (cget("/remediacao/amostras/k8s")["audit_flag"], r468["flag_remediacao"], r468["flag_rootfs"])),
            ("cloud-469-patch-nginx-headers-live", (cget("/remediacao/amostras/nginx")["audit_flag"], r469["flag_remediacao"], r469["flag_tokens"])),
            ("cloud-470-remediacao-integrada-boss", (cget("/cloud/boss-info")["audit_checkpoint"], r470["flag_remediacao"], r470["flag_boss"])),
            ("secarch-471-openapi-schema-live", (cget("/api/openapi.json")["info"]["x-audit-checkpoint"], r471_ok["flag_validacao"], r471_ex["flag_schema_estrito"])),
            ("secarch-472-graphql-hardening-live", (r472_1["audit_note"], r472_2["flag_depth_limit"], r472_3["data"]["perfil"]["flag_consulta"])),
            ("secarch-473-oauth2-pkce-s256-live", (cget("/api/oauth/pkce-info")["audit_checkpoint"], r473["flag_pkce"], r473["flag_state_nonce"])),
            ("secarch-474-cors-allowlist-live", (cget("/api/cors/config")["AuditNote"], r474["flag_remediacao"], r474["flag_preflight"])),
            ("secarch-475-codigo-parametrizado-live", (cget("/remediacao/amostras/python_sql")["audit_flag"], r475["flag_remediacao"], r475["flag_validacao"])),
            ("secarch-476-portao-arquitetura-boss", (cget("/secarch/boss-info")["audit_checkpoint"], r476["flag_remediacao"], r476["flag_boss"])),
        ]
        for lid, vals in cloud_api_checks:
            for fdef, val in zip(fmap[lid], vals):
                if _sha256(val) != fdef["sha256"]:
                    raise AssertionError(f"SHA-256 divergente em CloudApi {lid}/{fdef['id']}")
                validadas += 1
            labs_verificados += 1
    finally:
        srv_c.shutdown()

    # 8. Valida os 6 labs multi-container Cyber Range (477..482 -> 18 flags reais cruzando nós)
    range_expected = {
        "purple-477-range-web-siem": ("FLAG{artefato_dfir_jsonl_jq}", siem_server.CENARIOS["cenario-01-bruteforce-ssh"]["flag_regra"], siem_server.CENARIOS["cenario-01-bruteforce-ssh"]["flag_contencao"]),
        "purple-478-range-app-siem": ("FLAG{inter_login_jwt_379}", "FLAG{inter_ratelimit_429_380}", siem_server.CENARIOS["cenario-04-web-sqli-probe"]["flag_regra"]),
        "purple-479-range-linux-siem": ("FLAG{linux_authlog_spray_198_51_100_44}", linux_box_fixtures.HTTP_MANIFEST_FLAG, siem_server.CENARIOS["cenario-03-powershell-encoded"]["flag_hunting"]),
        "purple-480-range-cloud-linux": ("FLAG{linux_suid_fora_baseline_audit}", cloud_api_server.FLAGS["468_patch"], cloud_api_server.FLAGS["467_patch"]),
        "purple-481-range-web-app-siem": ("FLAG{artefato_eml_dmarc_fail_ok}", "FLAG{inter_sqlite_post_380}", siem_server.CENARIOS["cenario-02-dns-tunneling"]["flag_regra"]),
        "purple-482-range-operacao-3nos-boss": ("FLAG{linux_boss_guardiao_servidor}", siem_server.CENARIOS["cenario-06-cadeia-apt-boss"]["flag_regra"], cloud_api_server.FLAGS["470_confirm"]),
    }
    for lid, vals in range_expected.items():
        for fdef, val in zip(fmap[lid], vals):
            if _sha256(val) != fdef["sha256"]:
                raise AssertionError(f"SHA-256 divergente em CyberRange {lid}/{fdef['id']}")
            validadas += 1
        labs_verificados += 1

    # 9. Valida as 6 missões do CTF Capstone Final (561..566 -> 19 flags reais)
    capstone_expected = {
        "purple-561-capstone-forense-trio": ("FLAG{pcap_tshark_real_375}", "FLAG{png_exif_real_376}", "FLAG{zip_integridade_real_377}"),
        "purple-562-capstone-crypto-elf-stix": ("FLAG{elf_strings_real_378}", "FLAG{artefato_pem_x509_openssl}", "FLAG{artefato_stix21_bundle}"),
        "purple-563-capstone-cloud-iac-opa": ("FLAG{artefato_iac_bundle_targz}", "FLAG{artefato_opa_rego_policy}", "FLAG{artefato_azure_entra_501}"),
        "purple-564-capstone-ot-mobile-ai": ("FLAG{artefato_modbus_csv_ot}", "FLAG{artefato_android_manifest}", "FLAG{artefato_rag_acl_515}"),
        "purple-565-capstone-live-2nos": ("FLAG{inter_jwt_claim_379}", cloud_api_server.FLAGS["476_audit"], cloud_api_server.FLAGS["476_confirm"]),
        "purple-566-grand-finale-4nos-boss": ("FLAG{artefato_pki_pqc_511}", "FLAG{linux_boss_cis_hardening_ok}", siem_server.CENARIOS["cenario-05-yara-artifact"]["flag_regra"], cloud_api_server.FLAGS["470_confirm"]),
    }
    for lid, vals in capstone_expected.items():
        for fdef, val in zip(fmap[lid], vals):
            if _sha256(val) != fdef["sha256"]:
                raise AssertionError(f"SHA-256 divergente em Capstone {lid}/{fdef['id']}")
            validadas += 1
        labs_verificados += 1

    print(f"[OK] {labs_verificados} labs alvo verificados | {validadas}/{validadas} flags validadas por SHA-256 ao vivo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
