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
}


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
        if path in ROTAS_TEXTO:
            ctype, txt = ROTAS_TEXTO[path]
            self._responder(200, ctype, txt.encode("utf-8"), {"Server": "Amanhecer-WebLab/2.1"})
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
