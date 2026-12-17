import React from "react";

export default function AmanhecerIcon({ size = 42, className = "" }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      shapeRendering="crispEdges"
      className={className}
      aria-label="Amanhecer Labs"
    >
      {/* Fundo azul-marinho profundo retrô */}
      <rect x="1" y="1" width="30" height="30" rx="5" fill="#071022" />
      <rect x="1" y="1" width="30" height="1" fill="#f5c542" opacity="0.85" />
      <rect x="1" y="30" width="30" height="1" fill="#00f0ff" opacity="0.75" />
      <rect x="1" y="1" width="1" height="30" fill="#f5c542" opacity="0.65" />
      <rect x="30" y="1" width="1" height="30" fill="#00f0ff" opacity="0.65" />

      {/* Estrelinhas / brilho do amanhecer */}
      <rect x="4" y="5" width="1" height="1" fill="#5cf6ff" opacity="0.9" />
      <rect x="7" y="8" width="1" height="1" fill="#fef08a" opacity="0.85" />
      <rect x="5" y="10" width="1" height="1" fill="#00f0ff" opacity="0.75" />

      {/* Raios pixelados do sol dourado nascendo atrás da nuvem */}
      <rect x="21" y="2" width="2" height="1" fill="#fef08a" />
      <rect x="15" y="4" width="1" height="1" fill="#fef08a" />
      <rect x="16" y="5" width="1" height="1" fill="#f5c542" />
      <rect x="27" y="4" width="1" height="1" fill="#fef08a" />
      <rect x="26" y="5" width="1" height="1" fill="#f5c542" />
      <rect x="29" y="9" width="1" height="2" fill="#5cf6ff" />
      <rect x="13" y="8" width="1" height="1" fill="#fde047" />

      {/* Solzinho dourado retrô (atrás da nuvem) */}
      <rect x="19" y="4" width="5" height="1" fill="#fef9c3" />
      <rect x="18" y="5" width="7" height="1" fill="#fef08a" />
      <rect x="17" y="6" width="9" height="1" fill="#fde047" />
      <rect x="16" y="7" width="11" height="1" fill="#f5c542" />
      <rect x="16" y="8" width="11" height="1" fill="#fbbf24" />
      <rect x="16" y="9" width="11" height="1" fill="#f59e0b" />
      <rect x="16" y="10" width="11" height="1" fill="#071022" opacity="0.35" />
      <rect x="16" y="11" width="11" height="1" fill="#d97706" />
      <rect x="17" y="12" width="10" height="2" fill="#b45309" />

      {/* Sombra da nuvem */}
      <rect x="7" y="25" width="18" height="1" fill="#030712" opacity="0.85" />

      {/* Contorno externo dourado luminoso da nuvem estilo Akatsuki */}
      <rect x="11" y="10" width="6" height="1" fill="#fef08a" />
      <rect x="10" y="11" width="1" height="1" fill="#fef08a" />
      <rect x="17" y="11" width="1" height="1" fill="#fef08a" />
      <rect x="9" y="12" width="1" height="1" fill="#fef08a" />
      <rect x="18" y="12" width="1" height="1" fill="#fef08a" />
      <rect x="8" y="13" width="1" height="2" fill="#fde047" />
      <rect x="19" y="13" width="4" height="1" fill="#fde047" />
      <rect x="23" y="14" width="1" height="1" fill="#fde047" />
      <rect x="5" y="15" width="3" height="1" fill="#fde047" />
      <rect x="24" y="15" width="1" height="1" fill="#fde047" />
      <rect x="4" y="16" width="1" height="1" fill="#f5c542" />
      <rect x="25" y="16" width="2" height="1" fill="#f5c542" />
      <rect x="3" y="17" width="1" height="4" fill="#f5c542" />
      <rect x="27" y="17" width="1" height="1" fill="#f5c542" />
      <rect x="28" y="18" width="1" height="3" fill="#f5c542" />
      <rect x="4" y="21" width="1" height="1" fill="#f5c542" />
      <rect x="27" y="21" width="1" height="1" fill="#f5c542" />
      <rect x="5" y="22" width="1" height="1" fill="#f59e0b" />
      <rect x="26" y="22" width="1" height="1" fill="#f59e0b" />
      <rect x="6" y="23" width="4" height="1" fill="#f59e0b" />
      <rect x="13" y="23" width="3" height="1" fill="#f59e0b" />
      <rect x="21" y="23" width="5" height="1" fill="#f59e0b" />
      <rect x="10" y="24" width="3" height="1" fill="#f59e0b" />
      <rect x="16" y="24" width="5" height="1" fill="#f59e0b" />

      {/* Corpo azul claro / celeste da nuvem */}
      <rect x="11" y="11" width="6" height="1" fill="#a5faff" />
      <rect x="10" y="12" width="8" height="1" fill="#a5faff" />
      <rect x="9" y="13" width="10" height="1" fill="#5cf6ff" />
      <rect x="9" y="14" width="14" height="1" fill="#5cf6ff" />
      <rect x="8" y="15" width="16" height="1" fill="#00f0ff" />
      <rect x="5" y="16" width="20" height="1" fill="#00f0ff" />
      <rect x="4" y="17" width="23" height="1" fill="#00d4ff" />
      <rect x="4" y="18" width="24" height="1" fill="#00d4ff" />
      <rect x="4" y="19" width="24" height="1" fill="#00a8e8" />
      <rect x="4" y="20" width="24" height="1" fill="#00a8e8" />
      <rect x="5" y="21" width="22" height="1" fill="#0077b6" />
      <rect x="6" y="22" width="20" height="1" fill="#0077b6" />
      <rect x="10" y="23" width="3" height="1" fill="#023e8a" />
      <rect x="16" y="23" width="5" height="1" fill="#023e8a" />

      {/* Espirais internas douradas e branco-gelo */}
      <rect x="12" y="13" width="2" height="1" fill="#fef9c3" />
      <rect x="11" y="14" width="1" height="2" fill="#fef9c3" />
      <rect x="14" y="14" width="1" height="1" fill="#fef9c3" />
      <rect x="12" y="16" width="2" height="1" fill="#fef9c3" />

      <rect x="7" y="17" width="2" height="1" fill="#fde047" />
      <rect x="6" y="18" width="1" height="2" fill="#fde047" />
      <rect x="9" y="19" width="1" height="1" fill="#fef9c3" />
      <rect x="7" y="20" width="2" height="1" fill="#fde047" />

      <rect x="20" y="16" width="2" height="1" fill="#fef9c3" />
      <rect x="22" y="17" width="1" height="2" fill="#fef9c3" />
      <rect x="19" y="18" width="1" height="1" fill="#fde047" />
      <rect x="20" y="19" width="2" height="1" fill="#fde047" />
      <rect x="24" y="20" width="2" height="1" fill="#fef9c3" />

      {/* Linha sutil do horizonte dourado/azul claro */}
      <rect x="4" y="27" width="24" height="1" fill="#f5c542" opacity="0.55" />
      <rect x="9" y="28" width="14" height="1" fill="#5cf6ff" opacity="0.55" />
    </svg>
  );
}
