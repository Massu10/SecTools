#!/usr/bin/env python3
"""
servidor_web_labs.py — Servidor web interno isolado da Amanhecer Labs (porta 8085/tcp).

Disponibiliza páginas HTML, arquivos estáticos de inspeção (robots.txt, sitemap.xml,
security.txt), cabeçalhos HTTP didáticos, cookies de treino e endpoints JSON fictícios
exclusivamente na rede isolada Docker (127.0.0.1:8085 / web-labs:8085) para estudo de
inspeção web e boas práticas defensivas.
"""

from __future__ import annotations

import argparse
import base64
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

def _b64(texto: str) -> str:
    return base64.b64encode(texto.encode("utf-8")).decode("ascii")


def _b64url(obj: dict[str, Any]) -> str:
    bruto = json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return base64.urlsafe_b64encode(bruto).decode("ascii").rstrip("=")


def _hex(texto: str) -> str:
    return texto.encode("utf-8").hex()


# Rotas didáticas temáticas por categoria de análise web (100% read-only e sintéticas)
PAGINAS_HTML: dict[str, dict[str, Any]] = {
    "/": {
        "titulo": "Intranet Amanhecer — Portal de Laboratórios Web",
        "headers": {
            "Server": "Amanhecer-WebLab/2.1",
            "X-Powered-By": "Python-LabHTTP",
            "X-Lab-Hint": "Inspecione /robots.txt, /sitemap.xml e /.well-known/security.txt",
        },
        "body": """
        <h1>Intranet Corporativa Fictícia — Amanhecer Web Labs</h1>
        <p>Ambiente isolado na rede local para praticar inspeção de páginas web, cabeçalhos HTTP, cookies e APIs.</p>
        <!-- Nota de manutencao: verificar /portal-avisos/ e /api/v1/status -->
        <ul>
          <li><a href="/webmail/">Amanhecer Mail — Webmail Interno Fictício</a></li>
          <li><a href="/portal-avisos/">Portal de Avisos Internos</a></li>
          <li><a href="/headers-audit/">Auditoria de Cabeçalhos HTTP</a></li>
          <li><a href="/cookies-demo/">Painel de Sessão & Cookies</a></li>
          <li><a href="/api-docs/">Documentação Interna da API</a></li>
          <li><a href="/changelog/">Changelog & Versões</a></li>
          <li><a href="/diretorio-equipe/">Diretório da Equipe Fictícia</a></li>
          <li><a href="/status-monitor/">Painel de Healthcheck & Métricas</a></li>
        </ul>
        """,
    },
    "/portal-avisos/": {
        "titulo": "Portal de Avisos Internos",
        "headers": {"Server": "Amanhecer-Portal/1.4", "X-Internal-Env": "staging"},
        "body": """
        <h1>Portal de Avisos — Ambiente Staging</h1>
        <p>Aviso #104: Manutenção programada no servidor de relatórios internos.</p>
        <!-- TODO dev: remover /backup-publico/ e /config-exemplo.json antes de publicar -->
        <p>Consulte também <a href="/manutencao/">página de manutenção</a> e <a href="/robots.txt">robots.txt</a>.</p>
        """,
    },
    "/manutencao/": {
        "titulo": "Página de Manutenção",
        "headers": {"Server": "Amanhecer-Portal/1.4", "Cache-Control": "public, max-age=3600"},
        "body": """
        <h1>Sistema em Manutenção Programada</h1>
        <p>Contato técnico fictício: suporte@amanhecer.local</p>
        <!-- Build tag: release-2026.12-internal -->
        """,
    },
    "/backup-publico/": {
        "titulo": "Índice de /backup-publico/",
        "headers": {"Server": "Amanhecer-Portal/1.4"},
        "body": """
        <h1>Index of /backup-publico/</h1>
        <p>Exemplo didático de listagem de diretório habilitada indevidamente.</p>
        <ul>
          <li><a href="/config-exemplo.json">config-exemplo.json</a></li>
          <li><a href="/logs-acesso.txt">logs-acesso.txt</a></li>
          <li><a href="/app.js.map">app.js.map</a></li>
        </ul>
        """,
    },
    "/headers-audit/": {
        "titulo": "Auditoria de Cabeçalhos HTTP",
        "headers": {
            "Server": "LegacyWeb/0.9",
            "X-Powered-By": "DemoFramework/3.2",
            "Access-Control-Allow-Origin": "*",
        },
        "body": """
        <h1>Laboratório de Cabeçalhos HTTP</h1>
        <p>Inspecione os cabeçalhos desta resposta com <code>curl -i</code> ou DevTools (aba Network).</p>
        <p>Observe quais cabeçalhos recomendados estão ausentes: CSP, HSTS, X-Frame-Options, X-Content-Type-Options e Referrer-Policy.</p>
        """,
    },
    "/cookies-demo/": {
        "titulo": "Sessão & Cookies",
        "headers": {
            "Set-Cookie": "lab_sessao=demo_token_sem_flags_2026; Path=/",
            "X-Token-Demo": (
                base64.urlsafe_b64encode(b'{"alg":"HS256","typ":"JWT"}').decode().rstrip("=")
                + "."
                + base64.urlsafe_b64encode(
                    b'{"sub":"analista_demo","role":"leitura","env":"lab-isolado"}'
                ).decode().rstrip("=")
                + ".assinatura_simulada"
            ),
        },
        "body": """
        <h1>Inspeção de Cookies e JWT</h1>
        <p>Esta página emite um cookie didático sem <code>HttpOnly</code>, <code>Secure</code> ou <code>SameSite</code> e um JWT simulado no cabeçalho <code>X-Token-Demo</code>.</p>
        """,
    },
    "/api-docs/": {
        "titulo": "Documentação Interna da API",
        "headers": {"X-API-Version": "v1-beta"},
        "body": """
        <h1>Endpoints da API Interna (Laboratório)</h1>
        <ul>
          <li><code>GET /api/v1/status</code> — Status dos microserviços fictícios</li>
          <li><code>GET /api/v1/catalogo</code> — Lista de ativos de treino</li>
          <li><code>GET /api/v1/auditoria</code> — Resumo de cabeçalhos e políticas</li>
          <li><code>GET /metrics</code> — Métricas operacionais expostas</li>
        </ul>
        """,
    },
    "/changelog/": {
        "titulo": "Changelog Interno",
        "headers": {"X-Build-Commit": "lab-rev-42"},
        "body": """
        <h1>Histórico de Versões — Intranet Fictícia</h1>
        <ul>
          <li><b>v2.1:</b> Adicionada rota <code>/status-monitor/</code> e feed <code>/feed.xml</code>.</li>
          <li><b>v2.0:</b> Migração parcial para API v1; rota antiga <code>/api/v0/legado</code> mantida temporariamente.</li>
          <li><b>v1.4:</b> Inclusão do <code>/.well-known/security.txt</code>.</li>
        </ul>
        """,
    },
    "/diretorio-equipe/": {
        "titulo": "Diretório da Equipe Fictícia",
        "headers": {"X-Department": "SecOps-Lab"},
        "body": """
        <h1>Equipe Operacional (Dados Fictícios)</h1>
        <ul>
          <li><b>clara.mendes</b> — Coordenação de Infraestrutura (<code>clara.mendes@amanhecer.local</code>)</li>
          <li><b>lucas.prado</b> — Engenharia Web (<code>lucas.prado@amanhecer.local</code>)</li>
          <li><b>svc_monitor</b> — Conta de serviço legada (revisão pendente)</li>
        </ul>
        """,
    },
    "/status-monitor/": {
        "titulo": "Healthcheck & Monitoramento",
        "headers": {"X-Upstream-Host": "web-labs.amanhecer.internal"},
        "body": """
        <h1>Monitor de Saúde — Rede Interna</h1>
        <p>Verifique também <code>/metrics</code> e <code>/api/v1/status</code> para observar exposição excessiva de telemetria.</p>
        """,
    },
}

ROTAS_TEXTO: dict[str, tuple[str, str]] = {
    "/robots.txt": (
        "text/plain; charset=utf-8",
        "User-agent: *\nDisallow: /backup-publico/\nDisallow: /config-exemplo.json\nDisallow: /api/v0/legado\nSitemap: /sitemap.xml\n",
    ),
    "/sitemap.xml": (
        "application/xml; charset=utf-8",
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url><loc>http://web-labs:8085/</loc></url>\n"
        "  <url><loc>http://web-labs:8085/portal-avisos/</loc></url>\n"
        "  <url><loc>http://web-labs:8085/headers-audit/</loc></url>\n"
        "  <url><loc>http://web-labs:8085/cookies-demo/</loc></url>\n"
        "  <url><loc>http://web-labs:8085/api-docs/</loc></url>\n"
        "  <url><loc>http://web-labs:8085/changelog/</loc></url>\n"
        "  <url><loc>http://web-labs:8085/diretorio-equipe/</loc></url>\n"
        "</urlset>\n",
    ),
    "/.well-known/security.txt": (
        "text/plain; charset=utf-8",
        "Contact: mailto:security@amanhecer.local\nPreferred-Languages: pt-BR, en\nPolicy: http://web-labs:8085/headers-audit/\n",
    ),
    "/config-exemplo.json": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "ambiente": "staging-simulado",
                "debug_ativo": True,
                "dominio_interno": "amanhecer.local",
                "observacao": "Nunca exponha arquivos de configuração ou flags de debug em diretórios públicos.",
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/app.js.map": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "version": 3,
                "file": "app.bundle.js",
                "sources": ["src/internal/adminRoutes.js", "src/internal/apiClient.js"],
                "observacao": "Source maps publicados em produção revelam a estrutura interna do código-fonte.",
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/logs-acesso.txt": (
        "text/plain; charset=utf-8",
        '172.29.0.10 - - [17/Dec/2026:02:14:01 +0000] "GET /portal-avisos/ HTTP/1.1" 200 512\n'
        '172.29.0.10 - - [17/Dec/2026:02:14:05 +0000] "GET /backup-publico/ HTTP/1.1" 200 410\n'
        '172.29.0.10 - - [17/Dec/2026:02:14:12 +0000] "GET /api/v0/legado HTTP/1.1" 401 98\n'
        '172.29.0.10 - - [17/Dec/2026:02:15:00 +0000] "GET /metrics HTTP/1.1" 200 320\n',
    ),
    "/metrics": (
        "text/plain; charset=utf-8",
        "# HELP amanhecer_http_requests_total Total de requisicoes no lab\n"
        'amanhecer_http_requests_total{env="staging",service="web-labs"} 142\n'
        'amanhecer_legacy_accounts_active{account="svc_monitor"} 1\n',
    ),
    "/feed.xml": (
        "application/xml; charset=utf-8",
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Amanhecer Intranet Feed</title>'
        "<item><title>Revisão trimestral de cabeçalhos TLS e CSP</title><description>Auditoria interna concluída em staging.</description></item>"
        "</channel></rss>\n",
    ),
    "/api/v1/status": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "servico": "amanhecer-web-labs",
                "status": "online",
                "rede": "isolada-docker",
                "endpoints": ["/api/v1/catalogo", "/api/v1/auditoria", "/metrics"],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/api/v1/catalogo": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "ativos": [
                    {"id": "web-01", "nome": "Portal de Avisos", "rota": "/portal-avisos/"},
                    {"id": "web-02", "nome": "Auditoria HTTP", "rota": "/headers-audit/"},
                    {"id": "web-03", "nome": "Sessões & Cookies", "rota": "/cookies-demo/"},
                ]
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/api/v1/auditoria": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "headers_recomendados": [
                    "Content-Security-Policy",
                    "Strict-Transport-Security",
                    "X-Frame-Options",
                    "X-Content-Type-Options",
                    "Referrer-Policy",
                ],
                "cookies_recomendados": ["HttpOnly", "Secure", "SameSite=Lax"],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/api/v0/legado": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "aviso": "Versão v0 descontinuada — migrar clientes para /api/v1/status e desativar rota antiga.",
                "versao": "v0-deprecated",
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/api/v1/logs-json": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "eventos": [
                    {"ts": "2026-12-17T02:10:01Z", "ip": "172.29.0.10", "rota": "/portal-avisos/", "status": 200, "conta": "clara.mendes"},
                    {"ts": "2026-12-17T02:11:14Z", "ip": "172.29.0.44", "rota": "/api/v0/legado", "status": 401, "conta": "svc_monitor"},
                    {"ts": "2026-12-17T02:11:16Z", "ip": "172.29.0.44", "rota": "/api/v0/legado", "status": 401, "conta": "svc_monitor"},
                    {"ts": "2026-12-17T02:11:19Z", "ip": "172.29.0.44", "rota": "/api/v0/legado", "status": 401, "conta": "svc_monitor"},
                    {"ts": "2026-12-17T02:13:05Z", "ip": "172.29.0.10", "rota": "/backup-publico/", "status": 200, "conta": "lucas.prado"},
                    {"ts": "2026-12-17T02:14:22Z", "ip": "172.29.0.44", "rota": "/metrics", "status": 200, "conta": "anonimo"},
                ]
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/api/v1/servicos": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "rotas_auditoria": [
                    "/",
                    "/portal-avisos/",
                    "/headers-audit/",
                    "/cookies-demo/",
                    "/webmail/",
                    "/backup-publico/",
                    "/metrics",
                    "/api/v1/status",
                    "/purple/mitre-matrix",
                    "/devsec/dockerfile-audit",
                    "/osint/perfis",
                    "/crypto/encodings",
                ]
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    # ===== Rotas Purple Team (MITRE ATT&CK & Detecção) =====
    "/purple/mitre-matrix": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "ambiente": "amanhecer-purple-lab",
                "tecnicas": [
                    {"id": "T1595", "nome": "Active Scanning", "evidencia_rota": "/logs-acesso.txt", "controle": "Rate limit + alerta de rajada 404"},
                    {"id": "T1592", "nome": "Gather Victim Host Information", "evidencia_rota": "/headers-audit/", "controle": "Ocultar Server/X-Powered-By"},
                    {"id": "T1566", "nome": "Phishing (Simulado)", "evidencia_rota": "/webmail/raw/2.eml", "controle": "DMARC p=reject + SPF -all"},
                    {"id": "T1083", "nome": "File and Directory Discovery", "evidencia_rota": "/backup-publico/", "controle": "Desabilitar autoindex e remover backups"},
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/purple/regras-deteccao": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "regras_sigma_didaticas": [
                    {"id": "SIG-001", "titulo": "Rajada de HTTP 404 em Intranet", "condicao": "status == 404 and count_1m >= 15", "mitre": "T1595.003", "status": "ativa"},
                    {"id": "SIG-002", "titulo": "Acesso a Diretorio de Backup Exposto", "condicao": "path contains '/backup-publico/'", "mitre": "T1083", "status": "ativa"},
                    {"id": "SIG-003", "titulo": "Falha Repetida em Conta de Servico", "condicao": "conta == 'svc_monitor' and status == 401", "mitre": "T1110", "status": "gap_ajustar_limiar"},
                ]
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/purple/telemetria": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "janela": "2026-12-17T02:00Z/03:00Z",
                "cobertura_percentual": 75,
                "fontes_ativas": ["nginx_access", "webmail_auth", "metrics_http"],
                "gaps_identificados": ["Ausencia de log para leitura de /app.js.map", "Falta correlacao de User-Agent automatizado"],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/purple/tabletop": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "cenario": "Operacao Purple — Exposicao de Artefatos + E-mail Spoofado",
                "fases": [
                    {"fase": 1, "red": "Descoberta de /backup-publico/ e cabecalhos verbosos", "blue": "Alerta SIG-002 disparado em 40s"},
                    {"fase": 2, "red": "Analise de contas citadas no diretorio interno", "blue": "Monitoramento de falhas 401 em svc_monitor"},
                    {"fase": 3, "red": "Envio de simulacao DMARC fail no webmail", "blue": "Quarentena automatica via p=reject"},
                ],
                "acoes_pos_incidente": ["Remover autoindex", "Rotacionar conta svc_monitor", "Publicar headers CSP/HSTS"],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    # ===== Rotas DevSecOps (Dockerfiles, Git Secrets, CI/CD, SBOM) =====
    "/devsec/dockerfile-audit": (
        "text/plain; charset=utf-8",
        "# Dockerfile ficticio para auditoria DevSecOps\n"
        "FROM python:latest\n"
        "WORKDIR /app\n"
        "ENV APP_ENV=staging\n"
        "ENV DEMO_API_KEY=LAB_SYNTHETIC_KEY_ROTATE_ME\n"
        "COPY . /app\n"
        "RUN pip install -r requirements.txt\n"
        "EXPOSE 8080\n"
        "# Achados esperados: tag :latest, segredo em ENV, ausencia de USER nao-root e pip sem --no-cache-dir\n"
        "CMD [\"python\", \"app.py\"]\n",
    ),
    "/devsec/git-secrets": (
        "text/plain; charset=utf-8",
        "commit 9a8b7c6 (HEAD -> dev) chore: remove .env do tracking\n"
        "commit 4d5e6f1 feat: adiciona integracao de teste\n"
        "+ DB_URL=postgres://labuser:SYNTHETIC_DEMO_PASS_2026@127.0.0.1:5432/app\n"
        "+ WEBHOOK_SECRET=amanhecer_synthetic_secret_9911\n"
        "# Licao defensiva: remover do ultimo commit nao apaga o historico Git; e preciso rotacionar credenciais e usar .gitignore + gitleaks.\n",
    ),
    "/devsec/compose-review": (
        "text/plain; charset=utf-8",
        "# docker-compose.yml ficticio para revisao defensiva\n"
        "services:\n"
        "  web-demo:\n"
        "    image: nginx:latest\n"
        "    privileged: true\n"
        "    ports:\n"
        "      - \"0.0.0.0:8088:80\"\n"
        "    volumes:\n"
        "      - /var/run/docker.sock:/var/run/docker.sock\n"
        "# Correcoes: remover privileged, vincular em 127.0.0.1, fixar versao da imagem e remover docker.sock desnecessario.\n",
    ),
    "/devsec/sast-report": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "ferramenta": "Amanhecer-SAST-Simulado",
                "achados": [
                    {"id": "SAST-01", "severidade": "CRITICAL", "arquivo": "src/auth.py:42", "regra": "hardcoded-secret", "correcao": "Ler via variavel de ambiente segura"},
                    {"id": "SAST-02", "severidade": "HIGH", "arquivo": "src/export.py:19", "regra": "subprocess-shell-true", "correcao": "Usar lista de argumentos sem shell=True"},
                    {"id": "SAST-03", "severidade": "MEDIUM", "arquivo": "src/web.py:88", "regra": "missing-cookie-httponly", "correcao": "Ativar HttpOnly, Secure e SameSite=Lax"},
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/devsec/pipeline-yaml": (
        "text/plain; charset=utf-8",
        "name: CI-Auditoria-Ficticia\n"
        "on: [push]\n"
        "permissions: write-all\n"
        "jobs:\n"
        "  build:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@main\n"
        "      - name: Debug perigoso\n"
        "        run: echo \"Token carregado (nunca imprimir secrets em CI)\"\n"
        "# Correcoes: permissions: { contents: read }, fixar action por commit SHA completo e habilitar scan SAST/SBOM.\n",
    ),
    "/devsec/sbom-json": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "formato": "CycloneDX-Simulado-1.5",
                "componentes": [
                    {"nome": "fastapi", "versao": "0.115.0", "licenca": "MIT", "cve": None},
                    {"nome": "legacy-xml-parser", "versao": "1.0.2", "licenca": "MIT", "cve": "CVE-2026-0001-DEMO", "acao": "Atualizar para >= 2.1.0"},
                    {"nome": "mini-jwt", "versao": "0.4.0", "licenca": "Apache-2.0", "cve": "CVE-2026-0042-DEMO", "acao": "Forcar validacao estrita de alg"},
                ],
                "manifesto_sha256": {
                    "release-amanhecer-v3.tar.gz": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    # ===== Rotas OSINT (Perfis, Metadados, Dossiê Aurora, DNS/WHOIS, Vazamento Sintético) =====
    "/osint/perfis": (
        "text/html; charset=utf-8",
        "<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><title>OSINT — Perfis Fictícios</title></head>"
        "<body style='background:#0b0718;color:#ece7fb;font-family:sans-serif;padding:24px'>"
        "<h1>Diretório Aberto — Equipe Fictícia Amanhecer</h1>"
        "<ul>"
        "<li><b>Clara Mendes</b> (@claram_sec) — Analista AppSec · Projeto: <code>Aurora</code> · Filial: Curitiba (UTC-3)</li>"
        "<li><b>Lucas Prado</b> (@lprado_ops) — Infraestrutura · Projeto: <code>Relatórios Legados</code> · Ramal 4022</li>"
        "<li><b>Marina Costa</b> (@mcosta_ir) — Resposta a Incidentes · Codinome interno: <code>corvo-azul</code></li>"
        "</ul><!-- Pista OSINT: conferir /osint/dossie-aurora e /osint/metadados --></body></html>",
    ),
    "/osint/metadados": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "arquivos": [
                    {"arquivo": "relatorio_aurora_v2.pdf", "autor": "clara.mendes", "software": "LibreOffice 24.2", "criado_em": "2026-12-10T14:22:00-03:00", "tag_interna": "confidencial-aurora"},
                    {"arquivo": "foto_rack_cpd.jpg", "camera": "DemoPhone X", "gps_ficticio": "-25.4284, -49.2733 (Curitiba-PR)", "comentario_exif": "Rack B2 - subdominio cpd-sul.amanhecer.local"},
                ]
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/osint/dossie-aurora": (
        "text/plain; charset=utf-8",
        "DOSSIE PROJETO AURORA (FICTICIO — AMBIENTE DE TREINO)\n"
        "2026-12-08: Abertura do subdominio aurora-homolog.amanhecer.local\n"
        "2026-12-10: Upload de relatorio_aurora_v2.pdf com metadados de autor preservados\n"
        "2026-12-15: Nota no changelog cita migracao da conta svc_monitor para o servidor cpd-sul.amanhecer.local\n"
        "2026-12-17: Auditoria OSINT acionada para mapear exposicoes publicas na intranet.\n",
    ),
    "/osint/dns-whois": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "dominio": "amanhecer.local",
                "whois_ficticio": {"registrante": "Amanhecer Labs Educacional", "criado": "2024-01-10", "contato_tech": "dns-admin@amanhecer.local"},
                "registros": [
                    {"tipo": "A", "host": "intranet.amanhecer.local", "valor": "172.29.0.30"},
                    {"tipo": "A", "host": "aurora-homolog.amanhecer.local", "valor": "172.29.0.30"},
                    {"tipo": "A", "host": "cpd-sul.amanhecer.local", "valor": "172.29.0.20"},
                    {"tipo": "TXT", "host": "amanhecer.local", "valor": "v=spf1 ip4:172.29.0.30 -all"},
                    {"tipo": "TXT", "host": "_dmarc.amanhecer.local", "valor": "v=DMARC1; p=reject; rua=mailto:dmarc@amanhecer.local"},
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/osint/vazamento-simulado": (
        "text/plain; charset=utf-8",
        "# Amostra 100% sintetica de correlacao defensiva (sem credenciais reais)\n"
        "svc_monitor@amanhecer.local | origem=forum_ficticio_2025 | status=SENHA_REUTILIZADA_RESET_OBRIGATORIO\n"
        "lucas.prado@amanhecer.local | origem=newsletter_ficticia | status=APENAS_EMAIL_EXPOSTO\n"
        "clara.mendes@amanhecer.local | origem=nenhum | status=LIMPO\n",
    ),
    # ===== Rotas Crypto & Estego =====
    "/crypto/encodings": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "camada_base64": "QW1hbmhlY2VyIExhYnMgLSBDYW1hZGEgQmFzZTY0IE9L",
                "camada_hex": "43525950544f5f4845585f4445434f444544",
                "camada_base32": "IFGUC3TIMVRWK4RAJVQXG5DFOI======",
                "dica": "Use base64 -d, base32 -d e xxd -r -p na sua VM Kali.",
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/crypto/cifras": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "rot13": "Pvsengb ebg13 qrfpbqsvpnqb pbz fhpfrffb",
                "cesar_shift_3": "Vhjxudqfd hf gdgrv frphfd shod foduhcd",
                "vigenere_dica": "Chave curta sintetica: LUA",
                "vigenere_texto": "LGAXBYPMB",
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/crypto/xor-lab": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "descricao": "Texto claro submetido a XOR com chave de 1 byte (0x2A)",
                "cipher_hex": "6b474b44424f494f5875726578",
                "chave_exemplo_hex": "2a",
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/crypto/certificados": (
        "text/plain; charset=utf-8",
        "# Metadados didaticos de certificado X.509 e HMAC-SHA256\n"
        "Subject: CN=intranet.amanhecer.local, O=Amanhecer Labs, C=BR\n"
        "Issuer: CN=Amanhecer Internal Root CA\n"
        "SAN: DNS:intranet.amanhecer.local, DNS:web-labs\n"
        "Signature Algorithm: sha256WithRSAEncryption\n"
        "HMAC_DEMO_MSG: amanhecer-integridade-ok\n"
        "HMAC_DEMO_KEY: chave_lab_hmac\n",
    ),
    "/crypto/estego-lab": (
        "text/plain; charset=utf-8",
        "MAGIC BYTES REFERENCE (TREINO ESTEGANOGRAFIA)\n"
        "PNG: 89 50 4E 47 0D 0A 1A 0A\n"
        "ZIP: 50 4B 03 04\n"
        "PDF: 25 50 44 46\n"
        "ELF: 7F 45 4C 46\n"
        "Amostra hex concatenada (PNG header + comentario ASCII): 89504e470d0a1a0a0000000d414d414e48454345525f45535445474f\n",
    ),
    "/crypto/reversa-script": (
        "text/plain; charset=utf-8",
        "# Script didatico ofuscado (analise estatica recomendada)\n"
        "import base64\n"
        "PARTES = ['QW1hbmhl', 'Y2VyX1JldmVyc2Ff', 'T0s=']\n"
        "def reconstruir():\n"
        "    bruto = ''.join(PARTES)\n"
        "    return base64.b64decode(bruto).decode('utf-8')\n"
        "# Exercicio: descubra o valor retornado apenas lendo e decodificando as partes.\n",
    ),
    # ===== Novas rotas de expansão (Red 06, Blue 07, Purple, DevSecOps, OSINT, Crypto) =====
    "/purple/alertas-siem": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "siem": "Amanhecer-SIEM-Lab",
                "alertas": [
                    {"id": "AL-101", "severidade": "HIGH", "mitre": "T1595.002", "regra": "Varredura de portas interna", "status": "true_positive", "latencia_s": 12},
                    {"id": "AL-102", "severidade": "MEDIUM", "mitre": "T1083", "regra": "Leitura em /backup-publico/", "status": "true_positive", "latencia_s": 28},
                    {"id": "AL-103", "severidade": "LOW", "mitre": "T1592", "regra": "Healthcheck agendado", "status": "false_positive", "latencia_s": 5},
                    {"id": "AL-104", "severidade": "CRITICAL", "mitre": "T1566.001", "regra": "E-mail DMARC fail com anexo", "status": "true_positive", "latencia_s": 9},
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/purple/playbooks": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "playbooks": [
                    {"id": "PB-01", "nome": "Contencao de Credencial Exposta", "etapas": ["Revogar token", "Forcar troca de senha", "Auditar sessoes ativas", "Notificar responsavel"]},
                    {"id": "PB-02", "nome": "Resposta a Exposicao Web", "etapas": ["Bloquear rota no proxy", "Remover artefato publico", "Coletar logs de acesso", "Validar patch"]},
                ]
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/devsec/k8s-manifest": (
        "text/plain; charset=utf-8",
        "# Manifesto Kubernetes ficticio para auditoria de seguranca\n"
        "apiVersion: apps/v1\n"
        "kind: Deployment\n"
        "metadata:\n"
        "  name: portal-interno\n"
        "spec:\n"
        "  template:\n"
        "    spec:\n"
        "      containers:\n"
        "        - name: api\n"
        "          image: amanhecer/api:latest\n"
        "          securityContext:\n"
        "            runAsRoot: true\n"
        "            allowPrivilegeEscalation: true\n"
        "            readOnlyRootFilesystem: false\n"
        "# Correcoes: runAsNonRoot: true, allowPrivilegeEscalation: false, readOnlyRootFilesystem: true, resources.limits definidos.\n",
    ),
    "/devsec/terraform-plan": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "iac_simulado": "terraform-amanhecer-lab",
                "recursos": [
                    {"tipo": "storage_bucket", "nome": "relatorios-internos", "acl": "public-read", "criptografia": False, "risco": "CRITICAL"},
                    {"tipo": "security_group", "nome": "sg-admin", "ingress_cidr": "0.0.0.0/0", "porta": 22, "risco": "HIGH"},
                    {"tipo": "db_instance", "nome": "mongo-lab", "publicly_accessible": False, "backup_retencao_dias": 7, "risco": "OK"},
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/devsec/npm-audit": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "lockfile": "package-lock-ficticio.json",
                "resumo": {"critical": 1, "high": 2, "moderate": 1, "low": 0},
                "vulnerabilidades": [
                    {"pacote": "demo-template-engine", "versao": "1.2.0", "severidade": "critical", "fix": ">= 2.0.1"},
                    {"pacote": "old-http-proxy", "versao": "0.8.4", "severidade": "high", "fix": ">= 1.4.0"},
                    {"pacote": "tiny-qs-parser", "versao": "0.3.1", "severidade": "high", "fix": ">= 0.9.2"},
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/osint/forum-interno": (
        "text/html; charset=utf-8",
        "<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><title>OSINT — Fórum Interno Fictício</title></head>"
        "<body style='background:#0b0718;color:#ece7fb;font-family:sans-serif;padding:24px'>"
        "<h1>Fórum de Projetos — Intranet Amanhecer</h1>"
        "<article><h3>Post #41 — @lprado_ops (12/12/2026 22:14)</h3><p>Subi o espelho de homologação em <code>homolog-sul.amanhecer.local</code> usando o alias <code>srv-b2</code>.</p></article>"
        "<article><h3>Post #42 — @corvo-azul (13/12/2026 08:05)</h3><p>Lembrem de remover o rascunho do contrato do fornecedor <code>NuvemSul LTDA</code> antes do fechamento.</p></article>"
        "<!-- Pista OSINT: cruzar @corvo-azul com /osint/perfis e /osint/cert-transparency --></body></html>",
    ),
    "/osint/cert-transparency": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "fonte": "Certificate-Transparency-Simulado",
                "certificados": [
                    {"cn": "intranet.amanhecer.local", "emitido_em": "2026-01-15", "emissor": "Amanhecer Internal CA"},
                    {"cn": "aurora-homolog.amanhecer.local", "emitido_em": "2026-12-08", "emissor": "Amanhecer Internal CA"},
                    {"cn": "homolog-sul.amanhecer.local", "emitido_em": "2026-12-12", "emissor": "Amanhecer Internal CA"},
                    {"cn": "legado-financeiro.amanhecer.local", "emitido_em": "2024-05-01", "emissor": "Legacy Lab CA", "expirado": True},
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/osint/notas-contratos": (
        "text/plain; charset=utf-8",
        "REGISTRO DE FORNECEDORES FICTICIOS — AMANHECER LABS\n"
        "Contrato #2026-09 | Fornecedor: NuvemSul LTDA | Responsavel tecnico: @lprado_ops | Dominio parceiro: nuvemsul.local\n"
        "Contrato #2026-11 | Fornecedor: CorreioSeguro SA | Servico: Relay SMTP | Dominio SPF autorizado: 172.29.0.30\n"
        "Observacao: revisar permissoes do subdominio legado-financeiro.amanhecer.local.\n",
    ),
    "/crypto/hash-lab": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "comparacao_kdf": [
                    {"algoritmo": "MD5 (sem sal)", "tempo_relativo": "1x (muito rapido)", "recomendado_para_senha": False},
                    {"algoritmo": "SHA-256 (sem sal)", "tempo_relativo": "3x (rapido)", "recomendado_para_senha": False},
                    {"algoritmo": "scrypt / Argon2id (com sal)", "tempo_relativo": "100000x (lento e resistente)", "recomendado_para_senha": True},
                ],
                "amostra_sal_hex": "a1b2c3d4e5f60718",
                "mensagem_integridade": "amanhecer-crypto-integrity-v3",
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/crypto/jwt-lab": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "aviso": "Token 100% didatico para decodificacao de header e payload Base64URL.",
                "token_demo": (
                    base64.urlsafe_b64encode(b'{"alg":"HS256","typ":"JWT","kid":"lab-key-01"}').decode().rstrip("=")
                    + "."
                    + base64.urlsafe_b64encode(
                        b'{"sub":"auditor_crypto","scope":"read:lab","exp":1900000000,"iss":"amanhecer.local"}'
                    ).decode().rstrip("=")
                    + ".assinatura_didatica_nao_confiavel"
                ),
                "boas_praticas": ["Validar alg em allowlist no servidor", "Rejeitar alg=none", "Usar segredo >= 256 bits ou RS256/EdDSA"],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/crypto/lsb-meta": (
        "text/plain; charset=utf-8",
        "# Laboratorio conceitual de Esteganografia LSB (Least Significant Bit)\n"
        "Bytes de exemplo (8 pixels): 11001010 11001011 11001010 11001010 11001010 11001010 11001010 11001011\n"
        "LSB extraidos (8 bits): 01000001 -> ASCII 'A' (0x41)\n"
        "Sequencia didatica (4 bytes em LSB): 01001100 01000001 01000010 00110011 -> 'LAB3'\n",
    ),
    "/crypto/elf-strings": (
        "text/plain; charset=utf-8",
        "# Saida simulada de 'readelf -h' e 'strings -n 6' em binario didatico ELF x86_64\n"
        "Magic:   7f 45 4c 46 02 01 01 00 00 00 00 00 00 00 00 00\n"
        "Class:   ELF64\n"
        "Machine: Advanced Micro Devices X86-64\n"
        "Strings relevantes:\n"
        "  /lib64/ld-linux-x86-64.so.2\n"
        "  AMANHECER_CHECK_TOKEN_V3\n"
        "  Uso: ./validador_lab <chave>\n"
        "  Acesso autorizado no laboratorio!\n",
    ),
    # ===== Rotas Red 09 — Automação Defensiva & Auditoria (Bash & Python) =====
    "/red09/headers-alvo": (
        "text/plain; charset=utf-8",
        "# Auditoria de Cabecalhos HTTP — Red 09 (LAB 221)\n"
        "ROTA_ALVO: /red09/headers-alvo\n"
        "CABECALHOS_AUSENTES: Content-Security-Policy, Strict-Transport-Security, X-Frame-Options, X-Content-Type-Options\n"
        f"NOTA_AUDITORIA_B64: {_b64('FLAG{red09_b64_parse_221}')}\n"
        f"HARDENING_TOKEN_HEX: {_hex('FLAG{red09_hardening_221}')}\n"
        "RECOMENDACAO: Remover Server/X-Powered-By e aplicar headers de seguranca no proxy reverso.\n",
    ),
    "/red09/inventario-servicos": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "ambiente": "amanhecer-intranet-staging",
                "resumo": {
                    "total_servicos": 4,
                    "checkpoint_inicial": "FLAG{red09_json_inv_222}",
                },
                "servicos": [
                    {"nome": "portal-principal", "porta": 8085, "exposto": True, "autenticacao": True, "versao": "2.4.1"},
                    {"nome": "metrics-interno", "porta": 9100, "exposto": False, "autenticacao": True, "versao": "1.8.0"},
                    {
                        "nome": "painel-diagnostico-legado",
                        "porta": 8099,
                        "exposto": True,
                        "autenticacao": False,
                        "versao": "0.9-deprecated",
                        "etiqueta_b64": _b64("FLAG{red09_exposed_svc_222}"),
                    },
                    {"nome": "db-relatorios", "porta": 5432, "exposto": False, "autenticacao": True, "versao": "16.4"},
                ],
                "politica_revisao": {
                    "acao": "Desativar painel-diagnostico-legado ou restringir a 127.0.0.1 com autenticacao",
                    "token_hex": _hex("FLAG{red09_py_audit_222}"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/red09/sessao-auditoria": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "cenario": "Auditoria de Cookies e JWT — Red 09 (LAB 223)",
                "observacao": "Verifique o header Set-Cookie desta resposta com curl -i e decodifique o payload do JWT abaixo.",
                "jwt_didatico": (
                    _b64url({"alg": "HS256", "typ": "JWT", "kid": "audit-key-223"})
                    + "."
                    + _b64url(
                        {
                            "sub": "auditor_red09",
                            "role": "readonly",
                            "env": "staging",
                            "audit_flag": "FLAG{red09_jwt_decode_223}",
                        }
                    )
                    + ".assinatura_didatica_local"
                ),
                "mitigacao_b64": _b64("FLAG{red09_sessao_segura_223}"),
                "flags_cookie_recomendadas": ["HttpOnly", "Secure", "SameSite=Lax"],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/red09/manifesto-hashes": (
        "text/plain; charset=utf-8",
        "# MANIFESTO DE INTEGRIDADE SHA-256 — RED 09 (LAB 224)\n"
        "# CHECKPOINT: FLAG{red09_manifesto_224}\n"
        "arquivo=portal-v2.tar.gz | status=OK | sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\n"
        "arquivo=api-gateway.tar.gz | status=OK | sha256=9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08\n"
        f"arquivo=worker-jobs.tar.gz | status=DIVERGENTE | evidencia_b64={_b64('FLAG{red09_sha256_mismatch_224}')}\n"
        f"ASSINATURA_HEX: {_hex('FLAG{red09_integridade_224}')}\n",
    ),
    "/red09/relatorio-boss": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "missao": "BOSS Red 09 — Pipeline de Auditoria Automatizada",
                "rotas_correlacionadas": [
                    "/red09/headers-alvo",
                    "/red09/inventario-servicos",
                    "/red09/sessao-auditoria",
                    "/red09/manifesto-hashes",
                ],
                "achados_criticos": [
                    "Headers de seguranca ausentes no proxy",
                    "Servico painel-diagnostico-legado exposto sem autenticacao",
                    "Cookie de sessao sem HttpOnly/Secure/SameSite",
                    "Artefato worker-jobs.tar.gz com integridade divergente",
                ],
                "evidencia_correlacao_b64": _b64("FLAG{red09_boss_script_225}"),
                "fechamento_hex": _hex("FLAG{red09_boss_automacao_225}"),
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    # ===== Rotas Cloud Security — Divisão Cloud (IAM, Buckets, IMDS, Logs, Boss) =====
    "/cloud/iam-policy": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "conta_ficticia": "amanhecer-cloud-lab",
                "role_auditada": "role-relatorios-app",
                "policy_document": {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Sid": "LeituraRelatoriosNormal",
                            "Effect": "Allow",
                            "Action": ["s3:GetObject"],
                            "Resource": "arn:cloud:s3:::amanhecer-relatorios-privado/*",
                        },
                        {
                            "Sid": "PermissaoExcessivaAuditoria",
                            "Effect": "Allow",
                            "Action": "*",
                            "Resource": "*",
                            "Condition": {},
                            "AuditTagB64": _b64("FLAG{cloud01_wildcard_226}"),
                        },
                    ],
                },
                "recomendacao": {
                    "principio": "Menor Privilegio + exigir MFA em acoes administrativas",
                    "least_privilege_hex": _hex("FLAG{cloud01_iam_hardened_226}"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/cloud/bucket-audit": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "servico": "ObjectStorage-Simulado",
                "bucket_exposto": {
                    "nome": "amanhecer-backups-staging",
                    "acl": "public-read",
                    "block_public_access": False,
                    "criptografia_repouso": False,
                    "versionamento": False,
                    "marcador": "FLAG{cloud02_bucket_acl_227}",
                },
                "objetos": [
                    {"chave": "publico/logo.png", "publico": False, "tamanho_kb": 42},
                    {
                        "chave": "backups/config-staging.json",
                        "publico": True,
                        "tamanho_kb": 18,
                        "conteudo_b64": _b64("FLAG{cloud02_public_obj_227}"),
                    },
                ],
                "remediacao": {
                    "acoes": [
                        "Ativar Block Public Access na conta e no bucket",
                        "Habilitar criptografia SSE-KMS e versionamento",
                    ],
                    "bloqueio_publico_hex": _hex("FLAG{cloud02_storage_lock_227}"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/cloud/imds-simulado": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "servico": "Instance-Metadata-Simulator (Didatico)",
                "versao_ativa": "IMDSv1 (sem exigencia de token de sessao)",
                "hop_limit_atual": 2,
                "risco": "Sem IMDSv2 (HttpTokens=required), requisicoes SSRF podem consultar metadados da instancia.",
                "simulado_iam_role": {
                    "role": "ec2-app-readonly-demo",
                    "credenciais_reais": False,
                    "nota_b64": _b64("FLAG{cloud03_imdsv2_token_228}"),
                },
                "hardening_recomendado": {
                    "HttpTokens": "required",
                    "HttpPutResponseHopLimit": 1,
                    "hardening_hop_limit_hex": _hex("FLAG{cloud03_metadata_safe_228}"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/cloud/audit-trail": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "trilha": "Amanhecer-CloudAuditTrail",
                "regiao_padrao": "sa-east-1",
                "eventos": [
                    {
                        "ts": "2026-12-18T01:10:00Z",
                        "usuario": "deploy-ci",
                        "regiao": "sa-east-1",
                        "eventName": "GetObject",
                        "status": "OK",
                    },
                    {
                        "ts": "2026-12-18T01:14:22Z",
                        "usuario": "svc-legado",
                        "regiao": "us-east-1",
                        "eventName": "StopLogging",
                        "status": "ALERTA_CRITICO",
                        "trace_flag": "FLAG{cloud04_trail_stop_229}",
                    },
                    {
                        "ts": "2026-12-18T01:15:09Z",
                        "usuario": "svc-legado",
                        "regiao": "us-east-1",
                        "eventName": "AttachRolePolicy",
                        "policy": "AdministratorAccess",
                        "status": "ALERTA_CRITICO",
                        "detalhe_b64": _b64("FLAG{cloud04_role_alert_229}"),
                    },
                ],
                "resumo_resposta": {
                    "acoes": [
                        "Reativar trilha multi-regiao com validacao de integridade",
                        "Revogar sessoes da conta svc-legado e remover policy excessiva",
                    ],
                    "remediacao_hex": _hex("FLAG{cloud04_soc_cloud_229}"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/cloud/operacao-boss": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "missao": "BOSS Cloud 01 — Operacao Nuvem Segura",
                "resumo_incidente": "Correlacao de IAM permissivo, bucket publico, IMDSv1 ativo e tentativa de desativacao de logs.",
                "fontes_correlacionadas": [
                    "/cloud/iam-policy",
                    "/cloud/bucket-audit",
                    "/cloud/imds-simulado",
                    "/cloud/audit-trail",
                ],
                "trilha_evidencia_b64": _b64("FLAG{cloud05_boss_iam_s3_230}"),
                "selamento_nuvem_hex": _hex("FLAG{cloud05_boss_nuvem_230}"),
                "checklist_hardening": [
                    "Eliminar wildcard Action:* / Resource:*",
                    "Ativar Block Public Access e SSE-KMS",
                    "Forcar IMDSv2 com hop_limit=1",
                    "Proteger Cloud Audit Trail com SCP contra StopLogging",
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    # ===== Rotas Red 10 — Segurança de APIs REST & GraphQL (OWASP API) =====
    "/api-sec/perfil-auditoria": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "cenario": "Auditoria de Autorizacao por Objeto (OWASP API)",
                "usuario_autenticado": {"id": 104, "apelido": "analista_lab"},
                "registro_auditoria": {
                    "recurso_solicitado": "/api/v1/faturas/105",
                    "dono_do_recurso": 105,
                    "verificacao_dono_ativa": False,
                    "diagnostico": "API aceitou ID sequencial sem validar se recurso pertence ao usuario autenticado.",
                    "evidencia_b64": _b64("FLAG{api01_owner_check_231}"),
                },
                "mitigacao": {
                    "controle": "Validar ownership no servidor a partir do token de sessao + usar UUIDs",
                    "mitigacao_uuid_hex": _hex("FLAG{api01_access_control_231}"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/api-sec/usuarios-resposta": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "endpoint_auditado": "GET /api/v1/equipe",
                "_debug_flag": "FLAG{api02_overexpose_232}",
                "usuarios": [
                    {
                        "id": "u-01",
                        "nome": "Clara Mendes",
                        "cargo": "AppSec",
                        "campo_indevido_interno": "role_admin_flag=false",
                        "nota_interna_b64": _b64("FLAG{api02_dto_filter_232}"),
                    }
                ],
                "correcao_schema": {
                    "campos_publicos_permitidos": ["id", "nome", "cargo"],
                    "schema_seguro_hex": _hex("FLAG{api02_minimal_json_232}"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/api-sec/graphql-audit": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "missao": "BOSS Red 10 — Auditoria de API GraphQL & Rate Limit",
                "configuracao_atual": {
                    "introspection_enabled": True,
                    "max_query_depth": None,
                    "rate_limit_rpm": None,
                },
                "schema_achado_b64": _b64("FLAG{api03_boss_depth_233}"),
                "hardening_api_hex": _hex("FLAG{api03_boss_api_sec_233}"),
                "controles_recomendados": [
                    "Desabilitar introspeccao em producao",
                    "Limitar profundidade e complexidade das queries",
                    "Aplicar rate limit por token/IP e autenticacao em resolvers",
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    # ===== Rotas Blue 08 — Análise Estática Segura & Triagem de Artefatos =====
    "/blue08/artefato-binario": (
        "text/plain; charset=utf-8",
        "# RELATORIO DE ANALISE ESTATICA SEGURA — BLUE 08 (LAB 234)\n"
        "ARQUIVO_ANALISADO: relatorio_mensal.pdf.bin (amostra 100% sintetica)\n"
        "EXTENSAO_DECLARADA: .pdf\n"
        "MAGIC_BYTES_REAIS: 7f 45 4c 46 02 01 01 00 (ELF 64-bit — divergente da extensao .pdf)\n"
        "HEADER_CHECK: FLAG{blue08_magic_bytes_234}\n"
        f"STRING_EXTRAIDA_HEX: {_hex('FLAG{blue08_static_str_234}')}\n"
        f"VEREDITO_ANALISTA_B64: {_b64('FLAG{blue08_safe_triage_234}')}\n"
        "REGRA_DE_OURO: Nunca execute amostras desconhecidas; inspecione magic bytes, strings e hashes em ambiente isolado.\n",
    ),
    "/blue08/triagem-amostras": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "lote_triagem": {
                    "id": "LOTE-2026-12",
                    "checkpoint": "FLAG{blue08_sig_match_235}",
                },
                "amostras": [
                    {
                        "nome": "script_backup_oficial.sh",
                        "classificacao": "benigno_verificado",
                        "assinatura_confiavel": True,
                        "motivo": "Hash consta no manifesto de releases assinadas",
                    },
                    {
                        "nome": "atualizador_fatura_temp.bin",
                        "classificacao": "suspeito_sintetico",
                        "assinatura_confiavel": False,
                        "padroes_detectados": ["extensao_divergente", "dominio_nao_autorizado"],
                        "indicador_b64": _b64("FLAG{blue08_fp_filter_235}"),
                    },
                ],
                "orientacao_defensiva": {
                    "pratica": "Combinar multiplos indicadores e lista de hashes confiaveis para reduzir falsos positivos",
                    "veredito_hex": _hex("FLAG{blue08_triage_ok_235}"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/blue08/operacao-triagem-boss": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "missao": "BOSS Blue 08 — Triagem, Correlacao & Contencao de Artefato",
                "artefatos_relacionados": [
                    "/blue08/artefato-binario",
                    "/blue08/triagem-amostras",
                    "/api/v1/logs-json",
                ],
                "correlacao_b64": _b64("FLAG{blue08_boss_timeline_236}"),
                "contencao_hex": _hex("FLAG{blue08_boss_defesa_236}"),
                "etapas_resposta": [
                    "Isolar o host afetado da rede corporativa",
                    "Bloquear o hash SHA-256 do artefato nos endpoints",
                    "Revisar contas e logs no intervalo do incidente",
                    "Documentar licoes aprendidas e melhorar controles preventivos",
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    # ===== Rotas de Reforço / Capstones das Trilhas Existentes (Red 05, Blue 05, Blue 03) =====
    "/reforco/appsec-cors-csp": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "missao": "BOSS Red 05 (AppSec) — Auditoria de CORS, CSP & Isolamento",
                "achados": {
                    "cors_atual": "Access-Control-Allow-Origin: *",
                    "csp_atual": "ausente",
                    "x_frame_options": "ausente",
                },
                "politica_csp_b64": _b64("FLAG{appsec07_csp_238}"),
                "hardening_web_hex": _hex("FLAG{appsec07_boss_web_238}"),
                "recomendacao": "Definir allowlist explicita de origens no CORS, CSP restritiva e X-Frame-Options: DENY.",
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
    "/reforco/linux-auditoria": (
        "text/plain; charset=utf-8",
        "# SNAPSHOT DE AUDITORIA LINUX — BOSS BLUE 05 (LAB 239)\n"
        "SNAPSHOT_ID: FLAG{linux07_perms_239}\n"
        "PERMISSOES_EXPOSTAS: -rwxrwxrwx /opt/scripts/rotina-backup.sh (modo 0777 - corrigir para 0750 root:ops)\n"
        "CRON_TAB_OBSERVADO: */15 * * * * root /opt/scripts/rotina-backup.sh\n"
        f"CRON_AUDIT_B64: {_b64('FLAG{linux07_cron_239}')}\n"
        "SSH_CONFIG_ATUAL: PermitRootLogin yes | PasswordAuthentication yes (corrigir para no + chaves Ed25519)\n"
        f"SSH_HARDEN_HEX: {_hex('FLAG{linux07_boss_forense_239}')}\n",
    ),
    "/reforco/rede-tls-dns": (
        "application/json; charset=utf-8",
        json.dumps(
            {
                "missao": "BOSS Blue 03 — Auditoria de TLS, DNS & Regras de Firewall",
                "tls_observado": {"protocolo": "TLSv1.0/TLSv1.1 habilitados", "recomendado": "Somente TLSv1.2 e TLSv1.3"},
                "dns_auditoria": {
                    "dominio": "amanhecer.local",
                    "spf": "v=spf1 ip4:172.29.0.30 -all",
                    "dmarc": "v=DMARC1; p=reject",
                    "dns_registro_b64": _b64("FLAG{rede07_dns_240}"),
                },
                "firewall_egress": {
                    "regra_atual": "ALLOW ANY -> ANY",
                    "correcao": "Politica default-deny com liberacao apenas de portas necessarias",
                    "firewall_regra_hex": _hex("FLAG{rede07_boss_pacotes_240}"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
    ),
}

# Cabeçalhos HTTP adicionais retornados em rotas específicas de auditoria (curl -i)
ROTAS_HEADERS: dict[str, dict[str, str]] = {
    "/red09/headers-alvo": {
        "Server": "Amanhecer-LegacyProxy/1.2",
        "X-Powered-By": "LabHTTP-Demo",
        "X-Audit-Stage1": "FLAG{red09_bash_header_221}",
    },
    "/red09/sessao-auditoria": {
        "Server": "Amanhecer-WebLab/2.1",
        "Set-Cookie": "sessao_audit=FLAG{red09_cookie_flags_223}; Path=/",
    },
    "/red09/relatorio-boss": {
        "Server": "Amanhecer-WebLab/2.1",
        "X-Boss-Phase1": "FLAG{red09_boss_coleta_225}",
    },
    "/cloud/iam-policy": {
        "Server": "Amanhecer-CloudLab/1.0",
        "X-Cloud-Account": "FLAG{cloud01_iam_scope_226}",
    },
    "/cloud/imds-simulado": {
        "Server": "Amanhecer-MetadataSim/1.0",
        "X-Metadata-Mode": "IMDSv1-Legacy-Warning | FLAG{cloud03_imds_detect_228}",
    },
    "/cloud/operacao-boss": {
        "Server": "Amanhecer-CloudLab/1.0",
        "X-Cloud-Incident": "FLAG{cloud05_boss_triage_230}",
    },
    "/api-sec/perfil-auditoria": {
        "Server": "Amanhecer-APILab/1.0",
        "X-API-Audit": "FLAG{api01_bola_review_231}",
    },
    "/api-sec/graphql-audit": {
        "Server": "Amanhecer-GraphQLLab/1.0",
        "X-GraphQL-Introspection": "enabled-in-staging | FLAG{api03_boss_gql_233}",
    },
    "/blue08/operacao-triagem-boss": {
        "Server": "Amanhecer-BlueLab/1.0",
        "X-Blue-Case": "FLAG{blue08_boss_case_236}",
    },
    "/reforco/appsec-cors-csp": {
        "Server": "Amanhecer-AppSecLab/1.0",
        "Access-Control-Allow-Origin": "*",
        "X-AppSec-Boss": "FLAG{appsec07_cors_238}",
    },
    "/reforco/rede-tls-dns": {
        "Server": "Amanhecer-NetLab/1.0",
        "X-Net-Audit": "FLAG{rede07_tls_240}",
    },
}

try:
    from rotas_expansao import construir_rotas_expansao

    _rotas_extra, _headers_extra = construir_rotas_expansao()
    ROTAS_TEXTO.update(_rotas_extra)
    ROTAS_HEADERS.update(_headers_extra)
except ImportError:
    pass

try:
    from rotas_novas_divisoes import construir_rotas_novas_divisoes

    _rotas_div, _headers_div = construir_rotas_novas_divisoes()
    ROTAS_TEXTO.update(_rotas_div)
    ROTAS_HEADERS.update(_headers_div)
except ImportError:
    pass

try:
    from rotas_expansao_final import construir_rotas_expansao_final

    _rotas_final, _headers_final = construir_rotas_expansao_final()
    ROTAS_TEXTO.update(_rotas_final)
    ROTAS_HEADERS.update(_headers_final)
except ImportError:
    pass

try:
    from rotas_trilhas_avancadas import construir_rotas_trilhas_avancadas

    _rotas_avancadas, _headers_avancadas = construir_rotas_trilhas_avancadas()
    ROTAS_TEXTO.update(_rotas_avancadas)
    ROTAS_HEADERS.update(_headers_avancadas)
except ImportError:
    pass

try:
    from rotas_abrangencia_total import construir_rotas_abrangencia_total

    _rotas_abr, _headers_abr = construir_rotas_abrangencia_total()
    ROTAS_TEXTO.update(_rotas_abr)
    ROTAS_HEADERS.update(_headers_abr)
except ImportError:
    pass

try:
    from rotas_capstone_final import construir_rotas_capstone_final

    _rotas_cap, _headers_cap = construir_rotas_capstone_final()
    ROTAS_TEXTO.update(_rotas_cap)
    ROTAS_HEADERS.update(_headers_cap)
except ImportError:
    pass

ROTAS_BINARIAS: dict[str, tuple[str, bytes]] = {}
try:
    from gerador_artefatos_web import construir_artefatos_binarios

    ROTAS_BINARIAS.update(construir_artefatos_binarios())
except ImportError:
    pass

_responder_legado = None
try:
    from rotas_legado import responder_legado as _responder_legado
except ImportError:
    _responder_legado = None

EMAILS_SIMULADOS: list[dict[str, Any]] = [
    {
        "id": 1,
        "de": "ti-avisos@amanhecer.local",
        "return_path": "ti-avisos@amanhecer.local",
        "reply_to": "ti-avisos@amanhecer.local",
        "para": "equipe@amanhecer.local",
        "assunto": "[Legítimo] Janela de manutenção do servidor de relatórios",
        "data": "Thu, 17 Dec 2026 08:00:00 -0300",
        "auth_results": "mx.amanhecer.local; spf=pass smtp.mailfrom=amanhecer.local; dkim=pass header.d=amanhecer.local; dmarc=pass (p=REJECT)",
        "received": "from mail.amanhecer.local (172.29.0.30) by mx.amanhecer.local with ESMTPS",
        "corpo": "Olá equipe,\n\nA manutenção preventiva da intranet interna ocorrerá hoje às 22h.\nNenhuma ação de senha é necessária.\n\nAtenciosamente,\nTI Amanhecer",
    },
    {
        "id": 2,
        "de": "suporte-ti@amanhecer.local",
        "return_path": "bounce@externo-ficticio.invalid",
        "reply_to": "coleta@externo-ficticio.invalid",
        "para": "clara.mendes@amanhecer.local",
        "assunto": "URGENTE: Sua conta será suspensa em 15 minutos",
        "data": "Thu, 17 Dec 2026 08:14:22 -0300",
        "auth_results": "mx.amanhecer.local; spf=fail (sender IP not authorized); dkim=none; dmarc=fail (p=NONE)",
        "received": "from unknown-relay.invalid (198.51.100.77) by mx.amanhecer.local with SMTP",
        "corpo": "Prezado(a),\n\nIdentificamos atividade irregular. Confirme sua senha imediatamente em http://amanhecer-login.invalid/verificar\n(Exemplo sintético para treino de identificação de phishing, SPF/DKIM/DMARC e Reply-To divergente.)",
    },
    {
        "id": 3,
        "de": "financeiro@parceiro-ficticio.invalid",
        "return_path": "billing@parceiro-ficticio.invalid",
        "reply_to": "pagamentos@outro-dominio.invalid",
        "para": "financeiro@amanhecer.local",
        "assunto": "Fatura #9082 em anexo — boleto_atualizado.pdf.exe",
        "data": "Thu, 17 Dec 2026 08:30:10 -0300",
        "auth_results": "mx.amanhecer.local; spf=softfail; dkim=fail (body hash did not verify); dmarc=fail",
        "received": "from relay2.invalid (203.0.113.54) by mx.amanhecer.local with SMTP",
        "corpo": "Segue fatura atualizada com extensão dupla suspeita (exemplo didático).\nIndicadores: extensão dupla .pdf.exe, DKIM inválido e domínio de Reply-To divergente.",
    },
    {
        "id": 4,
        "de": "monitoramento@amanhecer.local",
        "return_path": "monitoramento@amanhecer.local",
        "reply_to": "secops@amanhecer.local",
        "para": "secops@amanhecer.local",
        "assunto": "[Alerta] Tentativas repetidas na conta legada svc_monitor",
        "data": "Thu, 17 Dec 2026 09:02:45 -0300",
        "auth_results": "mx.amanhecer.local; spf=pass; dkim=pass; dmarc=pass (p=REJECT)",
        "received": "from monitor.amanhecer.local (172.29.0.30) by mx.amanhecer.local with ESMTPS",
        "corpo": "Foram registradas múltiplas respostas HTTP 401 na rota /api/v0/legado usando svc_monitor.\nConsulte /api/v1/logs-json e /metrics para correlacionar o incidente.",
    },
    {
        "id": 5,
        "de": "rh@amanhecer.local",
        "return_path": "rh@amanhecer.local",
        "reply_to": "rh@amanhecer.local",
        "para": "lucas.prado@amanhecer.local",
        "assunto": "Checklist de publicação segura na Intranet",
        "data": "Thu, 17 Dec 2026 09:20:00 -0300",
        "auth_results": "mx.amanhecer.local; spf=pass; dkim=pass; dmarc=pass",
        "received": "from mail.amanhecer.local (172.29.0.30) by mx.amanhecer.local with ESMTPS",
        "corpo": "Lembrete antes de subir novas páginas:\n1) Remover /backup-publico/ e /app.js.map\n2) Ativar CSP, HSTS e HttpOnly nos cookies\n3) Limpar metadados EXIF dos arquivos.",
    },
    {
        "id": 6,
        "de": "auditoria@amanhecer.local",
        "return_path": "auditoria@amanhecer.local",
        "reply_to": "auditoria@amanhecer.local",
        "para": "equipe-sec@amanhecer.local",
        "assunto": "Resumo de DNS — Registros SPF, DKIM e DMARC do domínio amanhecer.local",
        "data": "Thu, 17 Dec 2026 09:45:00 -0300",
        "auth_results": "mx.amanhecer.local; spf=pass; dkim=pass; dmarc=pass (p=REJECT)",
        "received": "from mail.amanhecer.local (172.29.0.30) by mx.amanhecer.local with ESMTPS",
        "corpo": "Política alvo do domínio fictício:\n- SPF: v=spf1 ip4:172.29.0.30 -all\n- DMARC: v=DMARC1; p=reject; rua=mailto:dmarc@amanhecer.local\nUse este e-mail como referência para auditar as mensagens suspeitas da caixa postal.",
    },
]


def _render_eml(m: dict[str, Any]) -> str:
    return (
        f"Received: {m['received']}\r\n"
        f"Authentication-Results: {m['auth_results']}\r\n"
        f"From: {m['de']}\r\n"
        f"Return-Path: <{m['return_path']}>\r\n"
        f"Reply-To: {m['reply_to']}\r\n"
        f"To: {m['para']}\r\n"
        f"Date: {m['data']}\r\n"
        f"Subject: {m['assunto']}\r\n"
        f"Message-ID: <msg-{m['id']}@amanhecer.local>\r\n"
        f"MIME-Version: 1.0\r\n"
        f"Content-Type: text/plain; charset=utf-8\r\n"
        f"\r\n"
        f"{m['corpo']}\r\n"
    )


def _render_html(titulo: str, corpo: str) -> bytes:
    html = f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>{titulo}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; background: #0b0718; color: #ece7fb; max-width: 820px; margin: 40px auto; padding: 0 20px; line-height: 1.6; }}
    h1 {{ color: #c084fc; }}
    a {{ color: #22d3ee; }}
    code {{ background: #191233; padding: 2px 6px; border-radius: 4px; color: #7dd3fc; }}
    .box {{ background: #130d27; border: 1px solid #3b2468; border-radius: 10px; padding: 20px 24px; }}
  </style>
</head>
<body>
  <div class="box">{corpo}</div>
  <p style="margin-top:16px;font-size:0.85rem;color:#9b8ec2;"><a href="/">← Voltar ao índice da Intranet Lab</a></p>
</body>
</html>"""
    return html.encode("utf-8")


class WebLabHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return

    def _responder(self, status: int, content_type: str, body: bytes, extra_headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Allow", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.end_headers()

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path in ("/webmail", "/webmail/"):
            itens_html = "".join(
                f"<li><strong>#{m['id']}</strong> — <a href='/webmail/msg/{m['id']}'>{m['assunto']}</a> "
                f"<small>(De: <code>{m['de']}</code> | <a href='/webmail/raw/{m['id']}.eml'>baixar .eml</a>)</small></li>"
                for m in EMAILS_SIMULADOS
            )
            corpo = (
                "<h1>Amanhecer Mail — Caixa de Entrada Interna (Simulada)</h1>"
                "<p>Ambiente de e-mail isolado na rede local para análise de cabeçalhos RFC-5322, SPF, DKIM, DMARC e identificação defensiva de phishing.</p>"
                f"<ul>{itens_html}</ul>"
            )
            self._responder(200, "text/html; charset=utf-8", _render_html("Amanhecer Mail — Webmail Lab", corpo), {"Server": "Amanhecer-WebMail/1.0"})
            return

        if path.startswith("/webmail/msg/"):
            try:
                mid = int(path.rstrip("/").split("/")[-1])
            except ValueError:
                mid = -1
            msg = next((m for m in EMAILS_SIMULADOS if m["id"] == mid), None)
            if msg:
                corpo = (
                    f"<h1>{msg['assunto']}</h1>"
                    f"<p><b>De:</b> <code>{msg['de']}</code> · <b>Return-Path:</b> <code>{msg['return_path']}</code> · <b>Reply-To:</b> <code>{msg['reply_to']}</code></p>"
                    f"<p><b>Authentication-Results:</b> <code>{msg['auth_results']}</code></p>"
                    f"<p><b>Received:</b> <code>{msg['received']}</code></p>"
                    f"<pre style='background:#0b0718;padding:14px;border-radius:8px;white-space:pre-wrap;'>{msg['corpo']}</pre>"
                    f"<p><a href='/webmail/raw/{msg['id']}.eml'>Ver arquivo bruto (.eml)</a> · <a href='/webmail/'>← Caixa de Entrada</a></p>"
                )
                self._responder(200, "text/html; charset=utf-8", _render_html(f"E-mail #{mid}", corpo), {"Server": "Amanhecer-WebMail/1.0"})
                return

        if path.startswith("/webmail/raw/") and path.endswith(".eml"):
            try:
                mid = int(path.split("/")[-1].replace(".eml", ""))
            except ValueError:
                mid = -1
            msg = next((m for m in EMAILS_SIMULADOS if m["id"] == mid), None)
            if msg:
                self._responder(200, "message/rfc822; charset=utf-8", _render_eml(msg).encode("utf-8"), {"Server": "Amanhecer-WebMail/1.0"})
                return

        if path in ROTAS_BINARIAS:
            ctype, payload = ROTAS_BINARIAS[path]
            nome_arquivo = path.rsplit("/", 1)[-1]
            self._responder(
                200,
                ctype,
                payload,
                {
                    "Server": "Amanhecer-WebLab/2.1",
                    "Content-Disposition": f'attachment; filename="{nome_arquivo}"',
                    "X-Content-Type-Options": "nosniff",
                },
            )
            return

        if path.startswith("/legacy-lab/") and _responder_legado is not None:
            lab_id = path[len("/legacy-lab/"):].strip("/")
            if lab_id and "/" not in lab_id:
                resp_leg = _responder_legado(lab_id)
                if resp_leg is not None:
                    corpo_leg, hdrs_leg = resp_leg
                    hdrs = {"Server": "Amanhecer-WebLab/2.1"}
                    hdrs.update(hdrs_leg)
                    self._responder(200, "application/json; charset=utf-8", corpo_leg.encode("utf-8"), hdrs)
                    return

        if path in ROTAS_TEXTO:
            ctype, txt = ROTAS_TEXTO[path]
            hdrs = {"Server": "Amanhecer-WebLab/2.1"}
            if path in ROTAS_HEADERS:
                hdrs.update(ROTAS_HEADERS[path])
            self._responder(200, ctype, txt.encode("utf-8"), hdrs)
            return

        if path in PAGINAS_HTML:
            info = PAGINAS_HTML[path]
            self._responder(200, "text/html; charset=utf-8", _render_html(info["titulo"], info["body"]), info.get("headers"))
            return

        if not path.endswith("/") and (path + "/") in PAGINAS_HTML:
            info = PAGINAS_HTML[path + "/"]
            self._responder(200, "text/html; charset=utf-8", _render_html(info["titulo"], info["body"]), info.get("headers"))
            return

        # Qualquer outra rota temática de laboratório web retorna página didática dedicada
        if path.startswith("/lab/"):
            slug = path.strip("/").split("/")[-1]
            corpo = (
                f"<h1>Ambiente Web do Cenário: {slug}</h1>"
                f"<p>Página isolada na rede interna para inspeção de cabeçalhos, código-fonte e políticas HTTP do cenário <code>{slug}</code>.</p>"
                f"<!-- cenario={slug} | rede=amanhecer_net | dica=inspecione headers, /robots.txt e /api/v1/status -->"
                f"<p>Recursos relacionados: <a href='/headers-audit/'>Cabeçalhos</a> · <a href='/cookies-demo/'>Cookies</a> · <a href='/api-docs/'>API</a> · <a href='/backup-publico/'>Backups</a></p>"
            )
            self._responder(
                200,
                "text/html; charset=utf-8",
                _render_html(f"Lab Web — {slug}", corpo),
                {
                    "Server": "Amanhecer-WebLab/2.1",
                    "X-Lab-Scenario": slug,
                    "X-Content-Audit": "review-headers-and-source",
                },
            )
            return

        self._responder(
            404,
            "text/html; charset=utf-8",
            _render_html("404 — Não encontrado", f"<h1>404 — Rota não encontrada</h1><p>Caminho solicitado: <code>{path}</code></p>"),
            {"Server": "Amanhecer-WebLab/2.1"},
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor web interno dos CTFs da Amanhecer Labs.")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--porta", type=int, default=8085)
    args = parser.parse_args()
    srv = ThreadingHTTPServer((args.host, args.porta), WebLabHandler)
    print(f"[ok] amanhecer-web-labs ativo em http://{args.host}:{args.porta}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
