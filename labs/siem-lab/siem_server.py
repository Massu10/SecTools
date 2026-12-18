"""
siem_server.py — Motor Blue Team SIEM & Detection Engineering (amanhecer-siem-lab, porta 8087).

Ambiente 100% sintético e educacional para engenharia de detecção defensiva:
- Serve datasets reais de telemetria JSONL (SSH, DNS, Sysmon/PowerShell, Web WAF, YARA/Amostras, Correlação APT).
- Avalia regras Sigma/filtros/padrões YARA ao vivo via POST /api/validar-regra calculando TP, FP, TN, FN, Precision e Recall.
- Valida extração de IOCs reais via GET /api/contencao/<cenario>?ioc=<valor>.
"""

from __future__ import annotations

import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

PORT = int(os.getenv("SIEM_PORT", "8087"))

# =============================================================================
# Datasets sintéticos rotulados (malicious: True/False) + Flags determinísticas
# =============================================================================
CENARIOS: dict[str, dict[str, Any]] = {
    "cenario-01-bruteforce-ssh": {
        "titulo": "Triagem & Detecção de Força Bruta SSH",
        "ioc_esperado": "198.51.100.77",
        "flag_hunting": "FLAG{siem_ssh_spray_198_51_100_77}",
        "flag_regra": "FLAG{siem_regra_ssh_precision_100}",
        "flag_contencao": "FLAG{siem_contencao_ip_bloqueado_77}",
        "dica_regra": "Filtre eventos com event_type='ssh_auth_fail' e src_ip='198.51.100.77' (ou reason='invalid_password' + tentativas repetidas) sem disparar em logins válidos.",
        "eventos": [
            {"id": "ev-101", "ts": "2026-12-18T08:01:02Z", "host": "bastion-01", "event_type": "ssh_auth_ok", "user": "deploy", "src_ip": "10.10.2.15", "reason": "publickey", "malicious": False},
            {"id": "ev-102", "ts": "2026-12-18T08:02:11Z", "host": "bastion-01", "event_type": "ssh_auth_ok", "user": "ops", "src_ip": "10.10.2.21", "reason": "publickey", "malicious": False},
            {"id": "ev-103", "ts": "2026-12-18T08:04:00Z", "host": "bastion-01", "event_type": "ssh_auth_fail", "user": "ops", "src_ip": "10.10.2.21", "reason": "key_timeout", "malicious": False},
            {"id": "ev-104", "ts": "2026-12-18T08:05:10Z", "host": "bastion-01", "event_type": "ssh_auth_fail", "user": "admin", "src_ip": "198.51.100.77", "reason": "invalid_password", "attempts": 14, "note": "alerta_triagem: FLAG{siem_ssh_spray_198_51_100_77}", "malicious": True},
            {"id": "ev-105", "ts": "2026-12-18T08:05:13Z", "host": "bastion-01", "event_type": "ssh_auth_fail", "user": "root", "src_ip": "198.51.100.77", "reason": "invalid_password", "attempts": 29, "malicious": True},
            {"id": "ev-106", "ts": "2026-12-18T08:05:16Z", "host": "bastion-01", "event_type": "ssh_auth_fail", "user": "backup", "src_ip": "198.51.100.77", "reason": "invalid_password", "attempts": 45, "malicious": True},
            {"id": "ev-107", "ts": "2026-12-18T08:06:00Z", "host": "app-02", "event_type": "sudo_exec", "user": "deploy", "src_ip": "10.10.2.15", "cmd": "systemctl status nginx", "malicious": False},
            {"id": "ev-108", "ts": "2026-12-18T08:07:20Z", "host": "bastion-01", "event_type": "ssh_auth_ok", "user": "monitor", "src_ip": "10.10.2.50", "reason": "publickey", "malicious": False},
        ],
    },
    "cenario-02-dns-tunneling": {
        "titulo": "Caça a Exfiltração & Tunneling via DNS",
        "ioc_esperado": "cdn-sync.telemetry-lab.invalid",
        "flag_hunting": "FLAG{siem_dns_tunnel_entropia_alta}",
        "flag_regra": "FLAG{siem_regra_dns_exfil_detectada}",
        "flag_contencao": "FLAG{siem_sinkhole_dominio_dns_ok}",
        "dica_regra": "Detecte consultas TXT com domínio contendo 'telemetry-lab.invalid' ou query_type='TXT' com label_len alto, ignorando registros SPF/DMARC corporativos.",
        "eventos": [
            {"id": "dns-201", "ts": "2026-12-18T09:10:01Z", "host": "ws-fin-04", "query_type": "A", "domain": "intranet.amanhecer.local", "label_len": 8, "malicious": False},
            {"id": "dns-202", "ts": "2026-12-18T09:10:05Z", "host": "mail-gw-01", "query_type": "TXT", "domain": "_dmarc.amanhecer.local", "label_len": 6, "malicious": False},
            {"id": "dns-203", "ts": "2026-12-18T09:10:09Z", "host": "ws-dev-09", "query_type": "AAAA", "domain": "packages.debian.org", "label_len": 8, "malicious": False},
            {"id": "dns-204", "ts": "2026-12-18T09:11:12Z", "host": "ws-fin-04", "query_type": "TXT", "domain": "a9f8c7d6e543210987654321.cdn-sync.telemetry-lab.invalid", "label_len": 56, "evidence": "FLAG{siem_dns_tunnel_entropia_alta}", "malicious": True},
            {"id": "dns-205", "ts": "2026-12-18T09:11:14Z", "host": "ws-fin-04", "query_type": "TXT", "domain": "b8e7d6c5f432109876543210.cdn-sync.telemetry-lab.invalid", "label_len": 56, "malicious": True},
            {"id": "dns-206", "ts": "2026-12-18T09:11:16Z", "host": "ws-fin-04", "query_type": "TXT", "domain": "c7d6e5f4a321098765432109.cdn-sync.telemetry-lab.invalid", "label_len": 56, "malicious": True},
            {"id": "dns-207", "ts": "2026-12-18T09:12:00Z", "host": "mail-gw-01", "query_type": "TXT", "domain": "amanhecer.local", "label_len": 9, "malicious": False},
        ],
    },
    "cenario-03-powershell-encoded": {
        "titulo": "Detecção Sysmon: PowerShell Ofuscado via Macro",
        "ioc_esperado": "WINWORD.EXE",
        "flag_hunting": "FLAG{siem_sysmon_parent_winword_ps}",
        "flag_regra": "FLAG{siem_regra_sigma_encodedcommand}",
        "flag_contencao": "FLAG{siem_isolamento_endpoint_ws12}",
        "dica_regra": "Combine parent_image='WINWORD.EXE' com image='powershell.exe' ou cmdline contendo '-EncodedCommand' sem alertar scripts assinados do TI.",
        "eventos": [
            {"id": "sys-301", "ts": "2026-12-18T10:00:11Z", "host": "ws-ti-01", "event_id": 1, "parent_image": "explorer.exe", "image": "powershell.exe", "cmdline": "powershell.exe -File C:\\Scripts\\inventario_assinado.ps1", "malicious": False},
            {"id": "sys-302", "ts": "2026-12-18T10:01:02Z", "host": "ws-rh-02", "event_id": 1, "parent_image": "explorer.exe", "image": "WINWORD.EXE", "cmdline": "WINWORD.EXE /n relatorio_ferias.docx", "malicious": False},
            {"id": "sys-303", "ts": "2026-12-18T10:02:19Z", "host": "ws-fin-12", "event_id": 1, "parent_image": "WINWORD.EXE", "image": "powershell.exe", "cmdline": "powershell.exe -NoP -W Hidden -EncodedCommand SQBFAFgAIAAoAG4AZQB3AC0AbwBiAGoAZQBjAHQAKQA=", "alert_tag": "FLAG{siem_sysmon_parent_winword_ps}", "malicious": True},
            {"id": "sys-304", "ts": "2026-12-18T10:02:23Z", "host": "ws-fin-12", "event_id": 1, "parent_image": "WINWORD.EXE", "image": "powershell.exe", "cmdline": "powershell.exe -EncodedCommand RwBlAHQALQBQAHIAbwBjAGUAcwBzAA==", "malicious": True},
            {"id": "sys-305", "ts": "2026-12-18T10:03:00Z", "host": "srv-backup-01", "event_id": 1, "parent_image": "services.exe", "image": "powershell.exe", "cmdline": "powershell.exe -File C:\\Backup\\sync_diario.ps1", "malicious": False},
            {"id": "sys-306", "ts": "2026-12-18T10:04:15Z", "host": "ws-dev-03", "event_id": 1, "parent_image": "Code.exe", "image": "pwsh.exe", "cmdline": "pwsh.exe -Command pytest", "malicious": False},
        ],
    },
    "cenario-04-web-sqli-probe": {
        "titulo": "Engenharia de Regras WAF: Sondagem SQLi em API",
        "ioc_esperado": "/api/v1/orders",
        "flag_hunting": "FLAG{siem_waf_sqli_probe_orders}",
        "flag_regra": "FLAG{siem_regra_waf_zero_falso_pos}",
        "flag_contencao": "FLAG{siem_waf_rota_blindada_orders}",
        "dica_regra": "Filtre path='/api/v1/orders' com query contendo 'UNION SELECT' ou status=500 e pattern suspeito, sem bloquear buscas legítimas contendo a palavra 'union' no blog.",
        "eventos": [
            {"id": "web-401", "ts": "2026-12-18T11:00:01Z", "path": "/blog/credit-union-security", "method": "GET", "query": "lang=pt", "status": 200, "src_ip": "192.0.2.10", "malicious": False},
            {"id": "web-402", "ts": "2026-12-18T11:00:05Z", "path": "/api/v1/orders", "method": "GET", "query": "id=4021", "status": 200, "src_ip": "192.0.2.11", "malicious": False},
            {"id": "web-403", "ts": "2026-12-18T11:00:12Z", "path": "/api/v1/orders", "method": "GET", "query": "id=1' UNION SELECT username,hash FROM users--", "status": 500, "src_ip": "203.0.113.88", "waf_note": "FLAG{siem_waf_sqli_probe_orders}", "malicious": True},
            {"id": "web-404", "ts": "2026-12-18T11:00:14Z", "path": "/api/v1/orders", "method": "GET", "query": "id=2' UNION SELECT table_name FROM information_schema--", "status": 500, "src_ip": "203.0.113.88", "malicious": True},
            {"id": "web-405", "ts": "2026-12-18T11:00:19Z", "path": "/api/v1/orders", "method": "GET", "query": "id=4022", "status": 200, "src_ip": "192.0.2.12", "malicious": False},
            {"id": "web-406", "ts": "2026-12-18T11:01:02Z", "path": "/api/v1/health", "method": "GET", "query": "", "status": 200, "src_ip": "10.0.0.5", "malicious": False},
        ],
    },
    "cenario-05-yara-artifact": {
        "titulo": "Assinatura YARA Defensiva: Triagem de Scripts Suspeitos",
        "ioc_esperado": "X-AMNH-BEACON-V2",
        "flag_hunting": "FLAG{siem_yara_marcador_beacon_v2}",
        "flag_regra": "FLAG{siem_yara_assinatura_cirurgica}",
        "flag_contencao": "FLAG{siem_yara_quarentena_amostras}",
        "dica_regra": "Use all_of com marcadores exclusivos presentes nos artefatos maliciosos sintéticos (ex: 'X-AMNH-BEACON-V2' e 'stage_dropper_sim') evitando scripts de backup legítimos.",
        "eventos": [
            {"id": "yar-501", "filename": "backup_db.sh", "content": "#!/bin/bash\npg_dump prod > /backups/db.sql\ncurl -s https://status.amanhecer.local/ok", "malicious": False},
            {"id": "yar-502", "filename": "healthcheck.py", "content": "import urllib.request\nprint(urllib.request.urlopen('http://127.0.0.1:8080/health').status)", "malicious": False},
            {"id": "yar-503", "filename": "sample_a.txt", "content": "Header: X-AMNH-BEACON-V2\nMarker: stage_dropper_sim\nTrace: FLAG{siem_yara_marcador_beacon_v2}", "malicious": True},
            {"id": "yar-504", "filename": "sample_b.txt", "content": "Header: X-AMNH-BEACON-V2\nMarker: stage_dropper_sim\nInterval: 30s", "malicious": True},
            {"id": "yar-505", "filename": "sample_c.txt", "content": "Header: X-AMNH-BEACON-V2\nMarker: stage_dropper_sim\nProfile: jitter_low", "malicious": True},
            {"id": "yar-506", "filename": "doc_yara_notes.txt", "content": "Nota de aula: mencionei stage_dropper_sim apenas como exemplo sem header de beacon.", "malicious": False},
            {"id": "yar-507", "filename": "monitor_tls.py", "content": "import ssl\nprint('TLS 1.3 OK')", "malicious": False},
        ],
    },
    "cenario-06-cadeia-apt-boss": {
        "titulo": "BOSS SIEM: Correlação Multi-Estágio (Acesso → Persistência → Beacon)",
        "ioc_esperado": "svc-updater-shadow",
        "flag_hunting": "FLAG{siem_boss_apt_cadeia_correlacionada}",
        "flag_regra": "FLAG{siem_boss_regra_deteccao_elite}",
        "flag_contencao": "FLAG{siem_boss_erradicacao_completa}",
        "dica_regra": "Correlacione o ator através do marcador comum da cadeia (actor_tag='SHADOW-OPS-9' ou service='svc-updater-shadow' / host='srv-core-07' com severity='high').",
        "eventos": [
            {"id": "apt-601", "ts": "2026-12-18T12:00:01Z", "host": "srv-core-07", "stage": "normal", "severity": "info", "service": "systemd-journald", "msg": "Rotação de logs concluída", "malicious": False},
            {"id": "apt-602", "ts": "2026-12-18T12:05:10Z", "host": "srv-core-07", "stage": "initial_access", "severity": "high", "actor_tag": "SHADOW-OPS-9", "service": "svc-updater-shadow", "msg": "Login anômalo seguido de criação de serviço svc-updater-shadow | FLAG{siem_boss_apt_cadeia_correlacionada}", "malicious": True},
            {"id": "apt-603", "ts": "2026-12-18T12:05:40Z", "host": "srv-core-07", "stage": "persistence", "severity": "high", "actor_tag": "SHADOW-OPS-9", "service": "svc-updater-shadow", "msg": "Unit systemd persistente registrada para svc-updater-shadow", "malicious": True},
            {"id": "apt-604", "ts": "2026-12-18T12:06:15Z", "host": "srv-core-07", "stage": "c2_beacon", "severity": "high", "actor_tag": "SHADOW-OPS-9", "service": "svc-updater-shadow", "msg": "Beacon periódico saindo de svc-updater-shadow para 198.51.100.200", "malicious": True},
            {"id": "apt-605", "ts": "2026-12-18T12:07:00Z", "host": "srv-core-08", "stage": "normal", "severity": "medium", "service": "apt-daily", "msg": "Atualização agendada de pacotes Debian", "malicious": False},
            {"id": "apt-606", "ts": "2026-12-18T12:08:00Z", "host": "srv-core-07", "stage": "normal", "severity": "info", "service": "nginx", "msg": "Reload gracioso de configuração TLS", "malicious": False},
        ],
    },
}


def _evento_como_texto(ev: dict[str, Any]) -> str:
    return json.dumps({k: v for k, v in ev.items() if k != "malicious"}, ensure_ascii=False).lower()


def avaliar_regra(cenario_id: str, regra: dict[str, Any]) -> dict[str, Any]:
    """
    Avalia regra de detecção defensiva (estilo Sigma/YARA JSON) contra o dataset rotulado.
    Suporta:
      - fields / filtros: {campo: valor_ou_substring} (todos devem casar)
      - all_of: [lista de substrings que TODAS devem aparecer no evento]
      - any_of: [lista de substrings onde PELO MENOS UMA deve aparecer]
      - not_contains: [substrings de exclusão para cortar falsos positivos]
      - regex: expressão regular opcional aplicada ao evento serializado
      - contem / contains: string única conveniente
    """
    cen = CENARIOS.get(cenario_id)
    if not cen:
        return {"erro": "Cenário SIEM não encontrado."}

    filtros = regra.get("fields") or regra.get("filtros") or {}
    all_of = list(regra.get("all_of") or [])
    any_of = list(regra.get("any_of") or [])
    not_contains = list(regra.get("not_contains") or [])
    regex_pat = str(regra.get("regex") or "").strip()
    contem = str(regra.get("contem") or regra.get("contains") or "").strip()
    if contem:
        all_of.append(contem)

    if not filtros and not all_of and not any_of and not regex_pat:
        return {"erro": "Informe ao menos um critério na regra: 'filtros'/'fields', 'all_of', 'any_of', 'contem' ou 'regex'."}

    compiled_rx = None
    if regex_pat:
        try:
            compiled_rx = re.compile(regex_pat, re.IGNORECASE)
        except re.error as exc:
            return {"erro": f"Regex inválida: {exc}"}

    tp = fp = tn = fn = 0
    matched_ids: list[str] = []
    for ev in cen["eventos"]:
        texto = _evento_como_texto(ev)
        casou = True

        if isinstance(filtros, dict) and filtros:
            for k, v in filtros.items():
                if k == "malicious":
                    casou = False
                    break
                ev_val = str(ev.get(k, "")).lower()
                if str(v).lower() not in ev_val:
                    casou = False
                    break

        if casou and all_of:
            if not all(str(s).lower() in texto for s in all_of):
                casou = False

        if casou and any_of:
            if not any(str(s).lower() in texto for s in any_of):
                casou = False

        if casou and compiled_rx is not None:
            if not compiled_rx.search(texto):
                casou = False

        if casou and not_contains:
            if any(str(s).lower() in texto for s in not_contains):
                casou = False

        if casou:
            matched_ids.append(ev["id"])

        real_mal = bool(ev.get("malicious"))
        if casou and real_mal:
            tp += 1
        elif casou and not real_mal:
            fp += 1
        elif not casou and real_mal:
            fn += 1
        else:
            tn += 1

    precision = round((tp / (tp + fp)) * 100, 1) if (tp + fp) > 0 else 0.0
    recall = round((tp / (tp + fn)) * 100, 1) if (tp + fn) > 0 else 0.0
    aprovada = (recall == 100.0) and (precision >= 90.0)

    out: dict[str, Any] = {
        "cenario": cenario_id,
        "aprovada": aprovada,
        "metricas": {
            "true_positives": tp,
            "false_positives": fp,
            "true_negatives": tn,
            "false_negatives": fn,
            "precision_pct": precision,
            "recall_pct": recall,
        },
        "eventos_detectados": matched_ids,
        "feedback": (
            "Regra aprovada com precisão cirúrgica! Flag de engenharia de detecção liberada."
            if aprovada
            else (
                "Regra com falsos positivos (Precision < 90%) ou incidentes perdidos (Recall < 100%). "
                + cen["dica_regra"]
            )
        ),
    }
    if aprovada:
        out["flag"] = cen["flag_regra"]
    return out


class SiemHandler(BaseHTTPRequestHandler):
    server_version = "Amanhecer-SIEM-Lab/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        return

    def _send_json(self, code: int, data: dict[str, Any]) -> None:
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_text(self, code: int, text: str, content_type: str = "text/plain; charset=utf-8") -> None:
        body = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        qs = parse_qs(parsed.query)

        if path in ("/", "/health", "/api/cenarios"):
            self._send_json(
                200,
                {
                    "servico": "Amanhecer Blue Team SIEM & Detection Lab",
                    "status": "online",
                    "porta": PORT,
                    "endpoints": {
                        "listar_cenarios": "GET /api/cenarios",
                        "baixar_logs_jsonl": "GET /api/logs/<cenario>",
                        "validar_regra": "POST /api/validar-regra  JSON: {\"cenario\":\"...\",\"regra\":{\"filtros\":{...},\"all_of\":[...],\"not_contains\":[...]}}",
                        "validar_contencao": "GET /api/contencao/<cenario>?ioc=<valor>",
                    },
                    "cenarios": [
                        {
                            "id": cid,
                            "titulo": c["titulo"],
                            "total_eventos": len(c["eventos"]),
                            "dica_regra": c["dica_regra"],
                        }
                        for cid, c in CENARIOS.items()
                    ],
                },
            )
            return

        if path.startswith("/api/logs/"):
            cid = path.split("/api/logs/", 1)[1]
            cen = CENARIOS.get(cid)
            if not cen:
                self._send_json(404, {"erro": "Cenário não encontrado."})
                return
            linhas = [
                json.dumps({k: v for k, v in ev.items() if k != "malicious"}, ensure_ascii=False)
                for ev in cen["eventos"]
            ]
            self._send_text(200, "\n".join(linhas) + "\n", content_type="application/x-ndjson; charset=utf-8")
            return

        if path.startswith("/api/contencao/"):
            cid = path.split("/api/contencao/", 1)[1]
            cen = CENARIOS.get(cid)
            if not cen:
                self._send_json(404, {"erro": "Cenário não encontrado."})
                return
            ioc = (qs.get("ioc") or [""])[0].strip()
            esperado = str(cen["ioc_esperado"]).strip()
            if ioc.lower() == esperado.lower():
                self._send_json(
                    200,
                    {
                        "cenario": cid,
                        "contencao_validada": True,
                        "ioc_confirmado": esperado,
                        "mensagem": "IOC confirmado! Regra de contenção aplicada no playbook defensivo.",
                        "flag": cen["flag_contencao"],
                    },
                )
            else:
                self._send_json(
                    400,
                    {
                        "cenario": cid,
                        "contencao_validada": False,
                        "mensagem": "IOC incorreto ou ausente. Analise os logs em /api/logs/" + cid + " e passe ?ioc=<valor_exato>.",
                    },
                )
            return

        self._send_json(404, {"erro": "Endpoint SIEM não encontrado."})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/")
        if path != "/api/validar-regra":
            self._send_json(404, {"erro": "Endpoint POST não encontrado."})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(min(length, 65536)).decode("utf-8")
            payload = json.loads(raw or "{}")
        except (ValueError, json.JSONDecodeError):
            self._send_json(400, {"erro": "JSON inválido no corpo da requisição."})
            return

        cenario_id = str(payload.get("cenario") or "").strip()
        regra = payload.get("regra")
        if not isinstance(regra, dict):
            self._send_json(400, {"erro": "Campo 'regra' deve ser um objeto JSON com critérios (filtros, all_of, any_of, contem, not_contains, regex)."})
            return

        resultado = avaliar_regra(cenario_id, regra)
        if "erro" in resultado:
            self._send_json(400, resultado)
            return
        self._send_json(200, resultado)


def main() -> None:
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), SiemHandler)
    print(f"[amanhecer-siem-lab] Motor Blue Team SIEM escutando na porta {PORT}...", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
