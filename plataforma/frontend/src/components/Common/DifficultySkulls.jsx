import React from "react";

const CORES_NIVEL = {
  1: { cranium: "#e0f2fe", shade: "#7dd3fc", eye: "#22d3ee", glow: "rgba(34, 211, 238, 0.55)", nome: "Iniciante" },
  2: { cranium: "#e0e7ff", shade: "#818cf8", eye: "#38bdf8", glow: "rgba(56, 189, 248, 0.55)", nome: "Básico" },
  3: { cranium: "#f3e8ff", shade: "#c084fc", eye: "#b84dff", glow: "rgba(184, 77, 255, 0.65)", nome: "Intermediário" },
  4: { cranium: "#fae8ff", shade: "#e879f9", eye: "#d946ef", glow: "rgba(217, 70, 239, 0.65)", nome: "Intermediário+" },
  5: { cranium: "#ffe4e6", shade: "#fda4af", eye: "#fb7185", glow: "rgba(251, 113, 133, 0.65)", nome: "Avançado" },
  6: { cranium: "#fef9c3", shade: "#fde047", eye: "#f59e0b", glow: "rgba(251, 191, 36, 0.7)", nome: "Especialista" },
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
    "trilha-caixa-preta": 6,
    "trilha-web-operacoes": 6,
    "trilha-blue-soc-dfir": 6,
    "trilha-purple-mitre": 4,
    "trilha-purple-controles": 6,
    "trilha-devsec-containers": 3,
    "trilha-devsec-cicd": 5,
    "trilha-osint-dossies": 2,
    "trilha-osint-investigacao": 4,
    "trilha-crypto-cifras": 2,
    "trilha-crypto-estego": 5,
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
      {/* Contorno escuro pixelado */}
      <rect x="4" y="0" width="8" height="1" fill="#070510" />
      <rect x="3" y="1" width="1" height="1" fill="#070510" />
      <rect x="12" y="1" width="1" height="1" fill="#070510" />
      <rect x="2" y="2" width="1" height="1" fill="#070510" />
      <rect x="13" y="2" width="1" height="1" fill="#070510" />
      <rect x="1" y="3" width="1" height="6" fill="#070510" />
      <rect x="14" y="3" width="1" height="6" fill="#070510" />
      <rect x="2" y="9" width="1" height="1" fill="#070510" />
      <rect x="13" y="9" width="1" height="1" fill="#070510" />
      <rect x="3" y="10" width="1" height="4" fill="#070510" />
      <rect x="12" y="10" width="1" height="4" fill="#070510" />
      <rect x="4" y="14" width="8" height="1" fill="#070510" />

      {/* Crânio principal */}
      <rect x="4" y="1" width="8" height="1" fill={paleta.cranium} />
      <rect x="3" y="2" width="10" height="1" fill={paleta.cranium} />
      <rect x="2" y="3" width="12" height="6" fill={paleta.cranium} />
      <rect x="3" y="9" width="10" height="1" fill={paleta.shade} />
      <rect x="4" y="10" width="8" height="1" fill={paleta.shade} />

      {/* Sombra lateral/topo retrô */}
      <rect x="11" y="2" width="2" height="1" fill={paleta.shade} />
      <rect x="12" y="3" width="2" height="6" fill={paleta.shade} />
      <rect x="2" y="7" width="1" height="2" fill={paleta.shade} />

      {/* Órbitas oculares */}
      <rect x="4" y="5" width="3" height="3" fill="#070510" />
      <rect x="9" y="5" width="3" height="3" fill="#070510" />

      {/* Brilho neon nos olhos */}
      <rect x="5" y="6" width="1" height="1" fill={paleta.eye} />
      <rect x="10" y="6" width="1" height="1" fill={paleta.eye} />

      {/* Nariz pixelado */}
      <rect x="7" y="8" width="2" height="2" fill="#070510" />

      {/* Maxilar e dentes pixelados */}
      <rect x="4" y="11" width="8" height="3" fill="#070510" />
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
    <span className="skull-rating" title={label} aria-label={label}>
      {Array.from({ length: count }).map((_, i) => (
        <RetroSkull key={i} size={size} nivel={count} />
      ))}
      {showLabel && <span className="skull-rating-label">{paleta.nome}</span>}
    </span>
  );
}
