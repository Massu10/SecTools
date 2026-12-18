export const DIVISIONS = [
  {
    id: "red",
    short: "RED TEAM",
    title: "Red Team · Offensive",
    subtitle: "Recon, Kali, AppSec, Metodologia & Caixa-Preta",
    sectionTitle: "Red Team — Offensive Security",
    sectionDesc:
      "Segurança ofensiva ética: reconhecimento, enumeração, arsenal Kali, AppSec e operações caixa-preta.",
    badgeLabel: "Red Team · Offensive",
  },
  {
    id: "blue",
    short: "BLUE TEAM",
    title: "Blue Team · Defensive",
    subtitle: "Logs, E-mail, Pacotes, Forense, Automação & SOC",
    sectionTitle: "Blue Team — Defensive Security",
    sectionDesc:
      "Segurança defensiva: análise de e-mails, monitoramento de rede, forense web/Linux, scripts e SOC/DFIR.",
    badgeLabel: "Blue Team · Defensive",
  },
  {
    id: "purple",
    short: "PURPLE TEAM",
    title: "Purple Team · MITRE",
    subtitle: "Red + Blue juntos, MITRE ATT&CK, Sigma & Tabletop",
    sectionTitle: "Purple Team — MITRE ATT&CK & Detecção",
    sectionDesc:
      "Una visão ofensiva e defensiva no mesmo cenário: valide controles, regras de detecção e telemetria SOC.",
    badgeLabel: "Purple Team · MITRE",
  },
  {
    id: "devsecops",
    short: "DEVSECOPS",
    title: "DevSecOps · Containers",
    subtitle: "Dockerfiles, Git Secrets, SAST, CI/CD & SBOM",
    sectionTitle: "DevSecOps — Containers, Código & CI/CD",
    sectionDesc:
      "Segurança no ciclo de desenvolvimento: auditoria de containers, segredos em Git, pipelines e supply chain.",
    badgeLabel: "DevSecOps · Containers",
  },
  {
    id: "osint",
    short: "OSINT",
    title: "OSINT · Investigação",
    subtitle: "Dossiês, Metadados, DNS/WHOIS & Casos de Mistério",
    sectionTitle: "OSINT — Investigação em Fontes Abertas",
    sectionDesc:
      "CTFs investigativos de mistério na intranet fictícia: pegadas digitais, EXIF, registros DNS e correlação.",
    badgeLabel: "OSINT · Investigação",
  },
  {
    id: "crypto",
    short: "CRYPTO & ESTEGO",
    title: "Crypto & Estego · CTF",
    subtitle: "Encodings, Cifras, XOR, Magic Bytes & Reversa",
    sectionTitle: "Crypto & Esteganografia — CTF Clássico",
    sectionDesc:
      "Desafios clássicos de CTF: Base64/Hex, cifras, XOR, certificados OpenSSL, esteganografia e deofuscação.",
    badgeLabel: "Crypto & Estego · CTF",
  },
  {
    id: "cloud",
    short: "CLOUD SECURITY",
    title: "Cloud · IAM & Storage",
    subtitle: "Políticas IAM, Buckets S3, IMDSv2 & Audit Trail",
    sectionTitle: "Cloud Security — IAM, Storage & Logs",
    sectionDesc:
      "Auditoria de nuvem em ambiente simulado: menor privilégio IAM, buckets públicos, proteção IMDSv2 e triagem de logs.",
    badgeLabel: "Cloud · IAM & Storage",
  },
  {
    id: "ai",
    short: "AI & LLM SEC",
    title: "AI & LLM · Segurança IA",
    subtitle: "OWASP LLM, Prompt Injection, RAG & Guardrails",
    sectionTitle: "AI & LLM Security — Proteção de Modelos & Aplicações IA",
    sectionDesc:
      "Auditoria defensiva de sistemas com IA: isolamento de instruções, proteção de system prompt, higiene de RAG e controle de APIs.",
    badgeLabel: "AI & LLM · Segurança IA",
  },
  {
    id: "ad",
    short: "ACTIVE DIRECTORY",
    title: "AD & Identity · Domínio",
    subtitle: "Tiering, GPOs, LDAPS, SMB Signing, gMSA & Logs",
    sectionTitle: "Active Directory & Identity — Hardening Corporativo",
    sectionDesc:
      "Segurança de diretórios corporativos: grupos privilegiados, GPO/SYSVOL, Kerberos/LDAPS, gMSA e auditoria de autenticação.",
    badgeLabel: "AD & Identity · Domínio",
  },
  {
    id: "mobile",
    short: "MOBILE SEC",
    title: "Mobile · Android & iOS",
    subtitle: "OWASP MASVS, Manifest, Keystore, Deep Links & Pinning",
    sectionTitle: "Mobile Security — Android, iOS & OWASP MASVS",
    sectionDesc:
      "Auditoria de aplicativos móveis: permissões, armazenamento seguro, validação de deep links, TLS pinning e análise estática.",
    badgeLabel: "Mobile · Android & iOS",
  },
  {
    id: "iot",
    short: "IoT & HARDWARE",
    title: "IoT · Hardware & Rádio",
    subtitle: "Wi-Fi WPA3, MQTT, Firmware, UART/JTAG & BLE/RFID",
    sectionTitle: "IoT, Hardware & Wireless — Dispositivos & Rádio",
    sectionDesc:
      "Segurança embarcada e sem fio: hardening Wi-Fi/MQTT, análise estática de firmware, interfaces de debug e defesa BLE/RFID.",
    badgeLabel: "IoT · Hardware & Rádio",
  },
  {
    id: "reversing",
    short: "REVERSA & ELF",
    title: "Reversa · Binários ELF/C",
    subtitle: "ELF, ASLR/NX/Canary, Deofuscação & Memória Segura",
    sectionTitle: "Engenharia Reversa & Segurança de Binários",
    sectionDesc:
      "Análise estática de binários ELF, revisão de mitigações de compilação, deofuscação segura e auditoria de código C/C++.",
    badgeLabel: "Reversa · Binários ELF/C",
  },
  {
    id: "database",
    short: "DATABASE SEC",
    title: "Database · SQL & NoSQL",
    subtitle: "PostgreSQL, MongoDB, Redis, TDE & Parametrização",
    sectionTitle: "Database & Data Security — SQL, NoSQL & Cache",
    sectionDesc:
      "Hardening de bancos de dados: menor privilégio, bloqueio de exposição sem auth, consultas parametrizadas, TDE e mascaramento.",
    badgeLabel: "Database · SQL & NoSQL",
  },
  {
    id: "grc",
    short: "GRC & LGPD",
    title: "GRC · Privacidade & LGPD",
    subtitle: "LGPD, Matriz de Riscos, ISO 27001, NIST & TPRM",
    sectionTitle: "GRC, Privacidade & LGPD — Governança e Compliance",
    sectionDesc:
      "Gestão de riscos, inventário de dados pessoais, controles ISO 27001/NIST CSF, avaliação de terceiros e resposta regulatória.",
    badgeLabel: "GRC · Privacidade & LGPD",
  },
  {
    id: "ot",
    short: "OT / ICS",
    title: "OT / ICS · Industrial",
    subtitle: "Modelo Purdue, Protocolos ICS, Sensores & Continuidade",
    sectionTitle: "OT / ICS — Segurança de Redes Industriais",
    sectionDesc:
      "Defesa de ambientes industriais: segmentação IT/OT (Purdue), compensação para protocolos legados e monitoramento passivo.",
    badgeLabel: "OT / ICS · Industrial",
  },
  {
    id: "secarch",
    short: "SECARCH",
    title: "SecArch · Threat Modeling",
    subtitle: "STRIDE, Trust Boundaries, Zero Trust & OAuth2/FIDO2",
    sectionTitle: "SecArch — Threat Modeling & Arquitetura Segura",
    sectionDesc:
      "Arquitetura defensiva: modelagem STRIDE, fronteiras de confiança, Zero Trust, OAuth2/OIDC e FIDO2/WebAuthn.",
    badgeLabel: "SecArch · Threat Modeling",
  },
  {
    id: "cti",
    short: "THREAT INTEL",
    title: "CTI · Inteligência",
    subtitle: "Diamond Model, Pirâmide da Dor, TLP & STIX/TAXII",
    sectionTitle: "CTI — Inteligência de Ameaças Cibernéticas",
    sectionDesc:
      "Inteligência estratégica e tática: Diamond Model, Pirâmide da Dor, protocolo TLP, STIX/TAXII e caça a IoCs.",
    badgeLabel: "CTI · Inteligência",
  },
  {
    id: "soceng",
    short: "ENG. SOCIAL",
    title: "Fator Humano · Defesa",
    subtitle: "Vishing, Smishing/QR, Helpdesk, Física & Cultura",
    sectionTitle: "Engenharia Social — Defesa do Fator Humano",
    sectionDesc:
      "Proteção contra manipulação humana: detecção de vishing, smishing/QR phishing, fraude em helpdesk e segurança física.",
    badgeLabel: "Fator Humano · Defesa",
  },
  {
    id: "web3",
    short: "WEB3 SEC",
    title: "Web3 · Smart Contracts",
    subtitle: "Reentrância, Controle de Acesso, Oráculos & Multisig",
    sectionTitle: "Web3 Security — Smart Contracts & Blockchain",
    sectionDesc:
      "Auditoria defensiva de contratos inteligentes: reentrância, controle de acesso, oráculos de preço e governança multisig.",
    badgeLabel: "Web3 · Smart Contracts",
  },
  {
    id: "netsec",
    short: "NETSEC",
    title: "NetSec · Redes & Perímetro",
    subtitle: "VLAN/802.1X, nftables, WireGuard, DNSSEC, WPA3 & VoIP",
    sectionTitle: "NetSec — Segurança de Redes Corporativas & Perímetro",
    sectionDesc:
      "Arquitetura e operação segura de redes: segmentação VLAN, firewalls default-deny, VPNs WireGuard/IPsec, DNSSEC, IPv6, Wi-Fi WPA3 e SIP/SRTP.",
    badgeLabel: "NetSec · Redes & Perímetro",
  },
];

export const DIVISION_IDS = DIVISIONS.map((d) => d.id);

export function getDivisionMeta(id) {
  return DIVISIONS.find((d) => d.id === id) || DIVISIONS[0];
}
