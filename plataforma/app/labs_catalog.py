"""
labs_catalog.py — Catálogo autossuficiente da plataforma Amanhecer Labs.

Todas as informações dos laboratórios (roteiro, como rodar, dicas, gabarito
e flags SHA-256) ficam armazenadas em plataforma/app/labs_data/*.json.
Para adicionar um novo lab, basta criar um novo arquivo JSON nessa pasta.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

LABS_DATA_DIR = Path(__file__).resolve().parent / "labs_data"
_CATALOG_LOCK = threading.Lock()
_CATALOG_CACHE: dict[str, Any] = {
    "assinatura": None,
    "brutos": [],
    "por_id": {},
    "mapa_trilhas": {},
    "mapa_flags": {},
    "catalogo_publico": None,
}

TRILHAS: list[dict[str, Any]] = [
    # ================= RED TEAM — OFFENSIVE =================
    {
        "id": "trilha-fundamentos",
        "equipe": "red",
        "titulo": "Red 01 — Fundamentos de Rede, Netcat & Hashes",
        "descricao": "Primeiros passos ofensivos em ambiente isolado: portas TCP, banners, HTTP manual, arquivos protegidos e formatos de hash.",
        "nivel": "Nível 1 · Iniciante",
        "cor": "#fb7185",
    },
    {
        "id": "trilha-web-inspecao",
        "equipe": "red",
        "titulo": "Red 02 — Reconhecimento Web Interno: HTML, Rotas & Backups",
        "descricao": "Mapeie páginas web hospedadas na rede local (127.0.0.1:8085): comentários HTML, robots.txt, sitemaps, backups e sourcemaps.",
        "nivel": "Nível 2 · Básico",
        "cor": "#fb7185",
    },
    {
        "id": "trilha-kali-arsenal",
        "equipe": "red",
        "titulo": "Red 03 — Ferramentas Essenciais do Kali na Prática",
        "descricao": "Domine o kit real de pentest/auditoria no Kali em alvos locais: nmap NSE, gobuster/ffuf, nikto, whatweb, curl+jq, john/hashcat e openssl.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#f43f5e",
    },
    {
        "id": "trilha-web-headers-apis",
        "equipe": "red",
        "titulo": "Red 04 — Mapeamento de Headers, Cookies, JWT & APIs",
        "descricao": "Identifique fraquezas em cabeçalhos HTTP (CSP, HSTS, CORS), cookies sem flags, tokens JWT e endpoints JSON locais.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#f43f5e",
    },
    {
        "id": "trilha-appsec-web",
        "equipe": "red",
        "titulo": "Red 05 — Segurança de Aplicações Web (Auditoria OWASP)",
        "descricao": "Avalie controles de acesso, gestão de sessões, validação de entradas, rate limiting e uploads em cenários web.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#e11d48",
    },
    {
        "id": "trilha-red-metodologia",
        "equipe": "red",
        "titulo": "Red 06 — Metodologia Red Team & Relatórios de Pentest",
        "descricao": "Estruture engajamentos autorizados: regras de escopo, mapeamento de superfície de ataque, priorização CVSS e relatório executivo.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#e11d48",
    },
    {
        "id": "trilha-caixa-preta",
        "equipe": "red",
        "titulo": "Red 07 — Operações Caixa-Preta: Rede & Infraestrutura",
        "descricao": "Operações completas sem roteiro fixo para consolidar metodologia de reconhecimento, correlação e documentação de riscos.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#fbbf24",
    },
    {
        "id": "trilha-web-operacoes",
        "equipe": "red",
        "titulo": "Red 08 — Operações Caixa-Preta: Web, E-mail & Intranet",
        "descricao": "12 operações ofensivas éticas finais combinando páginas web internas, webmail, APIs, cabeçalhos e logs na rede local.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#fbbf24",
    },
    {
        "id": "trilha-red-automacao-pentest",
        "equipe": "red",
        "titulo": "Red 09 — Programação & Automação para Pentest (Shell Script & Python)",
        "descricao": "Crie seus próprios scripts em Bash e Python para automatizar reconhecimento autorizado, coleta de banners, parsing de scans, inspeção HTTP, decodificação e geração de relatórios.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#f5c542",
    },
    {
        "id": "trilha-red-api-security",
        "equipe": "red",
        "titulo": "Red 10 — Segurança de APIs REST & GraphQL (OWASP API)",
        "descricao": "Audite controle de acesso por objeto, exposição excessiva de propriedades em JSON, introspecção GraphQL e rate limiting em APIs locais.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#fb7185",
    },
    # ================= BLUE TEAM — DEFENSIVE =================
    {
        "id": "trilha-investigacao",
        "equipe": "blue",
        "titulo": "Blue 01 — Higiene Web, Metadados EXIF & Triagem de Logs",
        "descricao": "Detecte arquivos temporários expostos, limpe metadados EXIF e identifique padrões de varredura em logs de acesso.",
        "nivel": "Nível 2 · Básico",
        "cor": "#22d3ee",
    },
    {
        "id": "trilha-email-local",
        "equipe": "blue",
        "titulo": "Blue 02 — Defesa de E-mail, Webmail & Anti-Phishing",
        "descricao": "Investigue a caixa de entrada simulada (/webmail/): cabeçalhos RFC-5322, arquivos .eml, SPF, DKIM, DMARC e anexos suspeitos.",
        "nivel": "Nível 2 · Básico",
        "cor": "#22d3ee",
    },
    {
        "id": "trilha-redes-pacotes",
        "equipe": "blue",
        "titulo": "Blue 03 — Monitoramento de Rede, DNS, TLS & Pacotes (.pcap)",
        "descricao": "Inspecione fluxos TCP/UDP com tshark/tcpdump, valide certificados TLS, audite DNS interno e defina segmentação por firewall.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#38bdf8",
    },
    {
        "id": "trilha-web-forense",
        "equipe": "blue",
        "titulo": "Blue 04 — Forense Web, OSINT Defensivo & Investigação Interna",
        "descricao": "Correlacione changelogs, diretórios internos, métricas /metrics, logs HTTP e feeds XML para rastrear exposições na intranet.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#60a5fa",
    },
    {
        "id": "trilha-linux-forense",
        "equipe": "blue",
        "titulo": "Blue 05 — Forense Linux, Integridade & Hardening",
        "descricao": "Audite permissões POSIX, processos/sockets, integridade por hashes SHA-256, tarefas cron, linha do tempo e hardening SSH.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#818cf8",
    },
    {
        "id": "trilha-automacao-scripts",
        "equipe": "blue",
        "titulo": "Blue 06 — Automação Defensiva com Python & Shell Script",
        "descricao": "Desenvolva scripts próprios em Bash e Python para auditar headers HTTP, analisar .eml, monitorar integridade e emitir alertas.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#818cf8",
    },
    {
        "id": "trilha-blue-soc-dfir",
        "equipe": "blue",
        "titulo": "Blue 07 — Operações SOC, Detecção & Resposta a Incidentes (DFIR)",
        "descricao": "Desafios avançados de SOC: correlação SIEM, threat hunting em logs, triagem de IoCs, contenção e relatório pós-incidente.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#34d399",
    },
    {
        "id": "trilha-blue-yara-artefatos",
        "equipe": "blue",
        "titulo": "Blue 08 — Análise Estática Segura, Assinaturas & Triagem de Artefatos",
        "descricao": "Pratique triagem estática sem execução: magic bytes, strings, assinaturas conceituais, redução de falsos positivos e resposta a incidentes.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#22d3ee",
    },
    # ================= PURPLE TEAM — MITRE & DETECÇÃO =================
    {
        "id": "trilha-purple-mitre",
        "equipe": "purple",
        "titulo": "Purple 01 — Simulação & Detecção MITRE ATT&CK",
        "descricao": "Una visão ofensiva e defensiva no mesmo cenário: observe técnicas mapeadas no MITRE ATT&CK e valide alertas e telemetria SOC.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#c084fc",
    },
    {
        "id": "trilha-purple-controles",
        "equipe": "purple",
        "titulo": "Purple 02 — Validação de Controles & Exercício Conjunto",
        "descricao": "Teste efetividade de regras Sigma/SIEM, gap analysis de logs, hardening comparativo e tabletop exercises.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#a855f7",
    },
    {
        "id": "trilha-purple-engenharia-deteccao",
        "equipe": "purple",
        "titulo": "Purple 03 — Engenharia de Detecção, Tuning & Métricas SOC",
        "descricao": "Reduza ruído de alertas, audite cobertura de detecção, ajuste limiares de falsos positivos e meça tempo médio de resposta (MTTD/MTTR).",
        "nivel": "Nível 5 · Avançado",
        "cor": "#c084fc",
    },
    # ================= DEVSECOPS — CONTAINERS & CI/CD =================
    {
        "id": "trilha-devsec-containers",
        "equipe": "devsecops",
        "titulo": "DevSec 01 — Segredos em Git, Dockerfiles & Containers",
        "descricao": "Audite Dockerfiles, detecte segredos em histórico Git e .env, revise docker-compose e analise relatórios SAST locais.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#10b981",
    },
    {
        "id": "trilha-devsec-cicd",
        "equipe": "devsecops",
        "titulo": "DevSec 02 — Pipelines CI/CD, SBOM & Supply Chain",
        "descricao": "Aplique menor privilégio em pipelines, gere inventários SBOM, valide assinaturas SHA-256 e revise políticas IaC.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#34d399",
    },
    {
        "id": "trilha-devsec-k8s-iac",
        "equipe": "devsecops",
        "titulo": "DevSec 03 — Kubernetes Hardening, Terraform IaC & Policy-as-Code",
        "descricao": "Audite manifestos Kubernetes (RBAC, NetworkPolicy, SecurityContext), planos Terraform, políticas OPA e gestão segura de segredos.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#10b981",
    },
    # ================= OSINT — INVESTIGAÇÃO & MISTÉRIO =================
    {
        "id": "trilha-osint-dossies",
        "equipe": "osint",
        "titulo": "OSINT 01 — Dossiês, Metadados & Rastreamento na Intranet",
        "descricao": "Investigue histórias de mistério na intranet fictícia conectando diretórios internos, metadados, changelogs e registros locais.",
        "nivel": "Nível 2 · Básico",
        "cor": "#fb923c",
    },
    {
        "id": "trilha-osint-investigacao",
        "equipe": "osint",
        "titulo": "OSINT 02 — Correlação de Perfis, DNS/WHOIS & Caso Arquivado",
        "descricao": "Correlacione registros WHOIS/SPF, pivotamento de nicknames, pistas temporais e vazamentos fictícios em casos investigativos.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#f59e0b",
    },
    {
        "id": "trilha-osint-documentos-infra",
        "equipe": "osint",
        "titulo": "OSINT 03 — Certificados, Subdomínios, Metadados & Dossiê Final",
        "descricao": "Investigue logs de transparência de certificados, metadados de documentos, ativos esquecidos e cadeia de fornecedores na intranet.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#fb923c",
    },
    # ================= CRYPTO & ESTEGO — CTF CLÁSSICO =================
    {
        "id": "trilha-crypto-cifras",
        "equipe": "crypto",
        "titulo": "Crypto 01 — Encodings, Cifras & Análise de Arquivos",
        "descricao": "Decodifique camadas Base64/Base32/Hex, analise cifras clássicas, operações XOR e inspecione certificados X.509 com OpenSSL.",
        "nivel": "Nível 2 · Básico",
        "cor": "#f472b6",
    },
    {
        "id": "trilha-crypto-estego",
        "equipe": "crypto",
        "titulo": "Crypto 02 — Esteganografia, Binários & Reversa Básica",
        "descricao": "Identifique magic bytes, arquivos concatenados, strings ocultas, deofuscação de scripts Python/Shell e assinaturas HMAC.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#ec4899",
    },
    {
        "id": "trilha-crypto-moderna-assinaturas",
        "equipe": "crypto",
        "titulo": "Crypto 03 — Criptografia Moderna: AES, RSA, KDFs & Assinaturas",
        "descricao": "Audite modos de operação simétricos (GCM vs ECB), rotação de chaves, derivação de senhas (Argon2id/scrypt) e verificação de assinaturas.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#f472b6",
    },
    # ================= CLOUD SECURITY — IAM, STORAGE & LOGS =================
    {
        "id": "trilha-cloud-iam-storage",
        "equipe": "cloud",
        "titulo": "Cloud 01 — Auditoria Cloud: IAM, Buckets, IMDS & Logs",
        "descricao": "Audite políticas IAM de menor privilégio, buckets de armazenamento, proteção de metadados (IMDSv2) e logs de trilha de auditoria na nuvem.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#38bdf8",
    },
    {
        "id": "trilha-cloud-redes-vpc",
        "equipe": "cloud",
        "titulo": "Cloud 02 — Redes Cloud, VPC, Security Groups & WAF",
        "descricao": "Revise segmentação de sub-redes privadas/públicas, Security Groups abertos para 0.0.0.0/0, Flow Logs, TLS em Load Balancers e regras WAF.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#0ea5e9",
    },
    {
        "id": "trilha-cloud-kubernetes-serverless",
        "equipe": "cloud",
        "titulo": "Cloud 03 — Kubernetes Cloud, Secrets Manager & Resposta",
        "descricao": "Audite clusters gerenciados, gestão de segredos em cofre KMS, funções serverless com privilégio mínimo e resposta a incidentes em nuvem.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#0284c7",
    },
    # ================= AI & LLM SECURITY =================
    {
        "id": "trilha-ai-llm-seguranca",
        "equipe": "ai",
        "titulo": "AI 01 — Segurança de IA, LLMs & Guardrails (OWASP LLM)",
        "descricao": "Audite riscos em aplicações com LLMs: Prompt Injection defensivo, vazamento de system prompt, higiene de RAG, sanitização de saídas e limites de API.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#a78bfa",
    },
    # ================= ACTIVE DIRECTORY & IDENTITY =================
    {
        "id": "trilha-ad-identity-hardening",
        "equipe": "ad",
        "titulo": "AD 01 — Auditoria Active Directory, Kerberos & Identidade",
        "descricao": "Fortaleça domínios corporativos: modelo em camadas (Tiering), revisão de GPO/SYSVOL, LDAPS/SMB signing, contas gMSA e triagem de logs de domínio.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#60a5fa",
    },
    # ================= MOBILE SECURITY (ANDROID & iOS) =================
    {
        "id": "trilha-mobile-masvs-fundamentos",
        "equipe": "mobile",
        "titulo": "Mobile 01 — Segurança Mobile: Android, iOS & OWASP MASVS",
        "descricao": "Audite aplicativos móveis: AndroidManifest, armazenamento local seguro (Keystore/Keychain), deep links, certificate pinning e revisão estática de APK.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#34d399",
    },
    # ================= IoT, HARDWARE & WIRELESS =================
    {
        "id": "trilha-iot-hardware-wireless",
        "equipe": "iot",
        "titulo": "IoT 01 — Segurança de IoT, Firmware, Wi-Fi & Rádio",
        "descricao": "Audite redes Wi-Fi (WPA3/PMF), brokers MQTT, firmwares embarcados estaticamente, proteção de UART/JTAG e defesas para BLE, NFC e Sub-GHz.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#fb923c",
    },
    # ================= ENGENHARIA REVERSA & BINÁRIOS =================
    {
        "id": "trilha-reversa-binarios-elf",
        "equipe": "reversing",
        "titulo": "Rev 01 — Engenharia Reversa Estática & Segurança de Binários",
        "descricao": "Analise cabeçalhos ELF, proteções de compilação (ASLR, NX, Canary, PIE, RELRO), deofuscação estática, memória segura em C/C++ e bibliotecas .so.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#f43f5e",
    },
    # ================= DATABASE & DATA SECURITY =================
    {
        "id": "trilha-database-data-security",
        "equipe": "database",
        "titulo": "DB 01 — Segurança de Bancos de Dados (SQL, NoSQL & Cache)",
        "descricao": "Aplique hardening em PostgreSQL, MongoDB e Redis: menor privilégio, consultas parametrizadas, criptografia TDE, mascaramento e auditoria de dados.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#2dd4bf",
    },
    # ================= GRC, PRIVACIDADE & LGPD =================
    {
        "id": "trilha-grc-lgpd-compliance",
        "equipe": "grc",
        "titulo": "GRC 01 — Governança, Riscos, ISO 27001 & Privacidade (LGPD)",
        "descricao": "Estruture programas de segurança: inventário LGPD, matriz de riscos, controles ISO 27001/NIST CSF, avaliação de terceiros (TPRM) e reporte regulatório.",
        "nivel": "Nível 2 · Básico",
        "cor": "#facc15",
    },
    # ================= OT / ICS & REDES INDUSTRIAIS =================
    {
        "id": "trilha-ot-ics-industrial",
        "equipe": "ot",
        "titulo": "OT 01 — Segurança Industrial: Modelo Purdue, ICS & Monitoramento",
        "descricao": "Proteja ambientes industriais críticos: segmentação IT/OT (Purdue), protocolos legados, acesso remoto seguro, sensores passivos e continuidade operacional.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#f97316",
    },
]


def _assinatura_diretorio() -> tuple[int, float]:
    """Calcula assinatura leve (qtd arquivos, maior mtime) para invalidar cache automaticamente."""
    if not LABS_DATA_DIR.exists():
        return (0, 0.0)
    arquivos = list(LABS_DATA_DIR.glob("*.json"))
    if not arquivos:
        return (0, 0.0)
    max_mtime = max(a.stat().st_mtime for a in arquivos)
    return (len(arquivos), max_mtime)


def _garantir_cache() -> dict[str, Any]:
    assinatura = _assinatura_diretorio()
    with _CATALOG_LOCK:
        if _CATALOG_CACHE["assinatura"] == assinatura and _CATALOG_CACHE["catalogo_publico"] is not None:
            return _CATALOG_CACHE

        registros: list[dict[str, Any]] = []
        if LABS_DATA_DIR.exists():
            for arquivo in sorted(LABS_DATA_DIR.glob("*.json")):
                try:
                    dado = json.loads(arquivo.read_text(encoding="utf-8"))
                    if isinstance(dado, dict) and dado.get("id"):
                        dado["_arquivo"] = arquivo.name
                        registros.append(dado)
                except (OSError, json.JSONDecodeError):
                    continue
        registros.sort(key=lambda item: (int(item.get("ordem", 999)), str(item.get("id", ""))))

        por_id = {item["id"]: item for item in registros}

        mapa_trilhas: dict[str, list[str]] = {t["id"]: [] for t in TRILHAS}
        for lab in registros:
            tid = lab.get("trilha_id", "")
            if tid in mapa_trilhas:
                mapa_trilhas[tid].append(lab["id"])

        mapa_flags: dict[str, list[dict[str, Any]]] = {}
        for lab in registros:
            mapa_flags[lab["id"]] = [
                f
                for f in lab.get("flags", [])
                if isinstance(f, dict) and f.get("id") and f.get("sha256")
            ]

        equipe_por_trilha = {t["id"]: t.get("equipe", "red") for t in TRILHAS}
        trilhas_enriquecidas: list[dict[str, Any]] = []
        ultimo_por_equipe: dict[str, dict[str, str]] = {}
        for t in TRILHAS:
            eq = t.get("equipe", "red")
            prev = ultimo_por_equipe.get(eq)
            item = dict(t)
            item["requisito_trilha_id"] = prev["id"] if prev else None
            item["requisito_trilha_titulo"] = prev["titulo"] if prev else None
            trilhas_enriquecidas.append(item)
            ultimo_por_equipe[eq] = {"id": t["id"], "titulo": t["titulo"]}

        ultimo_lab_por_trilha: dict[str, str] = {}
        for lab in registros:
            tid = lab.get("trilha_id", "")
            if tid:
                ultimo_lab_por_trilha[tid] = lab["id"]

        labs_publicos: list[dict[str, Any]] = []
        for lab in registros:
            flags_brutas = mapa_flags.get(lab["id"], [])
            flags_publicas = [
                {
                    "id": f["id"],
                    "titulo": f.get("titulo", f["id"]),
                    "descricao": f.get("descricao", ""),
                    "pontos": int(f.get("pontos", 0)),
                }
                for f in flags_brutas
            ]
            total_pontos = sum(f["pontos"] for f in flags_publicas)
            trilha_id = lab.get("trilha_id", "")
            como_rodar_limpo = dict(lab.get("como_rodar", {"resumo": "", "portas": []}))
            como_rodar_limpo.pop("terminal_atacante", None)
            como_rodar_limpo["containers"] = [
                c for c in como_rodar_limpo.get("containers", []) if c != "amanhecer-lab01-atacante"
            ]
            labs_publicos.append(
                {
                    "id": lab["id"],
                    "codigo": lab.get("codigo", ""),
                    "trilha_id": trilha_id,
                    "equipe": lab.get("equipe") or equipe_por_trilha.get(trilha_id, "red"),
                    "is_boss": bool(lab.get("is_boss")) or (ultimo_lab_por_trilha.get(trilha_id) == lab["id"]),
                    "ferramentas": _extrair_ferramentas_lab(lab),
                    "titulo": lab.get("titulo", lab["id"]),
                    "resumo": lab.get("resumo", ""),
                    "modo": lab.get("modo", "Guiado"),
                    "pontos": total_pontos,
                    "flags": flags_publicas,
                    "como_rodar": como_rodar_limpo,
                    "dicas": lab.get("dicas", []),
                    "comandos_dicas": lab.get("comandos_dicas", []),
                    "conteudo": lab.get("conteudo", ""),
                    "gabarito": lab.get("gabarito", ""),
                    "arquivo_fonte": f"plataforma/app/labs_data/{lab.get('_arquivo', '')}",
                }
            )

        _CATALOG_CACHE["assinatura"] = assinatura
        _CATALOG_CACHE["brutos"] = registros
        _CATALOG_CACHE["por_id"] = por_id
        _CATALOG_CACHE["mapa_trilhas"] = mapa_trilhas
        _CATALOG_CACHE["mapa_flags"] = mapa_flags
        _CATALOG_CACHE["catalogo_publico"] = {"trilhas": trilhas_enriquecidas, "labs": labs_publicos}
        return _CATALOG_CACHE


def carregar_labs_brutos() -> list[dict[str, Any]]:
    """Retorna todos os arquivos JSON de plataforma/app/labs_data/ ordenados por 'ordem' (com cache)."""
    return _garantir_cache()["brutos"]


def obter_lab_por_id(lab_id: str) -> dict[str, Any] | None:
    return _garantir_cache()["por_id"].get(lab_id)


def mapa_trilhas_labs() -> dict[str, list[str]]:
    """Retorna { trilha_id: [lab_id, ...] } para cálculo automático de trilhas concluídas e nível."""
    return _garantir_cache()["mapa_trilhas"]


def trilhas_desbloqueadas_para_usuario(labs_concluidos: list[str] | set[str]) -> dict[str, dict[str, Any]]:
    """
    Calcula o status de desbloqueio sequencial das trilhas por equipe (Red Team e Blue Team).
    Apenas a 1ª trilha de cada divisão começa liberada; cada trilha seguinte exige 100% da anterior.
    """
    concluidos_set = set(labs_concluidos or [])
    mapa = mapa_trilhas_labs()
    status: dict[str, dict[str, Any]] = {}

    for equipe in (
        "red",
        "blue",
        "purple",
        "devsecops",
        "osint",
        "crypto",
        "cloud",
        "ai",
        "ad",
        "mobile",
        "iot",
        "reversing",
        "database",
        "grc",
        "ot",
    ):
        grupo = [t for t in TRILHAS if t.get("equipe", "red") == equipe]
        anterior_desbloqueada = True
        anterior_concluida = True
        anterior_id: str | None = None
        anterior_titulo: str | None = None

        for idx, trilha in enumerate(grupo):
            tid = trilha["id"]
            labs_ids = mapa.get(tid, [])
            concluida = bool(labs_ids) and all(lid in concluidos_set for lid in labs_ids)
            desbloqueada = True if idx == 0 else (anterior_desbloqueada and anterior_concluida)

            status[tid] = {
                "desbloqueada": desbloqueada,
                "concluida": concluida,
                "requisito_trilha_id": None if idx == 0 else anterior_id,
                "requisito_trilha_titulo": None if idx == 0 else anterior_titulo,
            }

            anterior_desbloqueada = desbloqueada
            anterior_concluida = concluida
            anterior_id = tid
            anterior_titulo = trilha["titulo"]

    return status


def verificar_acesso_lab(lab_id: str, labs_concluidos: list[str] | set[str]) -> tuple[bool, str]:
    """Retorna (permitido, mensagem_erro) conforme a progressão sequencial das trilhas."""
    lab = obter_lab_por_id(lab_id)
    if not lab:
        return False, "Laboratório não encontrado."
    tid = lab.get("trilha_id", "")
    progresso = trilhas_desbloqueadas_para_usuario(labs_concluidos)
    info = progresso.get(tid)
    if info and not info["desbloqueada"]:
        req_titulo = info.get("requisito_trilha_titulo") or "a trilha anterior"
        return (
            False,
            f"Trilha bloqueada! Conclua todos os labs de '{req_titulo}' para liberar este laboratório.",
        )
    return True, ""


def mapa_flags_todos_labs() -> dict[str, list[dict[str, Any]]]:
    """Retorna { lab_id: [ {id, titulo, descricao, pontos, sha256}, ... ] } para validação server-side."""
    return _garantir_cache()["mapa_flags"]


FERRAMENTAS_CONHECIDAS = [
    "nmap",
    "nc",
    "curl",
    "john",
    "hashcat",
    "tshark",
    "tcpdump",
    "python",
    "bash",
    "openssl",
    "exiftool",
    "jq",
    "grep",
    "awk",
    "git",
    "docker",
    "strings",
    "xxd",
    "ffuf",
    "gobuster",
    "nikto",
    "whatweb",
    "base64",
    "binwalk",
    "dig",
    "sha256sum",
    "zip2john",
    "hashid",
]


def _extrair_ferramentas_lab(lab: dict[str, Any]) -> list[str]:
    blob = " ".join(
        [
            str(lab.get("titulo", "")),
            str(lab.get("resumo", "")),
            " ".join(
                f"{c.get('ferramenta', '')} {c.get('parametros', '')}"
                for c in (lab.get("comandos_dicas") or [])
                if isinstance(c, dict)
            ),
        ]
    ).lower()
    encontradas: list[str] = []
    for tool in FERRAMENTAS_CONHECIDAS:
        if tool == "nc":
            if " nc " in f" {blob} " or "netcat" in blob or "nc -" in blob:
                encontradas.append("nc")
        elif tool in blob:
            encontradas.append(tool)
    return encontradas


def carregar_catalogo() -> dict[str, Any]:
    return _garantir_cache()["catalogo_publico"]
