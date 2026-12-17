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
];

export const DIVISION_IDS = DIVISIONS.map((d) => d.id);

export function getDivisionMeta(id) {
  return DIVISIONS.find((d) => d.id === id) || DIVISIONS[0];
}
