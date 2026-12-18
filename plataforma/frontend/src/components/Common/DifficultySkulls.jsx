import React from "react";

/**
 * Dificuldade dos labs em caveiras pixeladas com semáforo CRT Dark Arcade:
 * - Fácil (Níveis 1–2): Verde Menta Cyber (#00F090)
 * - Médio (Níveis 3–4): Âmbar Retrô (#FFC857)
 * - Difícil / Crítico (Níveis 5–6): Rosa/Vermelho Neon (#FF2A6D)
 */
const CORES_NIVEL = {
  1: {
    tier: "easy",
    cranium: "#D8FFF0",
    shade: "#66F7BD",
    eye: "#00F090",
    glow: "rgba(0, 240, 144, 0.55)",
    nome: "Fácil · Iniciante",
    tag: "EASY",
  },
  2: {
    tier: "easy",
    cranium: "#C4FFE8",
    shade: "#38F2A9",
    eye: "#00F090",
    glow: "rgba(0, 240, 144, 0.62)",
    nome: "Fácil · Básico",
    tag: "EASY+",
  },
  3: {
    tier: "medium",
    cranium: "#FFF4D6",
    shade: "#FFD77A",
    eye: "#FFC857",
    glow: "rgba(255, 200, 87, 0.58)",
    nome: "Médio · Intermediário",
    tag: "MED",
  },
  4: {
    tier: "medium",
    cranium: "#FFECBA",
    shade: "#FFC857",
    eye: "#FF9F1C",
    glow: "rgba(255, 200, 87, 0.66)",
    nome: "Médio · Intermediário+",
    tag: "MED+",
  },
  5: {
    tier: "hard",
    cranium: "#FFE0EA",
    shade: "#FF78A3",
    eye: "#FF2A6D",
    glow: "rgba(255, 42, 109, 0.64)",
    nome: "Difícil · Avançado",
    tag: "HARD",
  },
  6: {
    tier: "hard",
    cranium: "#FFD1E0",
    shade: "#FF4F87",
    eye: "#FF2A6D",
    glow: "rgba(255, 42, 109, 0.78)",
    nome: "Crítico · Especialista",
    tag: "INSANE",
  },
};

export function resolverNivelDificuldade({ trilhaId, modo, nivel }) {
  const mapaTrilha = {
    "trilha-fundamentos": 1,
    "trilha-web-inspecao": 2,
    "trilha-investigacao": 2,
    "trilha-email-local": 2,
    "trilha-redes-pacotes": 3,
    "trilha-web-headers-apis": 3,
    "trilha-kali-arsenal": 3,
    "trilha-appsec-web": 4,
    "trilha-web-forense": 4,
    "trilha-linux-forense": 5,
    "trilha-automacao-scripts": 5,
    "trilha-red-metodologia": 5,
    "trilha-red-automacao-pentest": 5,
    "trilha-red-api-security": 4,
    "trilha-red-arena-interativa": 4,
    "trilha-caixa-preta": 6,
    "trilha-web-operacoes": 6,
    "trilha-blue-soc-dfir": 6,
    "trilha-blue-yara-artefatos": 4,
    "trilha-purple-mitre": 4,
    "trilha-purple-controles": 6,
    "trilha-purple-engenharia-deteccao": 5,
    "trilha-purple-cyber-range": 6,
    "trilha-devsec-containers": 3,
    "trilha-devsec-cicd": 5,
    "trilha-devsec-k8s-iac": 6,
    "trilha-osint-dossies": 2,
    "trilha-osint-investigacao": 4,
    "trilha-osint-documentos-infra": 5,
    "trilha-crypto-cifras": 2,
    "trilha-crypto-estego": 5,
    "trilha-crypto-moderna-assinaturas": 6,
    "trilha-cloud-iam-storage": 3,
    "trilha-cloud-redes-vpc": 4,
    "trilha-cloud-kubernetes-serverless": 5,
    "trilha-ai-llm-seguranca": 3,
    "trilha-ad-identity-hardening": 4,
    "trilha-mobile-masvs-fundamentos": 3,
    "trilha-iot-hardware-wireless": 3,
    "trilha-reversa-binarios-elf": 4,
    "trilha-database-data-security": 3,
    "trilha-grc-lgpd-compliance": 2,
    "trilha-ot-ics-industrial": 4,
    "trilha-secarch-threat-modeling": 4,
    "trilha-cti-inteligencia-ameacas": 3,
    "trilha-soceng-defesa-humana": 2,
    "trilha-web3-smart-contracts": 4,
    "trilha-blue-windows-memoria": 5,
    "trilha-blue-siem-live": 6,
    "trilha-devsec-linux-ssh-live": 6,
    "trilha-cloud-remediacao-live": 6,
    "trilha-secarch-api-graphql-live": 6,
    "trilha-netsec-perimetro-vpn": 3,
    "trilha-netsec-wireless-voip": 5,
    "trilha-blue-kql-hardening": 5,
    "trilha-cloud-multicloud-azure-gcp": 5,
    "trilha-crypto-pki-pqc": 6,
    "trilha-ai-rag-atlas-mcp": 5,
    "trilha-red-clientside-codereview": 5,
    "trilha-grc-crise-forense-legal": 5,
    "trilha-database-datalakes-vector": 5,
    "trilha-mobile-webviews-pinning-attest": 5,
    "trilha-ot-protocolos-iec62443": 6,
    "trilha-reversa-pe-macros-memory": 6,
    "trilha-ad-tier0-paw-bloodhound": 6,
    "trilha-purple-capstone-final": 6,
    "trilha-ai-operacoes-governanca": 5,
    "trilha-ad-defesa-identidade-avancada": 5,
    "trilha-mobile-apis-resiliencia": 5,
    "trilha-iot-redes-gestao-frota": 5,
    "trilha-reversa-hardening-analise": 5,
    "trilha-database-resiliencia-auditoria": 5,
    "trilha-grc-auditoria-continuidade": 4,
    "trilha-ot-resposta-resiliencia": 5,
    "trilha-secarch-cloud-resiliencia": 5,
    "trilha-cti-operacionalizacao": 5,
    "trilha-soceng-simulacoes-metricas": 4,
    "trilha-web3-governanca-monitoramento": 5,
  };
  if (trilhaId && mapaTrilha[trilhaId]) return mapaTrilha[trilhaId];

  const txt = String(modo || nivel || "").toLowerCase();
  if (txt.includes("caixa-preta") || txt.includes("especialista") || txt.includes("6")) return 6;
  if (txt.includes("avançado") || txt.includes("avancado") || txt.includes("5")) return 5;
  if (txt.includes("intermediário+") || txt.includes("intermediario+") || txt.includes("4")) return 4;
  if (txt.includes("intermediário") || txt.includes("intermediario") || txt.includes("3")) return 3;
  if (txt.includes("básico") || txt.includes("basico") || txt.includes("2")) return 2;
  return 1;
}

export function RetroSkull({ size = 18, nivel = 3 }) {
  const paleta = CORES_NIVEL[nivel] || CORES_NIVEL[3];
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 16 16"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      shapeRendering="crispEdges"
      className="retro-skull"
      style={{ filter: `drop-shadow(0 0 4px ${paleta.glow})` }}
      aria-hidden="true"
    >
      {/* Contorno escuro pixelado CRT */}
      <rect x="4" y="0" width="8" height="1" fill="#0B0E14" />
      <rect x="3" y="1" width="1" height="1" fill="#0B0E14" />
      <rect x="12" y="1" width="1" height="1" fill="#0B0E14" />
      <rect x="2" y="2" width="1" height="1" fill="#0B0E14" />
      <rect x="13" y="2" width="1" height="1" fill="#0B0E14" />
      <rect x="1" y="3" width="1" height="6" fill="#0B0E14" />
      <rect x="14" y="3" width="1" height="6" fill="#0B0E14" />
      <rect x="2" y="9" width="1" height="1" fill="#0B0E14" />
      <rect x="13" y="9" width="1" height="1" fill="#0B0E14" />
      <rect x="3" y="10" width="1" height="4" fill="#0B0E14" />
      <rect x="12" y="10" width="1" height="4" fill="#0B0E14" />
      <rect x="4" y="14" width="8" height="1" fill="#0B0E14" />

      {/* Crânio principal */}
      <rect x="4" y="1" width="8" height="1" fill={paleta.cranium} />
      <rect x="3" y="2" width="10" height="1" fill={paleta.cranium} />
      <rect x="2" y="3" width="12" height="6" fill={paleta.cranium} />
      <rect x="3" y="9" width="10" height="1" fill={paleta.shade} />
      <rect x="4" y="10" width="8" height="1" fill={paleta.shade} />

      {/* Sombra lateral retrô */}
      <rect x="11" y="2" width="2" height="1" fill={paleta.shade} />
      <rect x="12" y="3" width="2" height="6" fill={paleta.shade} />
      <rect x="2" y="7" width="1" height="2" fill={paleta.shade} />

      {/* Órbitas oculares */}
      <rect x="4" y="5" width="3" height="3" fill="#0B0E14" />
      <rect x="9" y="5" width="3" height="3" fill="#0B0E14" />

      {/* Brilho neon nos olhos */}
      <rect x="5" y="6" width="1" height="1" fill={paleta.eye} />
      <rect x="10" y="6" width="1" height="1" fill={paleta.eye} />

      {/* Nariz pixelado */}
      <rect x="7" y="8" width="2" height="2" fill="#0B0E14" />

      {/* Maxilar e dentes pixelados */}
      <rect x="4" y="11" width="8" height="3" fill="#0B0E14" />
      <rect x="5" y="11" width="1" height="3" fill={paleta.cranium} />
      <rect x="7" y="11" width="2" height="3" fill={paleta.cranium} />
      <rect x="10" y="11" width="1" height="3" fill={paleta.cranium} />
      <rect x="5" y="13" width="1" height="1" fill={paleta.shade} />
      <rect x="7" y="13" width="2" height="1" fill={paleta.shade} />
      <rect x="10" y="13" width="1" height="1" fill={paleta.shade} />
    </svg>
  );
}

export default function DifficultySkulls({
  trilhaId,
  modo,
  nivel,
  size = 17,
  showLabel = false,
}) {
  const count = resolverNivelDificuldade({ trilhaId, modo, nivel });
  const paleta = CORES_NIVEL[count] || CORES_NIVEL[1];
  const label = `Dificuldade ${count}/6 — ${paleta.nome}`;

  return (
    <span className={`skull-rating tier-${paleta.tier}`} title={label} aria-label={label}>
      {Array.from({ length: count }).map((_, i) => (
        <RetroSkull key={i} size={size} nivel={count} />
      ))}
      {showLabel && <span className={`skull-rating-label tier-${paleta.tier}`}>{paleta.tag}</span>}
    </span>
  );
}
