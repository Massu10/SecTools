"""
cloud_api_server.py — Motor Defensivo Cloud IAM, API/GraphQL/OAuth2 PKCE & Patch-and-Verify
(amanhecer-cloud-api-lab, porta 8089).

Ambiente 100% sintético, educacional e defensivo em stdlib Python:
- Simulador Cloud IAM & Storage: audita políticas JSON e valida correções least-privilege ao vivo.
- Patch & Verify Config Grader: valida correções reais em Dockerfile, Nginx, Kubernetes YAML e código Python seguro.
- Laboratório OpenAPI, GraphQL (profundidade/introspecção) e OAuth2 PKCE (S256 real via SHA-256).
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

PORT = int(os.getenv("CLOUD_API_PORT", "8089"))

# =============================================================================
# Flags determinísticas para Cloud 04 (465..470) e SecArch 03 (471..476)
# =============================================================================
FLAGS: dict[str, str] = {
    # Cloud 04 — Remediação Cloud IAM, Storage & Patch-and-Verify
    "465_audit": "FLAG{cloud_iam_wildcard_detectado_465}",
    "465_patch": "FLAG{cloud_iam_least_privilege_validado}",
    "465_confirm": "FLAG{cloud_iam_mfa_condicao_aplicada}",
    "466_audit": "FLAG{cloud_bucket_acl_publica_466}",
    "466_patch": "FLAG{cloud_bucket_privado_kms_ativo}",
    "466_confirm": "FLAG{cloud_bucket_versioning_logging_ok}",
    "467_audit": "FLAG{patch_dockerfile_root_latest_467}",
    "467_patch": "FLAG{patch_dockerfile_nonroot_validado}",
    "467_confirm": "FLAG{patch_dockerfile_healthcheck_ok}",
    "468_audit": "FLAG{patch_k8s_privileged_exposto_468}",
    "468_patch": "FLAG{patch_k8s_securitycontext_aprovado}",
    "468_confirm": "FLAG{patch_k8s_readonly_rootfs_ok}",
    "469_audit": "FLAG{patch_nginx_headers_ausentes_469}",
    "469_patch": "FLAG{patch_nginx_csp_hsts_validado}",
    "469_confirm": "FLAG{patch_nginx_server_tokens_off}",
    "470_audit": "FLAG{cloud_boss_trilha_config_470}",
    "470_patch": "FLAG{cloud_boss_remediacao_total_ok}",
    "470_confirm": "FLAG{cloud_boss_selo_guardiao_nuvem}",
    # SecArch 03 — API OpenAPI, GraphQL, OAuth2 PKCE & Código Seguro
    "471_audit": "FLAG{api_openapi_schema_descoberto_471}",
    "471_patch": "FLAG{api_openapi_validacao_rigida_ok}",
    "471_confirm": "FLAG{api_openapi_erros_sem_stacktrace}",
    "472_audit": "FLAG{api_graphql_introspeccao_472}",
    "472_patch": "FLAG{api_graphql_depth_limit_validado}",
    "472_confirm": "FLAG{api_graphql_consulta_segura_ok}",
    "473_audit": "FLAG{api_oauth_pkce_desafio_473}",
    "473_patch": "FLAG{api_oauth_pkce_s256_verificado}",
    "473_confirm": "FLAG{api_oauth_state_nonce_ok}",
    "474_audit": "FLAG{api_cors_wildcard_credencial_474}",
    "474_patch": "FLAG{api_cors_allowlist_estrita_ok}",
    "474_confirm": "FLAG{api_cors_preflight_blindado}",
    "475_audit": "FLAG{code_sql_concatenacao_achado_475}",
    "475_patch": "FLAG{code_sql_parametrizado_aprovado}",
    "475_confirm": "FLAG{code_validacao_entrada_ok}",
    "476_audit": "FLAG{secarch_boss_revisao_arquitetura_476}",
    "476_patch": "FLAG{secarch_boss_gate_seguranca_aprovado}",
    "476_confirm": "FLAG{secarch_boss_arquiteto_elite}",
}

# =============================================================================
# Estado sintético inicial (recriável via reset de container)
# =============================================================================
INITIAL_IAM_POLICY: dict[str, Any] = {
    "RoleName": "svc-relatorios-role",
    "AuditNote": FLAGS["465_audit"],
    "Statement": [
        {
            "Sid": "ExcessivoTemporario",
            "Effect": "Allow",
            "Action": "*",
            "Resource": "*",
            "Condition": {},
        }
    ],
    "RequisitoCorrecao": "Envie POST /cloud/iam/remediar com Action restrita a ['s3:GetObject'], Resource específico 'arn:aws:s3:::amanhecer-relatorios/*' e Condition exigindo MFA ('aws:MultiFactorAuthPresent': true).",
}

INITIAL_BUCKET_CFG: dict[str, Any] = {
    "BucketName": "amanhecer-relatorios",
    "AuditNote": FLAGS["466_audit"],
    "acl": "public-read",
    "block_public_access": False,
    "encryption": "NONE",
    "versioning": False,
    "access_logging": False,
    "RequisitoCorrecao": "Envie POST /cloud/storage/remediar com acl='private', block_public_access=true, encryption='KMS' (ou 'AES256'), versioning=true e access_logging=true.",
}

INITIAL_CORS_CFG: dict[str, Any] = {
    "Service": "amanhecer-api-gateway",
    "AuditNote": FLAGS["474_audit"],
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Credentials": True,
    "AllowedMethods": ["GET", "POST", "PUT", "DELETE"],
    "RequisitoCorrecao": "Envie POST /api/cors/remediar definindo origin exata 'https://app.amanhecer.local', allow_credentials=true e methods sem wildcard.",
}

PKCE_CHALLENGES: dict[str, dict[str, str]] = {
    "client-amanhecer-spa": {
        "expected_verifier_hint": "amanhecer-pkce-verifier-2026-secarch-473",
        "code_challenge_method": "S256",
        "audit_flag": FLAGS["473_audit"],
    }
}

# =============================================================================
# Validadores Defensivos (Patch & Verify)
# =============================================================================
def _check_list(resultados: list[tuple[str, bool, str]]) -> tuple[bool, list[dict[str, Any]]]:
    checks = [{"controle": nome, "aprovado": ok, "detalhe": msg} for nome, ok, msg in resultados]
    return all(ok for _, ok, _ in resultados), checks


def validar_remediacao_iam(payload: dict[str, Any]) -> dict[str, Any]:
    stmts = payload.get("Statement")
    if isinstance(stmts, dict):
        stmts = [stmts]
    if not isinstance(stmts, list) or not stmts:
        return {"aprovado": False, "erro": "Envie 'Statement' contendo a política corrigida."}
    s0 = stmts[0] if isinstance(stmts[0], dict) else {}
    actions = s0.get("Action")
    if isinstance(actions, str):
        actions = [actions]
    actions_norm = [str(a) for a in (actions or [])]
    resource = str(s0.get("Resource") or "")
    cond = s0.get("Condition") or {}
    cond_str = json.dumps(cond).lower()

    ok_all, checks = _check_list([
        ("sem_wildcard_action", bool(actions_norm) and "*" not in actions_norm and "s3:*" not in actions_norm, "Ações devem ser específicas (ex.: ['s3:GetObject']), sem '*'."),
        ("acao_leitura_s3", any("s3:getobject" == a.lower() for a in actions_norm), "Inclua a permissão mínima necessária 's3:GetObject'."),
        ("resource_restrito", resource != "*" and "amanhecer-relatorios" in resource, "Restrinja Resource ao ARN do bucket 'arn:aws:s3:::amanhecer-relatorios/*'."),
        ("condicao_mfa", "multifactorauthpresent" in cond_str and "true" in cond_str, "Adicione Condition exigindo 'aws:MultiFactorAuthPresent': true."),
    ])
    resp: dict[str, Any] = {"aprovado": ok_all, "checks": checks}
    if ok_all:
        resp["flag_remediacao"] = FLAGS["465_patch"]
        resp["flag_mfa"] = FLAGS["465_confirm"]
    return resp


def validar_remediacao_storage(payload: dict[str, Any]) -> dict[str, Any]:
    acl = str(payload.get("acl", "")).lower()
    bpa = payload.get("block_public_access") is True
    enc = str(payload.get("encryption", "")).upper()
    ver = payload.get("versioning") is True
    log = payload.get("access_logging") is True

    ok_all, checks = _check_list([
        ("acl_privada", acl == "private", "Defina acl='private'."),
        ("block_public_access", bpa, "Ative block_public_access=true."),
        ("criptografia_repouso", enc in ("KMS", "AES256", "SSE-KMS", "SSE-S3"), "Ative encryption='KMS' ou 'AES256'."),
        ("versioning_ativo", ver, "Ative versioning=true para recuperação contra alteração acidental."),
        ("access_logging", log, "Ative access_logging=true para trilha de auditoria."),
    ])
    resp: dict[str, Any] = {"aprovado": ok_all, "checks": checks}
    if ok_all:
        resp["flag_remediacao"] = FLAGS["466_patch"]
        resp["flag_governanca"] = FLAGS["466_confirm"]
    return resp


def validar_patch_dockerfile(texto: str) -> dict[str, Any]:
    linhas = [l.strip() for l in texto.splitlines() if l.strip() and not l.strip().startswith("#")]
    from_line = next((l for l in linhas if l.upper().startswith("FROM ")), "")
    user_lines = [l for l in linhas if l.upper().startswith("USER ")]
    has_health = any(l.upper().startswith("HEALTHCHECK ") for l in linhas)
    nao_root = any(u.split()[1].lower() not in ("root", "0", "0:0") for u in user_lines if len(u.split()) >= 2)
    tag_fixa = bool(from_line) and ":latest" not in from_line.lower() and (":" in from_line or "@" in from_line)

    ok_all, checks = _check_list([
        ("imagem_base_fixada", tag_fixa, "Fixe a versão da imagem base (evite ':latest', ex.: FROM python:3.12-slim)."),
        ("usuario_nao_root", nao_root, "Adicione instrução USER com usuário dedicado não-root (ex.: USER appuser)."),
        ("healthcheck_definido", has_health, "Inclua HEALTHCHECK para monitoramento resiliente do serviço."),
    ])
    resp: dict[str, Any] = {"aprovado": ok_all, "checks": checks}
    if ok_all:
        resp["flag_remediacao"] = FLAGS["467_patch"]
        resp["flag_healthcheck"] = FLAGS["467_confirm"]
    return resp


def validar_patch_k8s(texto: str) -> dict[str, Any]:
    low = texto.lower()
    sem_priv = "privileged: true" not in low
    non_root = bool(re.search(r"runasnonroot\s*:\s*true", low))
    no_esc = bool(re.search(r"allowprivilegeescalation\s*:\s*false", low))
    ro_fs = bool(re.search(r"readonlyrootfilesystem\s*:\s*true", low))
    drop_all = "drop:" in low and "all" in low

    ok_all, checks = _check_list([
        ("sem_privileged", sem_priv, "Remova 'privileged: true'."),
        ("run_as_non_root", non_root, "Defina 'runAsNonRoot: true'."),
        ("no_privilege_escalation", no_esc, "Defina 'allowPrivilegeEscalation: false'."),
        ("readonly_root_fs", ro_fs, "Defina 'readOnlyRootFilesystem: true'."),
        ("capabilities_drop_all", drop_all, "Adicione capabilities.drop contendo 'ALL'."),
    ])
    resp: dict[str, Any] = {"aprovado": ok_all, "checks": checks}
    if ok_all:
        resp["flag_remediacao"] = FLAGS["468_patch"]
        resp["flag_rootfs"] = FLAGS["468_confirm"]
    return resp


def validar_patch_nginx(texto: str) -> dict[str, Any]:
    low = texto.lower()
    ok_all, checks = _check_list([
        ("server_tokens_off", "server_tokens off" in low, "Desative divulgação de versão com 'server_tokens off;'."),
        ("hsts_header", "strict-transport-security" in low and "max-age=" in low, "Adicione cabeçalho Strict-Transport-Security com max-age."),
        ("csp_header", "content-security-policy" in low and "default-src" in low, "Adicione Content-Security-Policy com default-src restritivo."),
        ("x_content_type", "x-content-type-options" in low and "nosniff" in low, "Adicione X-Content-Type-Options nosniff."),
        ("x_frame_options", "x-frame-options" in low or "frame-ancestors" in low, "Proteja contra clickjacking com X-Frame-Options ou frame-ancestors."),
    ])
    resp: dict[str, Any] = {"aprovado": ok_all, "checks": checks}
    if ok_all:
        resp["flag_remediacao"] = FLAGS["469_patch"]
        resp["flag_tokens"] = FLAGS["469_confirm"]
    return resp


def validar_patch_python_sql(texto: str) -> dict[str, Any]:
    sem_fstring = not bool(re.search(r'execute\s*\(\s*f["\']', texto))
    sem_concat = not bool(re.search(r'execute\s*\([^)]*\+[^)]*\)', texto))
    usa_placeholder = bool(re.search(r'execute\s*\([^)]*(\?|%s)[^)]*,', texto))
    valida_tipo = any(k in texto for k in ("int(", "isinstance(", "isdigit(", "strip("))

    ok_all, checks = _check_list([
        ("sem_fstring_sql", sem_fstring, "Elimine interpolação f-string dentro de cursor.execute()."),
        ("sem_concatenacao_sql", sem_concat, "Elimine concatenação '+' de strings na consulta SQL."),
        ("consulta_parametrizada", usa_placeholder, "Use placeholders parametrizados (?, %s) passando tupla de parâmetros."),
        ("validacao_entrada", valida_tipo, "Valide/normalize a entrada antes da consulta (ex.: int(), isinstance(), strip())."),
    ])
    resp: dict[str, Any] = {"aprovado": ok_all, "checks": checks}
    if ok_all:
        resp["flag_remediacao"] = FLAGS["475_patch"]
        resp["flag_validacao"] = FLAGS["475_confirm"]
    return resp


def validar_remediacao_cors(payload: dict[str, Any]) -> dict[str, Any]:
    origin = str(payload.get("origin") or "").strip()
    creds = payload.get("allow_credentials") is True
    methods = payload.get("methods") or []
    methods_norm = [str(m).upper() for m in methods] if isinstance(methods, list) else []

    ok_all, checks = _check_list([
        ("sem_wildcard_origin", origin != "*" and origin.startswith("https://"), "Substitua '*' por origem HTTPS explícita."),
        ("allowlist_corporativa", origin == "https://app.amanhecer.local", "Restrinja Access-Control-Allow-Origin para 'https://app.amanhecer.local'."),
        ("credenciais_seguras", creds, "Mantenha allow_credentials=true apenas com origem exata (nunca '*')."),
        ("metodos_explicitos", bool(methods_norm) and "*" not in methods_norm and "GET" in methods_norm, "Declare métodos permitidos explicitamente sem '*'."),
    ])
    resp: dict[str, Any] = {"aprovado": ok_all, "checks": checks}
    if ok_all:
        resp["flag_remediacao"] = FLAGS["474_patch"]
        resp["flag_preflight"] = FLAGS["474_confirm"]
    return resp


def validar_boss_cloud(payload: dict[str, Any]) -> dict[str, Any]:
    iam_ok = validar_remediacao_iam(payload.get("iam") or {}).get("aprovado", False)
    st_ok = validar_remediacao_storage(payload.get("storage") or {}).get("aprovado", False)
    k8s_ok = validar_patch_k8s(str(payload.get("k8s_yaml") or "")).get("aprovado", False)
    ok_all, checks = _check_list([
        ("iam_least_privilege", iam_ok, "Política IAM corrigida com menor privilégio e MFA."),
        ("storage_privado_kms", st_ok, "Bucket privado com Block Public Access, KMS, versioning e logging."),
        ("k8s_hardening", k8s_ok, "Manifesto Kubernetes com SecurityContext endurecido."),
    ])
    resp: dict[str, Any] = {"aprovado": ok_all, "checks": checks}
    if ok_all:
        resp["flag_remediacao"] = FLAGS["470_patch"]
        resp["flag_boss"] = FLAGS["470_confirm"]
    return resp


def validar_boss_secarch(payload: dict[str, Any]) -> dict[str, Any]:
    cors_ok = validar_remediacao_cors(payload.get("cors") or {}).get("aprovado", False)
    sql_ok = validar_patch_python_sql(str(payload.get("codigo_python") or "")).get("aprovado", False)
    pkce = payload.get("pkce") or {}
    verifier = str(pkce.get("code_verifier") or "")
    challenge = str(pkce.get("code_challenge") or "")
    esperado_ch = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii") if len(verifier) >= 43 else ""
    pkce_ok = bool(esperado_ch) and esperado_ch == challenge

    ok_all, checks = _check_list([
        ("cors_estrito", cors_ok, "Política CORS restrita à origem corporativa HTTPS."),
        ("codigo_parametrizado", sql_ok, "Consulta SQL parametrizada e com validação de entrada."),
        ("oauth2_pkce_s256", pkce_ok, "Par code_verifier (>=43 chars) + code_challenge S256 matematicamente válido."),
    ])
    resp: dict[str, Any] = {"aprovado": ok_all, "checks": checks}
    if ok_all:
        resp["flag_remediacao"] = FLAGS["476_patch"]
        resp["flag_boss"] = FLAGS["476_confirm"]
    return resp


def _profundidade_graphql(query: str) -> int:
    prof = max_prof = 0
    for ch in query:
        if ch == "{":
            prof += 1
            max_prof = max(max_prof, prof)
        elif ch == "}":
            prof = max(0, prof - 1)
    return max_prof


class CloudApiHandler(BaseHTTPRequestHandler):
    server_version = "Amanhecer-CloudApi-Lab/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        return

    def _send_json(self, code: int, data: dict[str, Any], extra_headers: dict[str, str] | None = None) -> None:
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _ler_json(self) -> dict[str, Any] | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(min(length, 131072)).decode("utf-8")
            obj = json.loads(raw or "{}")
            return obj if isinstance(obj, dict) else None
        except (ValueError, json.JSONDecodeError):
            return None

    def do_GET(self) -> None:
        path = urlparse(self.path).path.rstrip("/") or "/"

        if path in ("/", "/health"):
            self._send_json(
                200,
                {
                    "servico": "Amanhecer Cloud IAM, API/GraphQL & Patch-and-Verify Lab",
                    "status": "online",
                    "porta": PORT,
                    "modulos": {
                        "cloud_iam": "GET /cloud/iam/policies | POST /cloud/iam/remediar",
                        "cloud_storage": "GET /cloud/storage/buckets | POST /cloud/storage/remediar",
                        "patch_verify": "GET /remediacao/amostras/<tipo> | POST /remediacao/validar",
                        "openapi": "GET /api/openapi.json | POST /api/v1/clientes/validar",
                        "graphql": "POST /api/graphql",
                        "oauth_pkce": "GET /api/oauth/pkce-info | POST /api/oauth/pkce-verify",
                        "cors": "GET /api/cors/config | POST /api/cors/remediar",
                        "bosses": "GET /cloud/boss-info | POST /cloud/boss/validar | GET /secarch/boss-info | POST /secarch/boss/validar",
                    },
                },
            )
            return

        if path == "/cloud/iam/policies":
            self._send_json(200, INITIAL_IAM_POLICY)
            return

        if path == "/cloud/storage/buckets":
            self._send_json(200, INITIAL_BUCKET_CFG)
            return

        if path == "/api/cors/config":
            self._send_json(200, INITIAL_CORS_CFG)
            return

        if path == "/api/oauth/pkce-info":
            self._send_json(
                200,
                {
                    "oauth_flow": "Authorization Code + PKCE (RFC 7636)",
                    "code_challenge_method": "S256",
                    "formula": "BASE64URL_NO_PAD(SHA256(code_verifier))",
                    "min_verifier_length": 43,
                    "audit_checkpoint": FLAGS["473_audit"],
                    "instrucao": "Gere um code_verifier (>=43 chars), calcule code_challenge S256 e envie para POST /api/oauth/pkce-verify com state e nonce (>=16 chars).",
                },
            )
            return

        if path == "/api/openapi.json":
            self._send_json(
                200,
                {
                    "openapi": "3.0.3",
                    "info": {
                        "title": "Amanhecer Clientes API (Auditoria Schema)",
                        "version": "1.0.0",
                        "x-audit-checkpoint": FLAGS["471_audit"],
                    },
                    "paths": {
                        "/api/v1/clientes/validar": {
                            "post": {
                                "summary": "Valida payload com schema estrito (sem campos extras e sem stacktrace)",
                                "required_fields": ["nome", "email", "plano"],
                                "allowed_planos": ["basico", "profissional"],
                                "additionalProperties": False,
                            }
                        }
                    },
                },
            )
            return

        if path.startswith("/remediacao/amostras/"):
            tipo = path.split("/remediacao/amostras/", 1)[1]
            amostras = {
                "dockerfile": {
                    "tipo": "dockerfile",
                    "audit_flag": FLAGS["467_audit"],
                    "codigo_inseguro": "FROM python:latest\nWORKDIR /app\nCOPY . /app\nCMD [\"python\", \"app.py\"]\n",
                    "objetivo": "Corrija o Dockerfile (versão fixa, USER não-root e HEALTHCHECK) e envie em POST /remediacao/validar {\"tipo\":\"dockerfile\",\"conteudo\":\"...\"}.",
                },
                "k8s": {
                    "tipo": "k8s",
                    "audit_flag": FLAGS["468_audit"],
                    "codigo_inseguro": "securityContext:\n  privileged: true\n",
                    "objetivo": "Endureça o SecurityContext (sem privileged, runAsNonRoot: true, allowPrivilegeEscalation: false, readOnlyRootFilesystem: true, capabilities drop ALL).",
                },
                "nginx": {
                    "tipo": "nginx",
                    "audit_flag": FLAGS["469_audit"],
                    "codigo_inseguro": "server {\n  listen 443 ssl;\n  server_tokens on;\n}\n",
                    "objetivo": "Adicione server_tokens off, HSTS, CSP default-src, X-Content-Type-Options nosniff e X-Frame-Options.",
                },
                "python_sql": {
                    "tipo": "python_sql",
                    "audit_flag": FLAGS["475_audit"],
                    "codigo_inseguro": "def buscar(cur, uid):\n    cur.execute(f\"SELECT * FROM contas WHERE id = {uid}\")\n",
                    "objetivo": "Reescreva usando validação de tipo (int(uid)) e consulta parametrizada cursor.execute(..., (uid,)).",
                },
            }
            item = amostras.get(tipo)
            if not item:
                self._send_json(404, {"erro": "Amostra não encontrada. Use: dockerfile, k8s, nginx ou python_sql."})
                return
            self._send_json(200, item)
            return

        if path == "/cloud/boss-info":
            self._send_json(
                200,
                {
                    "missao": "BOSS Cloud 04 — Remediação Integrada IAM + Storage + Kubernetes",
                    "audit_checkpoint": FLAGS["470_audit"],
                    "endpoint_validacao": "POST /cloud/boss/validar",
                    "formato_payload": {"iam": {"Statement": ["..."]}, "storage": {"acl": "private", "...": "..."}, "k8s_yaml": "..."},
                },
            )
            return

        if path == "/secarch/boss-info":
            self._send_json(
                200,
                {
                    "missao": "BOSS SecArch 03 — Portão de Segurança (CORS + SQL Parametrizado + OAuth2 PKCE S256)",
                    "audit_checkpoint": FLAGS["476_audit"],
                    "endpoint_validacao": "POST /secarch/boss/validar",
                    "formato_payload": {"cors": {"...": "..."}, "codigo_python": "...", "pkce": {"code_verifier": "...", "code_challenge": "..."}},
                },
            )
            return

        self._send_json(404, {"erro": "Rota não encontrada em amanhecer-cloud-api-lab."})

    def do_POST(self) -> None:
        path = urlparse(self.path).path.rstrip("/")
        payload = self._ler_json()
        if payload is None:
            self._send_json(400, {"erro": "Corpo JSON inválido."})
            return

        if path == "/cloud/iam/remediar":
            self._send_json(200, validar_remediacao_iam(payload))
            return

        if path == "/cloud/storage/remediar":
            self._send_json(200, validar_remediacao_storage(payload))
            return

        if path == "/api/cors/remediar":
            self._send_json(200, validar_remediacao_cors(payload))
            return

        if path == "/remediacao/validar":
            tipo = str(payload.get("tipo") or "").strip().lower()
            conteudo = str(payload.get("conteudo") or "")
            validadores = {
                "dockerfile": validar_patch_dockerfile,
                "k8s": validar_patch_k8s,
                "nginx": validar_patch_nginx,
                "python_sql": validar_patch_python_sql,
            }
            fn = validadores.get(tipo)
            if not fn:
                self._send_json(400, {"erro": "Tipo inválido. Use: dockerfile, k8s, nginx ou python_sql."})
                return
            self._send_json(200, fn(conteudo))
            return

        if path == "/api/v1/clientes/validar":
            permitidos = {"nome", "email", "plano"}
            extras = sorted(set(payload.keys()) - permitidos)
            if extras:
                self._send_json(
                    422,
                    {
                        "erro": "Campos não permitidos rejeitados pelo schema estrito (proteção contra Mass Assignment).",
                        "campos_rejeitados": extras,
                        "flag_schema_estrito": FLAGS["471_confirm"],
                    },
                )
                return
            nome = str(payload.get("nome") or "").strip()
            email = str(payload.get("email") or "").strip()
            plano = str(payload.get("plano") or "").strip().lower()
            if len(nome) < 2 or "@" not in email or plano not in ("basico", "profissional"):
                self._send_json(400, {"erro": "Informe nome (>=2 chars), email válido e plano ('basico' ou 'profissional')."})
                return
            self._send_json(
                200,
                {
                    "validado": True,
                    "cliente": {"nome": nome, "email": email, "plano": plano},
                    "flag_validacao": FLAGS["471_patch"],
                },
            )
            return

        if path == "/api/graphql":
            query = str(payload.get("query") or "")
            prof = _profundidade_graphql(query)
            if "__schema" in query or "__type" in query:
                self._send_json(
                    403,
                    {
                        "errors": [{"message": "Introspecção GraphQL desabilitada em produção por política defensiva."}],
                        "audit_note": FLAGS["472_audit"],
                    },
                )
                return
            if prof > 3:
                self._send_json(
                    400,
                    {
                        "errors": [{"message": f"Profundidade máxima excedida ({prof} > 3) — proteção contra DoS em GraphQL ativa."}],
                        "flag_depth_limit": FLAGS["472_patch"],
                    },
                )
                return
            if "perfil" in query and prof >= 1:
                self._send_json(
                    200,
                    {
                        "data": {
                            "perfil": {
                                "operador": "analista",
                                "escopo": "read:auditoria",
                                "flag_consulta": FLAGS["472_confirm"],
                            }
                        }
                    },
                )
                return
            self._send_json(400, {"errors": [{"message": "Envie uma query GraphQL válida (ex.: '{ perfil { operador } }', '__schema' ou profundidade > 3)."}]})
            return

        if path == "/api/oauth/pkce-verify":
            verifier = str(payload.get("code_verifier") or "")
            challenge = str(payload.get("code_challenge") or "")
            state = str(payload.get("state") or "")
            nonce = str(payload.get("nonce") or "")
            if len(verifier) < 43:
                self._send_json(400, {"valido": False, "erro": "RFC 7636 exige code_verifier com pelo menos 43 caracteres."})
                return
            calculado = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")
            if calculado != challenge:
                self._send_json(400, {"valido": False, "erro": "code_challenge não corresponde a BASE64URL_NO_PAD(SHA256(code_verifier))."})
                return
            out: dict[str, Any] = {
                "valido": True,
                "metodo": "S256",
                "flag_pkce": FLAGS["473_patch"],
            }
            if len(state) >= 16 and len(nonce) >= 16:
                out["protecao_csrf_replay"] = True
                out["flag_state_nonce"] = FLAGS["473_confirm"]
            else:
                out["dica"] = "Inclua também 'state' e 'nonce' com >= 16 caracteres para confirmar proteção contra CSRF e replay."
            self._send_json(200, out)
            return

        if path == "/cloud/boss/validar":
            self._send_json(200, validar_boss_cloud(payload))
            return

        if path == "/secarch/boss/validar":
            self._send_json(200, validar_boss_secarch(payload))
            return

        self._send_json(404, {"erro": "Endpoint POST não encontrado em amanhecer-cloud-api-lab."})


def main() -> None:
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), CloudApiHandler)
    print(f"[amanhecer-cloud-api-lab] Motor Cloud IAM / API / Patch-and-Verify escutando na porta {PORT}...", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
