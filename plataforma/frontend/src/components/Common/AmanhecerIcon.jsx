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
      {/* Fundo CRT azul-noite profundo */}
      <rect x="1" y="1" width="30" height="30" rx="4" fill="#0B0E14" />
      <rect x="2" y="2" width="28" height="28" fill="#131823" />
      <rect x="1" y="1" width="30" height="1" fill="#00F090" opacity="0.9" />
      <rect x="1" y="30" width="30" height="1" fill="#05D9E8" opacity="0.85" />
      <rect x="1" y="1" width="1" height="30" fill="#00F090" opacity="0.7" />
      <rect x="30" y="1" width="1" height="30" fill="#9D4EDD" opacity="0.8" />

      {/* Estrelinhas / pixels CRT */}
      <rect x="4" y="5" width="1" height="1" fill="#05D9E8" opacity="0.95" />
      <rect x="7" y="8" width="1" height="1" fill="#FFC857" opacity="0.9" />
      <rect x="5" y="10" width="1" height="1" fill="#00F090" opacity="0.85" />
      <rect x="27" y="24" width="1" height="1" fill="#9D4EDD" opacity="0.9" />

      {/* Raios pixelados do sol âmbar retrô */}
      <rect x="21" y="2" width="2" height="1" fill="#FFE08A" />
      <rect x="15" y="4" width="1" height="1" fill="#FFE08A" />
      <rect x="16" y="5" width="1" height="1" fill="#FFC857" />
      <rect x="27" y="4" width="1" height="1" fill="#FFE08A" />
      <rect x="26" y="5" width="1" height="1" fill="#FFC857" />
      <rect x="29" y="9" width="1" height="2" fill="#00F090" />
      <rect x="13" y="8" width="1" height="1" fill="#FFC857" />

      {/* Solzinho âmbar retrô (atrás da nuvem) */}
      <rect x="19" y="4" width="5" height="1" fill="#FFF1C2" />
      <rect x="18" y="5" width="7" height="1" fill="#FFE08A" />
      <rect x="17" y="6" width="9" height="1" fill="#FFC857" />
      <rect x="16" y="7" width="11" height="1" fill="#FFC857" />
      <rect x="16" y="8" width="11" height="1" fill="#F2AE30" />
      <rect x="16" y="9" width="11" height="1" fill="#E09419" />
      <rect x="16" y="10" width="11" height="1" fill="#0B0E14" opacity="0.35" />
      <rect x="16" y="11" width="11" height="1" fill="#C97A10" />
      <rect x="17" y="12" width="10" height="2" fill="#9A5B0B" />

      {/* Sombra da nuvem */}
      <rect x="7" y="25" width="18" height="1" fill="#0B0E14" opacity="0.9" />

      {/* Contorno externo verde menta / ciano da nuvem cyber */}
      <rect x="11" y="10" width="6" height="1" fill="#7CFFD0" />
      <rect x="10" y="11" width="1" height="1" fill="#7CFFD0" />
      <rect x="17" y="11" width="1" height="1" fill="#7CFFD0" />
      <rect x="9" y="12" width="1" height="1" fill="#00F090" />
      <rect x="18" y="12" width="1" height="1" fill="#00F090" />
      <rect x="8" y="13" width="1" height="2" fill="#00F090" />
      <rect x="19" y="13" width="4" height="1" fill="#00F090" />
      <rect x="23" y="14" width="1" height="1" fill="#00F090" />
      <rect x="5" y="15" width="3" height="1" fill="#00F090" />
      <rect x="24" y="15" width="1" height="1" fill="#00F090" />
      <rect x="4" y="16" width="1" height="1" fill="#05D9E8" />
      <rect x="25" y="16" width="2" height="1" fill="#05D9E8" />
      <rect x="3" y="17" width="1" height="4" fill="#05D9E8" />
      <rect x="27" y="17" width="1" height="1" fill="#05D9E8" />
      <rect x="28" y="18" width="1" height="3" fill="#05D9E8" />
      <rect x="4" y="21" width="1" height="1" fill="#9D4EDD" />
      <rect x="27" y="21" width="1" height="1" fill="#9D4EDD" />
      <rect x="5" y="22" width="1" height="1" fill="#9D4EDD" />
      <rect x="26" y="22" width="1" height="1" fill="#9D4EDD" />
      <rect x="6" y="23" width="4" height="1" fill="#9D4EDD" />
      <rect x="13" y="23" width="3" height="1" fill="#9D4EDD" />
      <rect x="21" y="23" width="5" height="1" fill="#9D4EDD" />
      <rect x="10" y="24" width="3" height="1" fill="#9D4EDD" />
      <rect x="16" y="24" width="5" height="1" fill="#9D4EDD" />

      {/* Corpo ciano CRT / roxo arcade da nuvem */}
      <rect x="11" y="11" width="6" height="1" fill="#8BF6FF" />
      <rect x="10" y="12" width="8" height="1" fill="#5CEBF5" />
      <rect x="9" y="13" width="10" height="1" fill="#05D9E8" />
      <rect x="9" y="14" width="14" height="1" fill="#05D9E8" />
      <rect x="8" y="15" width="16" height="1" fill="#04B9CC" />
      <rect x="5" y="16" width="20" height="1" fill="#04A6BD" />
      <rect x="4" y="17" width="23" height="1" fill="#2A80C0" />
      <rect x="4" y="18" width="24" height="1" fill="#4E66C8" />
      <rect x="4" y="19" width="24" height="1" fill="#7656D4" />
      <rect x="4" y="20" width="24" height="1" fill="#8B4AD8" />
      <rect x="5" y="21" width="22" height="1" fill="#7B3AC0" />
      <rect x="6" y="22" width="20" height="1" fill="#5D2B96" />
      <rect x="10" y="23" width="3" height="1" fill="#462075" />
      <rect x="16" y="23" width="5" height="1" fill="#462075" />

      {/* Espirais internas fósforo verde e âmbar */}
      <rect x="12" y="13" width="2" height="1" fill="#E2E8F0" />
      <rect x="11" y="14" width="1" height="2" fill="#E2E8F0" />
      <rect x="14" y="14" width="1" height="1" fill="#00F090" />
      <rect x="12" y="16" width="2" height="1" fill="#00F090" />

      <rect x="7" y="17" width="2" height="1" fill="#00F090" />
      <rect x="6" y="18" width="1" height="2" fill="#00F090" />
      <rect x="9" y="19" width="1" height="1" fill="#E2E8F0" />
      <rect x="7" y="20" width="2" height="1" fill="#FFC857" />

      <rect x="20" y="16" width="2" height="1" fill="#E2E8F0" />
      <rect x="22" y="17" width="1" height="2" fill="#00F090" />
      <rect x="19" y="18" width="1" height="1" fill="#FFC857" />
      <rect x="20" y="19" width="2" height="1" fill="#FFC857" />
      <rect x="24" y="20" width="2" height="1" fill="#E2E8F0" />

      {/* Linha de horizonte CRT */}
      <rect x="4" y="27" width="24" height="1" fill="#00F090" opacity="0.65" />
      <rect x="9" y="28" width="14" height="1" fill="#FFC857" opacity="0.65" />
    </svg>
  );
}
