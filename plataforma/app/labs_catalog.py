"""
labs_catalog.py — Catálogo autossuficiente da plataforma Amanhecer Labs.

Todas as informações dos laboratórios (roteiro, como rodar, dicas, gabarito
e flags SHA-256) ficam armazenadas em plataforma/app/labs_data/*.json.
Para adicionar um novo lab, basta criar um novo arquivo JSON nessa pasta.
"""

from __future__ import annotations

import hashlib
import json
import random
import secrets
import threading
from datetime import datetime, timezone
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
    {
        "id": "trilha-red-arena-interativa",
        "equipe": "red",
        "titulo": "Red 11 — Arena Prática: Artefatos Reais (.pcap, .png, .zip, ELF) & API SQLite",
        "descricao": "Pratique com arquivos binários reais baixáveis (tshark, exiftool, sha256sum, strings) e interaja ao vivo com uma API REST/SQLite com JWT, ownership e rate limit.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#00F090",
    },
    {
        "id": "trilha-red-clientside-codereview",
        "equipe": "red",
        "titulo": "Red 12 — Client-Side Moderno & Secure Code Review Multi-Linguagem",
        "descricao": "Audite WebSockets, postMessage, SameSite/CSRF, cache poisoning e revisão defensiva de código em JS/TS, Go, Java e C++/Rust (memory safety).",
        "nivel": "Nível 5 · Avançado",
        "cor": "#e11d48",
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
    {
        "id": "trilha-blue-windows-memoria",
        "equipe": "blue",
        "titulo": "Blue 09 — Forense Windows, Artefatos & Análise de Memória RAM",
        "descricao": "Investigue logs de eventos Windows, artefatos de execução, serviços persistentes, árvore de processos e conexões de rede em memória RAM.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#38bdf8",
    },
    {
        "id": "trilha-blue-siem-live",
        "equipe": "blue",
        "titulo": "Blue 10 — Engenharia de Detecção SIEM, Sigma & YARA (Motor Ao Vivo)",
        "descricao": "Baixe telemetria JSONL ao vivo no container amanhecer-siem-lab (porta 8087), escreva regras Sigma/YARA reais e alcance Precision >= 90% e Recall 100%.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#0284c7",
    },
    {
        "id": "trilha-blue-kql-hardening",
        "equipe": "blue",
        "titulo": "Blue 11 — Queries KQL/SPL/Wazuh, Sysmon XML & Hardening Windows/Linux",
        "descricao": "Domine consultas KQL (Sentinel) e SPL (Splunk), OpenTelemetry/Wazuh, baseline Sysmon XML, GPO/AppLocker/WDAC no Windows e SELinux/AppArmor/eBPF no Linux.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#0ea5e9",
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
    {
        "id": "trilha-purple-cyber-range",
        "equipe": "purple",
        "titulo": "Purple 04 — Cyber Range Multi-Container (Topologias 2–3 Nós)",
        "descricao": "Operações simultâneas com 2 ou 3 containers ativos na mesma rede: audite o serviço, correlacione evidências no SIEM e valide a remediação ao vivo.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#9333ea",
    },
    {
        "id": "trilha-purple-capstone-final",
        "equipe": "purple",
        "titulo": "Purple 05 — CTF Capstone Final: Operação Mestre Amanhecer",
        "descricao": "Prova prática suprema estilo campeonato combinando os 19 artefatos reais baixáveis e operações multi-container de até 4 nós simultâneos.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#f59e0b",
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
    {
        "id": "trilha-devsec-linux-ssh-live",
        "equipe": "devsecops",
        "titulo": "DevSec 04 — Auditoria Linux SSH, Hardening CIS & Artefatos Reais",
        "descricao": "Conecte via SSH ao container amanhecer-linux-box (porta 2222) para auditar auth.log, permissões, cron/systemd, portas e inspecionar artefatos reais (.pem, .eml, .tar.gz, .jsonl).",
        "nivel": "Nível 6 · Especialista",
        "cor": "#059669",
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
    {
        "id": "trilha-crypto-pki-pqc",
        "equipe": "crypto",
        "titulo": "Crypto 04 — PKI Enterprise, mTLS, ACME & Criptografia Pós-Quântica (PQC)",
        "descricao": "Projete hierarquia CA raiz/intermediária, OCSP/CRL, mTLS com rotação ACME, HSM e migração para algoritmos NIST FIPS 203/204 (ML-KEM e ML-DSA).",
        "nivel": "Nível 6 · Especialista",
        "cor": "#ec4899",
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
    {
        "id": "trilha-cloud-remediacao-live",
        "equipe": "cloud",
        "titulo": "Cloud 04 — Remediação IAM, Storage & Patch-and-Verify (Motor Ao Vivo)",
        "descricao": "Envie correções reais de políticas IAM, buckets privados, Dockerfile, Kubernetes SecurityContext e Nginx ao validador ao vivo na porta 8089.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#0369a1",
    },
    {
        "id": "trilha-cloud-multicloud-azure-gcp",
        "equipe": "cloud",
        "titulo": "Cloud 05 — Multi-Cloud: Azure Entra ID, GCP IAM & Workload Identity",
        "descricao": "Domine equivalentes de segurança em nuvem além da AWS: Azure Entra ID/Conditional Access, NSG/Private Link, GCP Org Policies, WIF e CSPM unificado.",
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
    {
        "id": "trilha-ai-operacoes-governanca",
        "equipe": "ai",
        "titulo": "AI 02 — Operações de IA Segura: Agentes, Supply Chain & Auditoria",
        "descricao": "Consolide governança de IA: menor privilégio em ferramentas de agentes, procedência e integridade SHA-256 de modelos, redação de PII, logs sem vazamento e regressão de guardrails.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#8b5cf6",
    },
    {
        "id": "trilha-ai-rag-atlas-mcp",
        "equipe": "ai",
        "titulo": "AI 03 — MITRE ATLAS, Segurança de RAG, Vector DBs & Ferramentas MCP",
        "descricao": "Aplique MITRE ATLAS, isolamento por tenant em pipelines RAG/embeddings, segurança em servidores MCP/tool-use e métricas defensivas de guardrails.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#7c3aed",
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
    {
        "id": "trilha-ad-defesa-identidade-avancada",
        "equipe": "ad",
        "titulo": "AD 02 — Defesa de Domínio Avançada: ADCS, Delegação & Identidade Híbrida",
        "descricao": "Audite templates ADCS, restrinja delegação Kerberos, proteja servidores de sincronização híbrida, revise ACLs críticas de OUs e valide backups offline de AD.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#3b82f6",
    },
    {
        "id": "trilha-ad-tier0-paw-bloodhound",
        "equipe": "ad",
        "titulo": "AD 03 — Tier 0, Estações PAW, Entra Hybrid & Grafos Defensivos",
        "descricao": "Isole ativos Tier 0 com PAWs dedicadas, audite caminhos de privilégio em grafos defensivos (estilo BloodHound) e endureça sincronização híbrida.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#1d4ed8",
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
    {
        "id": "trilha-mobile-apis-resiliencia",
        "equipe": "mobile",
        "titulo": "Mobile 02 — Resiliência, Biometria, APIs Mobile & CI/CD Mobile",
        "descricao": "Implemente biometria vinculada a hardware, rotação segura de tokens OAuth2, revisão de SDKs de terceiros, atestação Play Integrity/App Attest e assinatura de releases.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#10b981",
    },
    {
        "id": "trilha-mobile-webviews-pinning-attest",
        "equipe": "mobile",
        "titulo": "Mobile 03 — WebViews, Deep Links, Certificate Pinning & App Links",
        "descricao": "Endureça Android WebViews, valide App Links/Universal Links verificados, configure pinning com rotação de backup e revise o AndroidManifest.xml real.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#059669",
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
    {
        "id": "trilha-iot-redes-gestao-frota",
        "equipe": "iot",
        "titulo": "IoT 02 — Gestão de Frotas IoT, Provisionamento PKI & Monitoramento",
        "descricao": "Gerencie frotas IoT ponta a ponta: provisionamento PKI X.509/mTLS, atualizações OTA assinadas com anti-rollback, SBOM de firmware, segmentação VLAN e descomissionamento.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#f97316",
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
    {
        "id": "trilha-reversa-hardening-analise",
        "equipe": "reversing",
        "titulo": "Rev 02 — Análise Estática Avançada, Sanitizers, Fuzzing & Assinatura",
        "descricao": "Eleve a maturidade de binários nativos: ASan/UBSan em CI, fuzzing contínuo de parsers, flags FORTIFY_SOURCE/CFI, confinamento seccomp e assinatura criptográfica.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#e11d48",
    },
    {
        "id": "trilha-reversa-pe-macros-memory",
        "equipe": "reversing",
        "titulo": "Rev 03 — Triagem PE Windows, Documentos/PDF & Memory Safety (Rust)",
        "descricao": "Inspecione cabeçalhos PE (Authenticode/ASLR/DEP), triagem estática segura de documentos Office/PDF e migração de parsers críticos de C/C++ para Rust.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#be123c",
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
    {
        "id": "trilha-database-resiliencia-auditoria",
        "equipe": "database",
        "titulo": "DB 02 — Alta Disponibilidade, RLS, DLP & Governança de Dados",
        "descricao": "Aplique isolamento multi-tenant com Row-Level Security (FORCE RLS), descoberta DLP, credenciais dinâmicas, timeouts anti-DoS e recuperação PITR em backups imutáveis.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#14b8a6",
    },
    {
        "id": "trilha-database-datalakes-vector",
        "equipe": "database",
        "titulo": "DB 03 — Data Lakes, Warehouses (BigQuery/Snowflake) & Vector DBs",
        "descricao": "Proteja plataformas analíticas modernas: mascaramento dinâmico de colunas, políticas de retenção, segregação em Data Lakes e auditoria de índices vetoriais.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#0d9488",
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
    {
        "id": "trilha-grc-auditoria-continuidade",
        "equipe": "grc",
        "titulo": "GRC 02 — Auditoria Contínua, Continuidade (BCM) & Métricas Executivas",
        "descricao": "Opere auditoria contínua baseada em evidências automatizadas, planos de continuidade (BIA/RTO/RPO), gestão de exceções de risco, classificação de dados e KRIs executivos.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#eab308",
    },
    {
        "id": "trilha-grc-crise-forense-legal",
        "equipe": "grc",
        "titulo": "GRC 03 — Forense Judicial, Cadeia de Custódia & Crise Ransomware (ANPD)",
        "descricao": "Conduza resposta jurídica e executiva: cadeia de custódia com hash, playbook de ransomware, notificação ANPD/LGPD (72h) e recuperação limpa de backups imutáveis.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#ca8a04",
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
    {
        "id": "trilha-ot-resposta-resiliencia",
        "equipe": "ot",
        "titulo": "OT 02 — Resposta a Incidentes Industriais, Hardening IHM & Resiliência",
        "descricao": "Prepare plantas industriais para incidentes: hardening de IHMs e controle de USB, detecção passiva de tráfego ICS, contenção preservando SIS/Safety e tabletops Planta+SOC.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#ea580c",
    },
    {
        "id": "trilha-ot-protocolos-iec62443",
        "equipe": "ot",
        "titulo": "OT 03 — Protocolos ICS (Modbus, DNP3, OPC UA, BACnet) & IEC 62443",
        "descricao": "Audite telemetria real Modbus TCP, autenticação em OPC UA, segmentação por zonas e conduítes IEC 62443 e proteção de redes prediais BACnet.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#c2410c",
    },
    # ================= SECURITY ARCHITECTURE & THREAT MODELING =================
    {
        "id": "trilha-secarch-threat-modeling",
        "equipe": "secarch",
        "titulo": "SecArch 01 — Arquitetura Segura, STRIDE, Zero Trust & OAuth2",
        "descricao": "Aplique segurança desde o design: modelagem de ameaças STRIDE, fronteiras de confiança, Zero Trust, OAuth2/OIDC com PKCE e Passkeys FIDO2.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#818cf8",
    },
    {
        "id": "trilha-secarch-cloud-resiliencia",
        "equipe": "secarch",
        "titulo": "SecArch 02 — Arquitetura Multi-Tenant, ADRs, Segredos & Resiliência",
        "descricao": "Projete plataformas cloud maduras: ADRs com requisitos de segurança, isolamento multi-tenant, Workload Identity sem segredos fixos, padrões fail-closed e telemetria limpa.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#6366f1",
    },
    {
        "id": "trilha-secarch-api-graphql-live",
        "equipe": "secarch",
        "titulo": "SecArch 03 — OpenAPI, GraphQL, OAuth2 PKCE & Código Seguro (Ao Vivo)",
        "descricao": "Valide schemas OpenAPI, limites de profundidade GraphQL, verificação criptográfica OAuth2 PKCE S256, CORS estrito e consultas SQL parametrizadas na porta 8089.",
        "nivel": "Nível 6 · Especialista",
        "cor": "#4f46e5",
    },
    # ================= CYBER THREAT INTELLIGENCE =================
    {
        "id": "trilha-cti-inteligencia-ameacas",
        "equipe": "cti",
        "titulo": "CTI 01 — Inteligência de Ameaças: Diamond Model, TLP & STIX",
        "descricao": "Domine o ciclo de inteligência de ameaças, Diamond Model, Pirâmide da Dor, protocolo TLP 2.0 e pacotes STIX/TAXII.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#e879f9",
    },
    {
        "id": "trilha-cti-operacionalizacao",
        "equipe": "cti",
        "titulo": "CTI 02 — Operacionalização de CTI: Feeds, Enriquecimento SOC & Briefings",
        "descricao": "Transforme CTI em ação defensiva: curadoria de feeds com baixa taxa de falsos positivos, enriquecimento automático no SOC, PIRs, análise de tendências e briefings BLUF.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#d946ef",
    },
    # ================= SOCIAL ENGINEERING DEFENSE =================
    {
        "id": "trilha-soceng-defesa-humana",
        "equipe": "soceng",
        "titulo": "SocEng 01 — Defesa contra Engenharia Social, Vishing & Física",
        "descricao": "Fortaleça o fator humano contra vishing, smishing/quishing, pretexting no helpdesk, invasão física (tailgating) e mídias USB.",
        "nivel": "Nível 2 · Básico",
        "cor": "#fb7185",
    },
    {
        "id": "trilha-soceng-simulacoes-metricas",
        "equipe": "soceng",
        "titulo": "SocEng 02 — Programa de Conscientização, Verificação & Métricas",
        "descricao": "Construa cultura defensiva madura: dupla aprovação out-of-band, botão de reporte com cultura não punitiva, métricas de tempo de reporte, treinamento por função e proteção de e-mail.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#f43f5e",
    },
    # ================= WEB3 & SMART CONTRACT SECURITY =================
    {
        "id": "trilha-web3-smart-contracts",
        "equipe": "web3",
        "titulo": "Web3 01 — Segurança de Smart Contracts, Custódia & Transações",
        "descricao": "Audite vulnerabilidades conceituais em contratos inteligentes (reentrância, controle de acesso, oráculos), custódia multisig/MPC e assinaturas.",
        "nivel": "Nível 4 · Intermediário+",
        "cor": "#4ade80",
    },
    {
        "id": "trilha-web3-governanca-monitoramento",
        "equipe": "web3",
        "titulo": "Web3 02 — Monitoramento On-Chain, Governança, Upgrades & Resposta",
        "descricao": "Opere protocolos Web3 com segurança: revisão de proxies e storage layout, governança resistente a flash-loans, sentinelas on-chain, circuit breakers e portões de invariantes pré-deploy.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#22c55e",
    },
    # ================= NETWORK SECURITY & PERIMETER (20ª DIVISÃO) =================
    {
        "id": "trilha-netsec-perimetro-vpn",
        "equipe": "netsec",
        "titulo": "NetSec 01 — Redes Corporativas: VLANs, Firewalls, WireGuard & DNSSEC",
        "descricao": "Defenda o perímetro e o campus corporativo: 802.1X/NAC, políticas nftables/NGFW, VPNs WireGuard/IPsec, DNSSEC, segurança IPv6 e proteção de roteamento BGP/OSPF.",
        "nivel": "Nível 3 · Intermediário",
        "cor": "#14b8a6",
    },
    {
        "id": "trilha-netsec-wireless-voip",
        "equipe": "netsec",
        "titulo": "NetSec 02 — Wireless Enterprise (WPA3/802.1X), BLE & Segurança VoIP/SIP",
        "descricao": "Proteja redes sem fio e telefonia IP: WPA3 Enterprise, mitigação BLE, segmentação VoIP/PBX, criptografia SIP/SRTP e prevenção de fraude telecom.",
        "nivel": "Nível 5 · Avançado",
        "cor": "#0d9488",
    },
]


CARREIRAS: list[dict[str, Any]] = [
    {
        "id": "carreira-soc-jr",
        "titulo": "Analista SOC & Blue Team Júnior",
        "descricao": "Do básico de logs e anti-phishing até monitoramento de rede, forense Windows/RAM, SOC/DFIR e Inteligência de Ameaças.",
        "badge": "SOC / DFIR",
        "cor": "#05D9E8",
        "trilhas": [
            "trilha-investigacao",
            "trilha-email-local",
            "trilha-redes-pacotes",
            "trilha-blue-soc-dfir",
            "trilha-blue-windows-memoria",
            "trilha-blue-siem-live",
            "trilha-blue-kql-hardening",
            "trilha-purple-mitre",
            "trilha-purple-cyber-range",
            "trilha-purple-capstone-final",
            "trilha-netsec-perimetro-vpn",
            "trilha-cti-inteligencia-ameacas",
        ],
    },
    {
        "id": "carreira-pentest-jr",
        "titulo": "Pentester & Red Team Ético",
        "descricao": "Domine fundamentos de rede, reconhecimento web, arsenal Kali, OWASP Web/API, automação em Bash/Python e Active Directory.",
        "badge": "Red Team",
        "cor": "#FF2A6D",
        "trilhas": [
            "trilha-fundamentos",
            "trilha-web-inspecao",
            "trilha-kali-arsenal",
            "trilha-web-headers-apis",
            "trilha-appsec-web",
            "trilha-red-automacao-pentest",
            "trilha-red-api-security",
            "trilha-red-arena-interativa",
            "trilha-ad-identity-hardening",
        ],
    },
    {
        "id": "carreira-cloud-devsecops",
        "titulo": "Engenheiro Cloud & DevSecOps",
        "descricao": "Proteja containers, pipelines CI/CD, Kubernetes, Terraform IaC, IAM/Buckets/VPC na nuvem e bancos de dados.",
        "badge": "Cloud & DevSec",
        "cor": "#00F090",
        "trilhas": [
            "trilha-devsec-containers",
            "trilha-devsec-cicd",
            "trilha-devsec-k8s-iac",
            "trilha-devsec-linux-ssh-live",
            "trilha-cloud-iam-storage",
            "trilha-cloud-redes-vpc",
            "trilha-cloud-kubernetes-serverless",
            "trilha-cloud-remediacao-live",
            "trilha-cloud-multicloud-azure-gcp",
            "trilha-database-data-security",
        ],
    },
    {
        "id": "carreira-appsec-arquitetura",
        "titulo": "AppSec, Segurança de IA & Arquitetura",
        "descricao": "Segurança desde o design: STRIDE, Zero Trust, OAuth2/FIDO2, OWASP Web/API/Mobile, Segurança de LLMs, Cripto Moderna e LGPD.",
        "badge": "AppSec & Arch",
        "cor": "#9D4EDD",
        "trilhas": [
            "trilha-secarch-threat-modeling",
            "trilha-secarch-api-graphql-live",
            "trilha-appsec-web",
            "trilha-red-api-security",
            "trilha-mobile-masvs-fundamentos",
            "trilha-ai-llm-seguranca",
            "trilha-ai-rag-atlas-mcp",
            "trilha-crypto-moderna-assinaturas",
            "trilha-crypto-pki-pqc",
            "trilha-grc-lgpd-compliance",
            "trilha-grc-crise-forense-legal",
        ],
    },
]


FRAMEWORK_POR_EQUIPE: dict[str, dict[str, list[str]]] = {
    "red": {
        "mitre": ["TA0043 Reconhecimento", "TA0007 Descoberta", "TA0001 Acesso Inicial"],
        "owasp": ["A01 Controle de Acesso", "A05 Configuração Incorreta", "A03 Injeção"],
        "certificacoes": ["eJPT", "Security+", "PNPT"],
    },
    "blue": {
        "mitre": ["TA0005 Evasão de Defesa", "TA0003 Persistência", "TA0011 Comando e Controle"],
        "owasp": ["A09 Falhas de Log e Monitoramento"],
        "certificacoes": ["BTL1", "CySA+", "Security+"],
    },
    "purple": {
        "mitre": ["TA0043 Reconhecimento", "TA0002 Execução", "TA0005 Evasão de Defesa"],
        "owasp": ["A09 Falhas de Log e Monitoramento", "A04 Design Inseguro"],
        "certificacoes": ["CySA+", "BTL1", "GSEC"],
    },
    "devsecops": {
        "mitre": ["TA0001 Acesso Inicial", "TA0003 Persistência"],
        "owasp": ["A06 Componentes Vulneráveis", "A08 Integridade de Software e Dados"],
        "certificacoes": ["CKS", "AWS Security", "Security+"],
    },
    "osint": {
        "mitre": ["TA0043 Reconhecimento", "TA0042 Desenvolvimento de Recursos"],
        "owasp": ["A05 Configuração Incorreta"],
        "certificacoes": ["eJPT", "Security+"],
    },
    "crypto": {
        "mitre": ["TA0006 Acesso a Credenciais", "TA0009 Coleta"],
        "owasp": ["A02 Falhas Criptográficas"],
        "certificacoes": ["Security+", "CISSP"],
    },
    "cloud": {
        "mitre": ["TA0004 Escalação de Privilégios", "TA0010 Exfiltração"],
        "owasp": ["A01 Controle de Acesso", "A05 Configuração Incorreta"],
        "certificacoes": ["AWS Security", "CKS", "CISSP"],
    },
    "ai": {
        "mitre": ["TA0001 Acesso Inicial", "TA0010 Exfiltração"],
        "owasp": ["LLM01 Prompt Injection", "LLM02 Vazamento de Dados", "LLM06 Agência Excessiva"],
        "certificacoes": ["Security+", "CISSP"],
    },
    "ad": {
        "mitre": ["TA0006 Acesso a Credenciais", "TA0008 Movimentação Lateral", "TA0004 Escalação de Privilégios"],
        "owasp": ["A07 Falhas de Identificação e Autenticação"],
        "certificacoes": ["PNPT", "BTL1", "CySA+"],
    },
    "mobile": {
        "mitre": ["TA0006 Acesso a Credenciais", "TA0009 Coleta"],
        "owasp": ["MASVS-STORAGE", "MASVS-NETWORK", "MASVS-AUTH"],
        "certificacoes": ["eJPT", "Security+"],
    },
    "iot": {
        "mitre": ["TA0001 Acesso Inicial", "TA0007 Descoberta"],
        "owasp": ["A05 Configuração Incorreta", "A02 Falhas Criptográficas"],
        "certificacoes": ["Security+", "GSEC"],
    },
    "reversing": {
        "mitre": ["TA0002 Execução", "TA0005 Evasão de Defesa"],
        "owasp": ["A08 Integridade de Software e Dados"],
        "certificacoes": ["BTL1", "CySA+"],
    },
    "database": {
        "mitre": ["TA0009 Coleta", "TA0010 Exfiltração"],
        "owasp": ["A03 Injeção", "A01 Controle de Acesso", "A02 Falhas Criptográficas"],
        "certificacoes": ["Security+", "AWS Security"],
    },
    "grc": {
        "mitre": ["TA0040 Impacto"],
        "owasp": ["A04 Design Inseguro", "A09 Falhas de Log e Monitoramento"],
        "certificacoes": ["CISSP", "Security+"],
    },
    "ot": {
        "mitre": ["TA0040 Impacto", "TA0008 Movimentação Lateral"],
        "owasp": ["A05 Configuração Incorreta"],
        "certificacoes": ["GSEC", "CISSP"],
    },
    "secarch": {
        "mitre": ["TA0043 Reconhecimento", "TA0004 Escalação de Privilégios"],
        "owasp": ["A04 Design Inseguro", "A07 Falhas de Identificação e Autenticação"],
        "certificacoes": ["CISSP", "AWS Security"],
    },
    "cti": {
        "mitre": ["TA0043 Reconhecimento", "TA0042 Desenvolvimento de Recursos", "TA0011 Comando e Controle"],
        "owasp": ["A09 Falhas de Log e Monitoramento"],
        "certificacoes": ["CySA+", "BTL1"],
    },
    "soceng": {
        "mitre": ["TA0001 Acesso Inicial", "TA0006 Acesso a Credenciais"],
        "owasp": ["A07 Falhas de Identificação e Autenticação"],
        "certificacoes": ["Security+", "BTL1"],
    },
    "web3": {
        "mitre": ["TA0040 Impacto", "TA0004 Escalação de Privilégios"],
        "owasp": ["A04 Design Inseguro", "A01 Controle de Acesso"],
        "certificacoes": ["CISSP", "GSEC"],
    },
    "netsec": {
        "mitre": ["TA0007 Descoberta", "TA0008 Movimentação Lateral", "TA0011 Comando e Controle"],
        "owasp": ["A05 Configuração Incorreta", "A02 Falhas Criptográficas"],
        "certificacoes": ["Security+", "GSEC", "eJPT", "CISSP"],
    },
}

FRAMEWORK_OVERRIDES_TRILHA: dict[str, dict[str, list[str]]] = {
    "trilha-red-api-security": {
        "owasp": ["API1:2023 BOLA", "API2:2023 Autenticação Quebrada", "API4:2023 Rate Limit"],
        "certificacoes": ["eJPT", "PNPT"],
    },
    "trilha-appsec-web": {
        "owasp": ["A01 Controle de Acesso", "A03 Injeção", "A10 SSRF"],
        "certificacoes": ["eJPT", "Security+"],
    },
    "trilha-red-arena-interativa": {
        "mitre": ["TA0043 Reconhecimento", "TA0009 Coleta", "TA0006 Acesso a Credenciais"],
        "owasp": ["A01 Controle de Acesso", "A07 Falhas de Identificação e Autenticação", "API4:2023 Rate Limit"],
        "certificacoes": ["eJPT", "BTL1", "Security+"],
    },
    "trilha-blue-windows-memoria": {
        "mitre": ["TA0002 Execução", "TA0003 Persistência", "TA0005 Evasão de Defesa"],
        "certificacoes": ["BTL1", "CySA+"],
    },
    "trilha-email-local": {
        "mitre": ["TA0001 Acesso Inicial"],
        "owasp": ["A07 Falhas de Identificação e Autenticação"],
        "certificacoes": ["BTL1", "Security+"],
    },
    "trilha-blue-siem-live": {
        "mitre": ["TA0002 Execução", "TA0005 Evasão de Defesa", "TA0011 Comando e Controle"],
        "owasp": ["A09 Falhas de Log e Monitoramento", "A03 Injeção"],
        "certificacoes": ["BTL1", "CySA+", "GSEC"],
    },
    "trilha-devsec-linux-ssh-live": {
        "mitre": ["TA0003 Persistência", "TA0004 Escalação de Privilégios", "TA0006 Acesso a Credenciais"],
        "owasp": ["A05 Configuração Incorreta", "A02 Falhas Criptográficas"],
        "certificacoes": ["Security+", "CKS", "BTL1"],
    },
    "trilha-cloud-remediacao-live": {
        "mitre": ["TA0004 Escalação de Privilégios", "TA0010 Exfiltração"],
        "owasp": ["A01 Controle de Acesso", "A05 Configuração Incorreta"],
        "certificacoes": ["AWS Security", "CKS", "Security+"],
    },
    "trilha-secarch-api-graphql-live": {
        "mitre": ["TA0043 Reconhecimento", "TA0006 Acesso a Credenciais"],
        "owasp": ["API1:2023 BOLA", "API4:2023 Rate Limit", "A03 Injeção", "A07 Falhas de Identificação e Autenticação"],
        "certificacoes": ["CISSP", "AWS Security", "eJPT"],
    },
    "trilha-purple-cyber-range": {
        "mitre": ["TA0001 Acesso Inicial", "TA0003 Persistência", "TA0005 Evasão de Defesa", "TA0011 Comando e Controle"],
        "owasp": ["A09 Falhas de Log e Monitoramento", "A05 Configuração Incorreta", "API4:2023 Rate Limit"],
        "certificacoes": ["BTL1", "CySA+", "Security+", "CKS"],
    },
    "trilha-purple-capstone-final": {
        "mitre": ["TA0043 Reconhecimento", "TA0001 Acesso Inicial", "TA0003 Persistência", "TA0005 Evasão de Defesa", "TA0010 Exfiltração", "TA0011 Comando e Controle"],
        "owasp": ["A01 Controle de Acesso", "A05 Configuração Incorreta", "A08 Integridade de Software e Dados", "A09 Falhas de Log e Monitoramento"],
        "certificacoes": ["BTL1", "CySA+", "eJPT", "Security+", "AWS Security", "CKS", "CISSP"],
    },
}


def _frameworks_para_trilha(trilha_id: str, equipe: str) -> dict[str, list[str]]:
    base = FRAMEWORK_POR_EQUIPE.get(equipe, {"mitre": [], "owasp": [], "certificacoes": ["Security+"]})
    over = FRAMEWORK_OVERRIDES_TRILHA.get(trilha_id, {})
    return {
        "mitre": list(over.get("mitre", base.get("mitre", []))),
        "owasp": list(over.get("owasp", base.get("owasp", []))),
        "certificacoes": list(over.get("certificacoes", base.get("certificacoes", []))),
    }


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
            item["frameworks"] = _frameworks_para_trilha(t["id"], eq)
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
            como_rodar_limpo["multi_container"] = len(como_rodar_limpo["containers"]) > 1
            eq_lab = lab.get("equipe") or equipe_por_trilha.get(trilha_id, "red")
            fw_lab = _frameworks_para_trilha(trilha_id, eq_lab)
            labs_publicos.append(
                {
                    "id": lab["id"],
                    "codigo": lab.get("codigo", ""),
                    "trilha_id": trilha_id,
                    "equipe": eq_lab,
                    "frameworks": fw_lab,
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
                    "quiz": [
                        {
                            "id": q["id"],
                            "pergunta": q["pergunta"],
                            "opcoes": q.get("opcoes", []),
                            "pontos": int(q.get("pontos", 25)),
                        }
                        for q in (lab.get("quiz") or [])
                        if isinstance(q, dict) and q.get("id") and q.get("pergunta")
                    ],
                    "conteudo": lab.get("conteudo", ""),
                    "gabarito": lab.get("gabarito", ""),
                    "arquivo_fonte": f"plataforma/app/labs_data/{lab.get('_arquivo', '')}",
                }
            )

        # Índice consolidado de frameworks para matriz de cobertura no Perfil
        fw_index: dict[str, dict[str, list[str]]] = {"mitre": {}, "owasp": {}, "certificacoes": {}}
        for lp in labs_publicos:
            fw = lp.get("frameworks") or {}
            for cat_key in ("mitre", "owasp", "certificacoes"):
                for tag in fw.get(cat_key, []):
                    fw_index[cat_key].setdefault(tag, []).append(lp["id"])

        frameworks_catalogo = {
            cat_key: [
                {"nome": nome, "total_labs": len(lids), "lab_ids": lids}
                for nome, lids in sorted(mapa.items(), key=lambda kv: (-len(kv[1]), kv[0]))
            ]
            for cat_key, mapa in fw_index.items()
        }

        _CATALOG_CACHE["assinatura"] = assinatura
        _CATALOG_CACHE["brutos"] = registros
        _CATALOG_CACHE["por_id"] = por_id
        _CATALOG_CACHE["mapa_trilhas"] = mapa_trilhas
        _CATALOG_CACHE["mapa_flags"] = mapa_flags
        _CATALOG_CACHE["catalogo_publico"] = {
            "trilhas": trilhas_enriquecidas,
            "labs": labs_publicos,
            "carreiras": CARREIRAS,
            "frameworks_catalogo": frameworks_catalogo,
        }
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
        "secarch",
        "cti",
        "soceng",
        "web3",
        "netsec",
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


def verificar_acesso_lab(
    lab_id: str,
    labs_concluidos: list[str] | set[str],
    modo_livre: bool = False,
) -> tuple[bool, str]:
    """Retorna (permitido, mensagem_erro) conforme a progressão sequencial das trilhas (ou modo livre)."""
    lab = obter_lab_por_id(lab_id)
    if not lab:
        return False, "Laboratório não encontrado."
    if modo_livre:
        return True, ""
    tid = lab.get("trilha_id", "")
    progresso = trilhas_desbloqueadas_para_usuario(labs_concluidos)
    info = progresso.get(tid)
    if info and not info["desbloqueada"]:
        req_titulo = info.get("requisito_trilha_titulo") or "a trilha anterior"
        return (
            False,
            f"Trilha bloqueada! Conclua todos os labs de '{req_titulo}' (ou ative o Modo Exploração Livre) para liberar este laboratório.",
        )
    return True, ""


def obter_quiz_lab(lab_id: str) -> list[dict[str, Any]]:
    lab = obter_lab_por_id(lab_id)
    if not lab:
        return []
    return [q for q in (lab.get("quiz") or []) if isinstance(q, dict) and q.get("id")]


def obter_missao_diaria() -> dict[str, Any] | None:
    """Seleciona deterministicamente 1 lab acessível (1ª trilha de qualquer divisão) para a Missão do Dia (2× XP)."""
    cat = _garantir_cache()["catalogo_publico"]
    trilhas_abertas = set()
    vistas_eq: set[str] = set()
    for t in cat["trilhas"]:
        eq = t.get("equipe", "red")
        if eq not in vistas_eq:
            vistas_eq.add(eq)
            trilhas_abertas.add(t["id"])
    candidatos = [l for l in cat["labs"] if l.get("trilha_id") in trilhas_abertas and l.get("flags")]
    if not candidatos:
        return None
    hoje = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    digest = int(hashlib.sha256(f"amanhecer-daily-{hoje}".encode("utf-8")).hexdigest()[:8], 16)
    escolhido = candidatos[digest % len(candidatos)]
    return {
        "data": hoje,
        "lab_id": escolhido["id"],
        "codigo": escolhido.get("codigo", ""),
        "titulo": escolhido.get("titulo", escolhido["id"]),
        "trilha_id": escolhido.get("trilha_id", ""),
        "equipe": escolhido.get("equipe", "red"),
        "pontos_base": int(escolhido.get("pontos", 0)),
        "multiplicador": 2,
    }


def listar_labs_boss() -> list[dict[str, Any]]:
    cat = _garantir_cache()["catalogo_publico"]
    return [l for l in cat["labs"] if l.get("is_boss")]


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
    "ssh",
    "tar",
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


def obter_desafio_semanal() -> dict[str, Any]:
    """Seleciona deterministicamente o Desafio Semanal da plataforma com base na semana ISO."""
    hoje = datetime.now(timezone.utc)
    ano, semana, _ = hoje.isocalendar()
    chave_semana = f"{ano}-W{semana:02d}"
    metas = [
        {
            "id": "maratona-3-labs",
            "titulo": "Maratona Semanal: conclua 3 labs nesta semana",
            "descricao": "Conclua quaisquer 3 laboratórios inéditos nesta semana para desbloquear o bônus semanal.",
            "meta": 3,
            "bonus_xp": 200,
            "somente_boss": False,
            "sem_gabarito": False,
        },
        {
            "id": "agente-furtivo-2-labs",
            "titulo": "Operação Furtiva: conclua 2 labs sem abrir gabarito",
            "descricao": "Complete 2 laboratórios inéditos usando apenas análise própria (sem gabarito).",
            "meta": 2,
            "bonus_xp": 220,
            "somente_boss": False,
            "sem_gabarito": True,
        },
        {
            "id": "cacador-de-boss",
            "titulo": "Caçador de Chefões: derrote 1 Boss nesta semana",
            "descricao": "Conclua qualquer laboratório Boss (último de uma trilha) para ganhar bônus extra.",
            "meta": 1,
            "bonus_xp": 250,
            "somente_boss": True,
            "sem_gabarito": False,
        },
    ]
    digest = int(hashlib.sha256(f"amanhecer-weekly-{chave_semana}".encode("utf-8")).hexdigest()[:8], 16)
    escolhida = dict(metas[digest % len(metas)])
    escolhida["semana"] = chave_semana
    return escolhida


def listar_todas_questoes_quiz() -> list[dict[str, Any]]:
    """Retorna banco completo de questões conceituais de todos os labs (incluindo resposta e explicação internas)."""
    brutos = carregar_labs_brutos()
    equipe_por_trilha = {t["id"]: t.get("equipe", "red") for t in TRILHAS}
    saida: list[dict[str, Any]] = []
    for lab in brutos:
        tid = lab.get("trilha_id", "")
        eq = lab.get("equipe") or equipe_por_trilha.get(tid, "red")
        fw = _frameworks_para_trilha(tid, eq)
        for q in lab.get("quiz") or []:
            if not isinstance(q, dict) or not q.get("id") or not q.get("pergunta"):
                continue
            opcoes = q.get("opcoes") or []
            resp_idx = int(q.get("resposta_correta", -1))
            if not opcoes or resp_idx < 0 or resp_idx >= len(opcoes):
                continue
            saida.append(
                {
                    "card_id": f"{lab['id']}::{q['id']}",
                    "quiz_id": q["id"],
                    "lab_id": lab["id"],
                    "lab_codigo": lab.get("codigo", ""),
                    "lab_titulo": lab.get("titulo", lab["id"]),
                    "trilha_id": tid,
                    "equipe": eq,
                    "frameworks": fw,
                    "pergunta": q["pergunta"],
                    "opcoes": list(opcoes),
                    "resposta_correta": resp_idx,
                    "resposta_texto": opcoes[resp_idx],
                    "explicacao": q.get("explicacao", "Conceito defensivo validado."),
                }
            )
    return saida


def gerar_exame_carreira(carreira_id: str, qtd_questoes: int = 12) -> dict[str, Any] | None:
    """Monta um simulado cronometrado para uma Carreira oficial sem vazar o gabarito."""
    carreira = next((c for c in CARREIRAS if c["id"] == carreira_id), None)
    if not carreira:
        return None
    trilhas_carreira = set(carreira.get("trilhas", []))
    equipes_carreira = {t["equipe"] for t in TRILHAS if t["id"] in trilhas_carreira}
    banco = listar_todas_questoes_quiz()

    primarias = [q for q in banco if q["trilha_id"] in trilhas_carreira]
    secundarias = [q for q in banco if q["trilha_id"] not in trilhas_carreira and q["equipe"] in equipes_carreira]
    restantes = [q for q in banco if q["equipe"] not in equipes_carreira]

    rng = random.SystemRandom()
    rng.shuffle(primarias)
    rng.shuffle(secundarias)
    rng.shuffle(restantes)

    selecionadas: list[dict[str, Any]] = []
    vistas: set[str] = set()
    for pool in (primarias, secundarias, restantes):
        for q in pool:
            if len(selecionadas) >= qtd_questoes:
                break
            if q["card_id"] not in vistas:
                vistas.add(q["card_id"])
                selecionadas.append(q)

    if not selecionadas:
        return None

    exam_id = f"exam-{secrets.token_hex(6)}"
    questoes_publicas = [
        {
            "card_id": q["card_id"],
            "lab_titulo": q["lab_titulo"],
            "equipe": q["equipe"],
            "pergunta": q["pergunta"],
            "opcoes": q["opcoes"],
        }
        for q in selecionadas
    ]
    return {
        "exam_id": exam_id,
        "carreira_id": carreira["id"],
        "carreira_titulo": carreira["titulo"],
        "badge": carreira.get("badge", "CERT"),
        "cor": carreira.get("cor", "#05D9E8"),
        "duracao_segundos": 900,
        "nota_minima": 75,
        "total_questoes": len(selecionadas),
        "questoes": questoes_publicas,
        "gabarito_interno": selecionadas,
    }


def gerar_plano_estudo_adaptativo(
    usuario: dict[str, Any],
    certificacao_alvo: str | None = None,
) -> dict[str, Any]:
    """Analisa progresso, erros SRS, notas S/A/B/C e cobertura MITRE/OWASP para recomendar o próximo foco."""
    cat = _garantir_cache()["catalogo_publico"]
    labs_ok = set(usuario.get("labs_concluidos") or [])
    modo_livre = bool(usuario.get("modo_livre"))
    desbloqueio = trilhas_desbloqueadas_para_usuario(labs_ok)
    srs_map = usuario.get("srs_cards") or {}
    fw_cat = cat.get("frameworks_catalogo") or {}

    # 1. Prontidão por certificação de mercado
    cert_stats: list[dict[str, Any]] = []
    for item in fw_cat.get("certificacoes", []):
        lids = item.get("lab_ids") or []
        feitos = sum(1 for lid in lids if lid in labs_ok)
        tot = max(1, len(lids))
        cert_stats.append(
            {
                "nome": item["nome"],
                "concluidos": feitos,
                "total": len(lids),
                "percentual": round((feitos / tot) * 100),
            }
        )
    cert_stats.sort(key=lambda c: (-c["percentual"], c["nome"]))

    cert_filtro = (certificacao_alvo or "").strip()
    labs_escopo = cat["labs"]
    if cert_filtro and cert_filtro.lower() != "todas":
        filtrados = [
            l for l in cat["labs"]
            if cert_filtro in ((l.get("frameworks") or {}).get("certificacoes") or [])
        ]
        if filtrados:
            labs_escopo = filtrados

    # 2. Conta erros SRS por domínio MITRE/OWASP
    erros_por_lab: dict[str, int] = {}
    hoje_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    cards_pendentes = 0
    for cid, estado in srs_map.items():
        if not isinstance(estado, dict):
            continue
        if str(estado.get("proxima_revisao", "")) <= hoje_str:
            cards_pendentes += 1
        err_n = int(estado.get("erros", 0))
        if err_n > 0 and "::" in cid:
            lid = cid.split("::", 1)[0]
            erros_por_lab[lid] = erros_por_lab.get(lid, 0) + err_n

    # 3. Pontos mais fracos (MITRE + OWASP dentro do escopo escolhido)
    dom_mapa: dict[tuple[str, str], list[str]] = {}
    for lp in labs_escopo:
        fw = lp.get("frameworks") or {}
        for cat_key in ("mitre", "owasp"):
            for tag in fw.get(cat_key) or []:
                dom_mapa.setdefault((cat_key, tag), []).append(lp["id"])

    pontos_fracos: list[dict[str, Any]] = []
    for (cat_key, tag), lids in dom_mapa.items():
        feitos = sum(1 for lid in lids if lid in labs_ok)
        tot = max(1, len(lids))
        pct = round((feitos / tot) * 100)
        erros_dom = sum(erros_por_lab.get(lid, 0) for lid in lids)
        if feitos < len(lids):
            pontos_fracos.append(
                {
                    "categoria": "MITRE ATT&CK" if cat_key == "mitre" else "OWASP",
                    "dominio": tag,
                    "concluidos": feitos,
                    "total": len(lids),
                    "percentual": pct,
                    "erros_srs": erros_dom,
                }
            )
    pontos_fracos.sort(key=lambda x: (-x["erros_srs"], x["percentual"], -x["total"], x["dominio"]))
    top_fracos = pontos_fracos[:4]
    fracos_set = {p["dominio"] for p in top_fracos}

    # 4. Recomenda próximos 4 labs mais valiosos (prioriza desbloqueados + cobertura dos gaps)
    candidatos: list[tuple[int, dict[str, Any], str]] = []
    for lp in labs_escopo:
        if lp["id"] in labs_ok:
            continue
        tid = lp.get("trilha_id", "")
        desbl = modo_livre or bool((desbloqueio.get(tid) or {}).get("desbloqueada"))
        fw = lp.get("frameworks") or {}
        tags_lab = set(fw.get("mitre") or []) | set(fw.get("owasp") or [])
        gaps_cobertos = sorted(tags_lab & fracos_set)
        score = 0
        if desbl:
            score += 100
        score += len(gaps_cobertos) * 20
        score += erros_por_lab.get(lp["id"], 0) * 15
        if lp.get("quiz"):
            score += 5
        motivo = (
            f"Reforça {gaps_cobertos[0]}"
            if gaps_cobertos
            else (f"Avança trilha para {cert_filtro}" if cert_filtro else "Próximo passo na sua progressão")
        )
        candidatos.append((score, lp, motivo))

    candidatos.sort(key=lambda t: (-t[0], t[1].get("codigo", "")))
    proximos_labs = [
        {
            "lab_id": lp["id"],
            "codigo": lp.get("codigo", ""),
            "titulo": lp.get("titulo", lp["id"]),
            "trilha_id": lp.get("trilha_id", ""),
            "equipe": lp.get("equipe", "red"),
            "pontos": int(lp.get("pontos", 0)),
            "desbloqueado": modo_livre or bool((desbloqueio.get(lp.get("trilha_id", "")) or {}).get("desbloqueada")),
            "motivo": motivo,
        }
        for _, lp, motivo in candidatos[:4]
    ]

    # 5. Analytics pessoal
    notas = usuario.get("notas_debriefing") or {}
    dist_notas = {"S": 0, "A": 0, "B": 0, "C": 0}
    for n in notas.values():
        if n in dist_notas:
            dist_notas[n] += 1

    tempos = [int(v) for v in (usuario.get("tempos_labs") or {}).values() if isinstance(v, (int, float)) and v > 0]
    tempo_medio = round(sum(tempos) / len(tempos)) if tempos else 0

    exames = usuario.get("exames_historico") or []
    media_exames = round(sum(int(e.get("nota_percentual", 0)) for e in exames) / len(exames)) if exames else 0

    ativ_map = usuario.get("atividade_diaria") or {}
    hoje_dt = datetime.now(timezone.utc).date()
    ativ_7d = 0
    for d_off in range(7):
        dia = (hoje_dt.fromordinal(hoje_dt.toordinal() - d_off)).isoformat()
        ativ_7d += int(ativ_map.get(dia, 0))

    return {
        "certificacao_alvo": cert_filtro or "Todas",
        "certificacoes_prontidao": cert_stats,
        "pontos_fracos": top_fracos,
        "proximos_labs": proximos_labs,
        "analytics": {
            "distribuicao_notas": dist_notas,
            "tempo_medio_segundos": tempo_medio,
            "exames_realizados": len(exames),
            "media_exames_pct": media_exames,
            "cards_revisao_pendentes": cards_pendentes,
            "atividade_ultimos_7_dias": ativ_7d,
        },
    }


def carregar_catalogo() -> dict[str, Any]:
    base = dict(_garantir_cache()["catalogo_publico"])
    base["missao_diaria"] = obter_missao_diaria()
    base["desafio_semanal"] = obter_desafio_semanal()
    return base
