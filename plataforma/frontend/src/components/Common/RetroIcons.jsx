import React from "react";

/**
 * Biblioteca de ícones retrô em pixel art (grade 16x16) da Amanhecer Labs.
 * Cada sprite usa uma grade 16x16 + paleta neon para manter o visual arcade coeso
 * com o ícone da nuvem Amanhecer e as caveiras de dificuldade.
 */

const BASE_PALETTE = {
  ".": null,
  k: "#070510", // contorno escuro retrô
  w: "#f8fafc", // brilho branco
  d: "#1e1638", // fundo escuro interno
  g: "#64748b", // cinza aço
  l: "#cbd5e1", // prata claro
  // Vermelho / Red Team
  r: "#f43f5e",
  R: "#fb7185",
  x: "#9f1239",
  // Ciano / Blue Team
  c: "#22d3ee",
  C: "#7dd3fc",
  b: "#0284c7",
  // Roxo / Purple Team
  p: "#b84dff",
  P: "#e9d5ff",
  v: "#7e22ce",
  // Verde / DevSecOps
  e: "#10b981",
  E: "#6ee7b7",
  f: "#047857",
  // Laranja / Amarelo / OSINT & Ouro
  o: "#fb923c",
  O: "#fdba74",
  y: "#fbbf24",
  Y: "#fef08a",
  a: "#b45309",
  // Rosa / Magenta / Crypto
  m: "#f472b6",
  M: "#fbcfe8",
  q: "#be185d",
};

const SPRITES = {
  // 1. Red Team — Mira Sniper Crimson
  red: {
    glow: "rgba(244, 63, 94, 0.6)",
    grid: [
      ".......kk.......",
      "......kRRk......",
      "....kkkRRkkk....",
      "...kRRkrrkRRk...",
      "..kRkk.kk.kkRk..",
      "..kRk..kk..kRk..",
      ".kRRk.kwwk.kRRk.",
      "kRRrrkwRRwkrrRRk",
      "kRRrrkwRRwkrrRRk",
      ".kRRk.kwwk.kRRk.",
      "..kRk..kk..kRk..",
      "..kRkk.kk.kkRk..",
      "...kRRkrrkRRk...",
      "....kkkRRkkk....",
      "......kRRk......",
      ".......kk.......",
    ],
  },

  // 2. Blue Team — Escudo Cibernético Ciano
  blue: {
    glow: "rgba(34, 211, 238, 0.6)",
    grid: [
      "......kkkk......",
      "...kkkCCCCkkk...",
      "..kCCwwwwCCcck..",
      "..kCwwCCCCccbk..",
      "..kCwCCkCCccbk..",
      "..kCCCkwwkccbk..",
      "..kCCkwccwkcbk..",
      "..kCCkcccckcbk..",
      "..kCCckkkccbbk..",
      "...kCCccccbbk...",
      "...kCCcccbbbk...",
      "....kCCcbbbk....",
      ".....kCcbbk.....",
      "......kcbk......",
      ".......kk.......",
      "................",
    ],
  },

  // 3. Purple Team — Escudo com Raio Neon (Red + Blue)
  purple: {
    glow: "rgba(184, 77, 255, 0.65)",
    grid: [
      "......kkkk......",
      "...kkkPPPPkkk...",
      "..kPPppkkppvvk..",
      "..kPppkYYkppvk..",
      "..kPpkYYykppvk..",
      "..kPkYYykpppvk..",
      "..kPkYYYYYkppk..",
      "..kPkkkYYykppk..",
      "..kPppkYYkppvk..",
      "...kPpkYkppvk...",
      "...kPpkYkppvk...",
      "....kPkkppvk....",
      ".....kPpvvkk....",
      "......kpvk......",
      ".......kk.......",
      "................",
    ],
  },

  // 4. DevSecOps — Cubo Container Esmeralda
  devsecops: {
    glow: "rgba(16, 185, 129, 0.6)",
    grid: [
      "......kkkk......",
      "....kkEEEEkk....",
      "..kkEEwwwwEEkk..",
      ".kEEEEeeeeEEEEk.",
      ".kEkkEEEEEEkkEk.",
      ".kEekkkEEkkkfEk.",
      ".kEeEekkkkfefEk.",
      ".kEeeEekfefeEEk.",
      ".kEekEekfefeEk..",
      ".kEekEekfkkfEk..",
      ".kEeeEekfeefEk..",
      "..kkEEekfeffkk..",
      "....kkEkffkk....",
      "......kkkk......",
      "................",
      "................",
    ],
  },

  // 5. OSINT — Lupa Investigativa Âmbar/Ciano
  osint: {
    glow: "rgba(251, 146, 60, 0.6)",
    grid: [
      "....kkkkkk......",
      "..kkOOOOOOkk....",
      ".kOOkkCCkkOOk...",
      ".kOkCwwwwCkOk...",
      "kOOkCwCCcCkOOk..",
      "kOOkCCCCCCkOOk..",
      "kOOkCCccCCkOOk..",
      "kOOkCccccCkOOk..",
      ".kOkCccccCkOk...",
      ".kOOkkCCkkOOk...",
      "..kkOOOOOOOkk...",
      "....kkkkkkOOok..",
      "..........kOOok.",
      "...........kOOok",
      "............kaok",
      ".............kk.",
    ],
  },

  // 6. Crypto & Estego — Chave Arcade Magenta/Ouro
  crypto: {
    glow: "rgba(244, 114, 182, 0.65)",
    grid: [
      "....kkkkkk......",
      "..kkMMMMMMkk....",
      ".kMMmmkkmmMMk...",
      ".kMmkk..kkmMk...",
      ".kMmk.ww.kmMk...",
      ".kMmkk..kkmMk...",
      ".kMMmmkkmmMMk...",
      "..kkMMmmMMkk....",
      "....kkmmkk......",
      ".....kMmk.......",
      ".....kMmkkk.....",
      ".....kMmMMk.....",
      ".....kMmkkk.....",
      ".....kMmqMMk....",
      ".....kMqmmk.....",
      "......kkkk......",
    ],
  },

  // 7. Red 01 — Terminal & Rede (Netcat + Hashes)
  network: {
    glow: "rgba(251, 113, 133, 0.55)",
    grid: [
      ".kkkkkkkkkkkkkk.",
      "kRRrrRRRRrrRRRRk",
      "kRkkkkkkkkkkkkRk",
      "kRkddddddddddkRk",
      "kRkdCCdddddkdkRk",
      "kRkddCCdddkddkRk",
      "kRkdCCddYYYYdkRk",
      "kRkddddddddddkRk",
      "kRkddRRddRRddkRk",
      "kRkddddddddddkRk",
      "kRkkkkkkkkkkkkRk",
      "kxxxxxxxxxxxxxxk",
      ".kkkkkkRRkkkkkk.",
      ".....kRRRRk.....",
      "...kkRRRRRRkk...",
      "...kkkkkkkkkk...",
    ],
  },

  // 8. Red 02 — Janela Browser Web
  browser: {
    glow: "rgba(251, 113, 133, 0.55)",
    grid: [
      ".kkkkkkkkkkkkkk.",
      "kRRkYYkEEkRRRRRk",
      "krrrrrrrrrrrrrrk",
      "kkkkkkkkkkkkkkkk",
      "kddddddddddddddk",
      "kdCCddddddddCCdk",
      "kddCCdRRRRdCCddk",
      "kdCCddRwwRddCCdk",
      "kdddddRRRRdddddk",
      "kddkkkkkkkkkkddk",
      "kddkllllllllkddk",
      "kddddddddddddddk",
      "kddggggggggggddk",
      "kddddddddddddddk",
      ".kkkkkkkkkkkkkk.",
      "................",
    ],
  },

  // 9. Red 03 — Espada Cyber-Katana (Arsenal Kali)
  sword: {
    glow: "rgba(244, 63, 94, 0.65)",
    grid: [
      "............kkk.",
      "...........kwwRk",
      "..........kwwRRk",
      ".........kwwRRk.",
      "........kwwRRk..",
      ".......kwwRRk...",
      "......kwwRRk....",
      ".....kwwRRk.....",
      "..kkkwwRRk......",
      "..kYYkRRk.......",
      "...kkYYk........",
      "...kxxkYYk......",
      "..kxxk..kk......",
      ".kYYk...........",
      ".kkk............",
      "................",
    ],
  },

  // 10. Red 04 — Microchip API / Headers / JWT
  chip: {
    glow: "rgba(244, 63, 94, 0.6)",
    grid: [
      "....k..k..k..k..",
      "....k..k..k..k..",
      "..kkkkkkkkkkkk..",
      ".kRRrrrrrrrrRRk.",
      "kkRkddddddddkRkk",
      "..RkdCCwwCCdkR..",
      "kkRkdCwwwwCdkRkk",
      "..RkdCwkwwCdkR..",
      "kkRkdCwwwwCdkRkk",
      "..RkdCCwwCCdkR..",
      "kkRkddddddddkRkk",
      ".kRRrrrrrrrrRRk.",
      "..kkkkkkkkkkkk..",
      "....k..k..k..k..",
      "....k..k..k..k..",
      "................",
    ],
  },

  // 11. Red 05 — Bug OWASP (AppSec)
  bug: {
    glow: "rgba(225, 29, 72, 0.65)",
    grid: [
      "....k......k....",
      ".....k.kk.k.....",
      ".....kRRRRk.....",
      "..k..kRwwRk..k..",
      "...kkkrrrrkkk...",
      "....kRRkkRRk....",
      ".kkkRRrkkRRrkkk.",
      "....kRRkkRRk....",
      "....kRrkkrRk....",
      ".kkkRRrkkRRrkkk.",
      "....kRRkkRRk....",
      "...kkRRkkRRkk...",
      "..k..kRrrRk..k..",
      "......kkkk......",
      "................",
      "................",
    ],
  },

  // 12. Red 06 — Pergaminho / Relatório Pentest
  scroll: {
    glow: "rgba(251, 191, 36, 0.55)",
    grid: [
      "...kkkkkkkkkk...",
      "..kYYyyyyyyYYk..",
      "..kYkkkkkkkkYk..",
      "...kYYYYYYYYk...",
      "...kYkkYYkkYk...",
      "...kYYYYYYYYk...",
      "...kYrrrrrrYk...",
      "...kYYYYYYYYk...",
      "...kYkkkkkkYk...",
      "...kYYYYYYYYk...",
      "...kYkkkkYYk....",
      "..kYYyyyyyYYk...",
      ".kYYyyyyyyyYYk..",
      ".kYkkkkkkkkkYk..",
      "..kkkkkkkkkkk...",
      "................",
    ],
  },

  // 13. Red 07 — Caixa-Preta (? Mystery Cube)
  blackbox: {
    glow: "rgba(251, 191, 36, 0.68)",
    grid: [
      ".kkkkkkkkkkkkkk.",
      "kYYYYYYYYYYYYYYk",
      "kYkkkkkkkkkkkkYk",
      "kYkddddddddddkYk",
      "kYkdddYYYYdddkYk",
      "kYkddYYddYYddkYk",
      "kYkddddddYYddkYk",
      "kYkddddYYYdddkYk",
      "kYkddddYYddddkYk",
      "kYkddddddddddkYk",
      "kYkddddYYddddkYk",
      "kYkddddddddddkYk",
      "kYkkkkkkkkkkkkYk",
      "kYYYYYYYYYYYYYYk",
      ".kkkkkkkkkkkkkk.",
      "................",
    ],
  },

  // 14. Red 08 — Radar / Operações Web Caixa-Preta
  radar: {
    glow: "rgba(251, 191, 36, 0.65)",
    grid: [
      ".....kkkkkk.....",
      "...kkYYYYYYkk...",
      "..kYkkddddkkYk..",
      ".kYkdddkkdddkYk.",
      ".kYkdRRkkdddkYk.",
      "kYkddRRkkdYYdkYk",
      "kYkddddkkYYddkYk",
      "kYkkkkkkkkkkkkYk",
      "kYkddddkkddddkYk",
      "kYkddddkkddRRkYk",
      ".kYkdddkkdddkYk.",
      ".kYkdddkkdddkYk.",
      "..kYkkddddkkYk..",
      "...kkYYYYYYkk...",
      ".....kkkkkk.....",
      "................",
    ],
  },

  // 15. Blue 01 — Clipboard de Logs & EXIF
  logs: {
    glow: "rgba(34, 211, 238, 0.55)",
    grid: [
      ".....kkkkkk.....",
      "....kCCCCCCk....",
      "..kkkCwwwwCkkk..",
      ".kCCkkkkkkkkCCk.",
      ".kCkddddddddkCk.",
      ".kCkCdddddddkCk.",
      ".kCkddCCCCCCkCk.",
      ".kCkddddddddkCk.",
      ".kCkEdddddddkCk.",
      ".kCkddCCCCCCkCk.",
      ".kCkddddddddkCk.",
      ".kCkYdddddddkCk.",
      ".kCkddCCCCddkCk.",
      ".kCkkkkkkkkkkCk.",
      "..kkkkkkkkkkkk..",
      "................",
    ],
  },

  // 16. Blue 02 — Envelope Webmail / Anti-Phishing
  mail: {
    glow: "rgba(34, 211, 238, 0.6)",
    grid: [
      "................",
      "................",
      ".kkkkkkkkkkkkkk.",
      "kCCCCCCCCCCCCCCk",
      "kCkkcccccccckkCk",
      "kCckkcccccckkcCk",
      "kCcckkcccckkccCk",
      "kCccckkYYkkcccCk",
      "kCcccwkYYkwcccCk",
      "kCcckcckkcckccCk",
      "kCckcccccccckcCk",
      "kCkcccccccccckCk",
      "kCCCCCCCCCCCCCCk",
      ".kkkkkkkkkkkkkk.",
      "................",
      "................",
    ],
  },

  // 17. Blue 03 — Monitor de Pacotes (.pcap / Onda)
  packet: {
    glow: "rgba(56, 189, 248, 0.6)",
    grid: [
      ".kkkkkkkkkkkkkk.",
      "kCCCCCCCCCCCCCCk",
      "kCkkkkkkkkkkkkCk",
      "kCkddddddddddkCk",
      "kCkdddddkddddkCk",
      "kCkddddcCddddkCk",
      "kCkdddcCCcRRdkCk",
      "kCkCCcCddCcRRkCk",
      "kCkCCddddcCCdkCk",
      "kCkdddddddCddkCk",
      "kCkddddddddddkCk",
      "kCkkkkkkkkkkkkCk",
      "kbbbbbbbbbbbbbbk",
      ".kkkkkkCCkkkkkk.",
      "....kkCCCCkk....",
      "....kkkkkkkk....",
    ],
  },

  // 18. Blue 05 — Linux Forense & Hardening (Prompt >_)
  linux: {
    glow: "rgba(129, 140, 248, 0.6)",
    grid: [
      ".kkkkkkkkkkkkkk.",
      "kPPPPppppppPPPPk",
      "kPkkkkkkkkkkkkPk",
      "kPkddddddddddkPk",
      "kPkdCCdddddddkPk",
      "kPkddCCddddddkPk",
      "kPkdddCCdddddkPk",
      "kPkddCCddddddkPk",
      "kPkdCCddEEEEEkPk",
      "kPkddddddddddkPk",
      "kPkddddddddddkPk",
      "kPkkkkkkkkkkkkPk",
      "kvvvvvvvvvvvvvvk",
      ".kkkkkkkkkkkkkk.",
      "................",
      "................",
    ],
  },

  // 19. Blue 06 — Robô Arcade (Automação Python/Shell)
  bot: {
    glow: "rgba(129, 140, 248, 0.65)",
    grid: [
      ".......kk.......",
      "......kCCk......",
      ".......kk.......",
      "...kkkkkkkkkk...",
      "..kCCCCCCCCCCk..",
      ".kCddddddddddCk.",
      ".kCdYwwddwwYdCk.",
      ".kCdYCCddCCYdCk.",
      ".kCddddddddddCk.",
      "kkCdCCCCCCCCdCkk",
      "kCkdCddddddCdkCk",
      "kkCddddddddddCkk",
      "..kCCCCCCCCCCk..",
      "...kkkCCCCkkk...",
      "....kCCkkCCk....",
      "....kkk..kkk....",
    ],
  },

  // 20. Blue 07 — SOC Sirene / Escudo Alerta DFIR
  soc: {
    glow: "rgba(52, 211, 153, 0.65)",
    grid: [
      ".......kk.......",
      "..k...kEEk...k..",
      "...k..kEEk..k...",
      ".....kkkkkk.....",
      "....kEEwwEEk....",
      "...kEEwEEwEEk...",
      "...kEEeeeeEEk...",
      "...kEEeeeeEEk...",
      "...kEeeeeeeEk...",
      "..kEEeeeeeeEEk..",
      "..kEeeeeeeeeEk..",
      ".kkkkkkkkkkkkkk.",
      ".kCCCCCCCCCCCCk.",
      ".kbbbbbbbbbbbbk.",
      "..kkkkkkkkkkkk..",
      "................",
    ],
  },

  // 21. Purple 02 — Cavalo de Xadrez (Estratégia & Tabletop)
  strategy: {
    glow: "rgba(192, 132, 252, 0.65)",
    grid: [
      ".....kkkkk......",
      "....kPPPPPkk....",
      "...kPPwwPPPPk...",
      "..kPPPkPPPPPpk..",
      ".kPPPPPPPPPPpk..",
      ".kPPPPPkkkPPpk..",
      "..kkkkk..kPPpk..",
      "........kPPPpk..",
      ".......kPPPPpk..",
      "......kPPPPPpk..",
      ".....kPPPPPPpk..",
      "....kPPPPPPPpk..",
      "...kkkkkkkkkkkk.",
      "..kCCCCCCCCCCCCk",
      "..kkkkkkkkkkkkkk",
      "................",
    ],
  },

  // 22. DevSec 02 — Foguete CI/CD & Supply Chain
  pipeline: {
    glow: "rgba(52, 211, 153, 0.65)",
    grid: [
      ".......kk.......",
      "......kEEk......",
      ".....kEEEEk.....",
      "....kEEwwEEk....",
      "....kEwCCwEk....",
      "....kEwCCwEk....",
      "....kEEwwEEk....",
      "...kEEEeeEEEk...",
      "..kEEkEeeEkEEk..",
      ".kEEk.kEek.kEEk.",
      ".kkk..kEek..kkk.",
      "......kYYk......",
      ".....kYOOYk.....",
      "......kYYk......",
      ".......kk.......",
      "................",
    ],
  },

  // 23. OSINT 02 — Pasta Secreta (Caso Arquivado)
  dossier: {
    glow: "rgba(251, 191, 36, 0.6)",
    grid: [
      "................",
      "..kkkkkk........",
      ".kOOOOOOk.......",
      ".kOooooOOkkkkkk.",
      ".kOOOOOOOOOOOOk.",
      ".kOooooooooooOk.",
      ".kOoodRRRRdooOk.",
      ".kOoodRwwRdooOk.",
      ".kOoodRRRRdooOk.",
      ".kOooooooooooOk.",
      ".kOoodkkkkdooOk.",
      ".kOooooooooooOk.",
      ".kOOOOOOOOOOOOk.",
      "..kkkkkkkkkkkk..",
      "................",
      "................",
    ],
  },

  // 24. Crypto 02 — Olho Místico Esteganografia & Reversa
  estego: {
    glow: "rgba(236, 72, 153, 0.65)",
    grid: [
      "................",
      "................",
      ".....kkkkkk.....",
      "...kkMMMMMMkk...",
      "..kMMmmmmmmMMk..",
      ".kMMmkkCCkkmMMk.",
      "kMMmkCwwwwCkmMMk",
      "kMMmkCwkkwCkmMMk",
      "kMMmkCwkkwCkmMMk",
      "kMMmkCwwwwCkmMMk",
      ".kMMmkkCCkkmMMk.",
      "..kMMmmmmmmMMk..",
      "...kkMMMMMMkk...",
      ".....kkkkkk.....",
      "................",
      "................",
    ],
  },

  // 25. Cadeado Retrô (Trilhas Bloqueadas)
  lock: {
    glow: "rgba(251, 191, 36, 0.55)",
    grid: [
      ".....kkkkkk.....",
      "....kYYYYYYk....",
      "...kYYkkkkYYk...",
      "...kYk....kYk...",
      "...kYk....kYk...",
      "..kkkkkkkkkkkk..",
      ".kYYYYYYYYYYYYk.",
      ".kYyyyyyyyyyyYk.",
      ".kYyyykkkkryyYk.",
      ".kYyyykddkyyyYk.",
      ".kYyyyykkyyyyYk.",
      ".kYyyyykkyyyyYk.",
      ".kYyyyyyyyyyyYk.",
      ".kYYYYYYYYYYYYk.",
      "..kkkkkkkkkkkk..",
      "................",
    ],
  },

  // 26. Coroa Arcade (Boss Labs)
  crown: {
    glow: "rgba(251, 191, 36, 0.72)",
    grid: [
      "................",
      "................",
      ".kk....kk....kk.",
      "kYYk..kYYk..kYYk",
      "kYYk..kYYk..kYYk",
      "kYYkk.kYYk.kkYYk",
      "kYYYYkkYYkkYYYYk",
      "kYYRYYYYYYYYRYYk",
      "kYYYYYYCCYYYYYYk",
      "kYYYYYYYYYYYYYYk",
      ".kYyyyyyyyyyyYk.",
      ".kYYYYYYYYYYYYk.",
      ".kkkkkkkkkkkkkk.",
      "................",
      "................",
      "................",
    ],
  },

  // 27. Bandeira CTF Retrô (Medalhas de Flags)
  flag: {
    glow: "rgba(34, 211, 238, 0.65)",
    grid: [
      "..kk............",
      ".kYYkkkkkkkkk...",
      ".kYYkRRRRRRRRk..",
      ".kYYkRRwwRRRRRk.",
      ".kYYkRRRRRRRRRk.",
      ".kYYkrrrrrrrrk..",
      ".kYYkRRRRRRRRRk.",
      ".kYYkrrrrrrrrk..",
      ".kYYkkkkkkkkk...",
      ".kYYk...........",
      ".kYYk...........",
      ".kYYk...........",
      ".kYYk...........",
      "kYYYYk..........",
      "kkkkkk..........",
      "................",
    ],
  },

  // 28. Estrela Arcade (Bônus Sem Spoiler / Full-Spectrum)
  star: {
    glow: "rgba(52, 211, 153, 0.65)",
    grid: [
      ".......kk.......",
      "......kYYk......",
      "......kYYk......",
      ".....kYwwYk.....",
      ".kkkkYwwwwYkkkk.",
      "kYYYYwwwwwwYYYYk",
      ".kYYYwwwwwwYYYk.",
      "..kYYYwwwwYYYk..",
      "...kYYYYYYYYk...",
      "...kYYYYYYYYk...",
      "..kYYYYkkYYYYk..",
      "..kYYkk..kkYYk..",
      ".kYYk......kYYk.",
      ".kkk........kkk.",
      "................",
      "................",
    ],
  },

  // 29. Troféu Arcade (Veterano / Especialista / Lenda)
  trophy: {
    glow: "rgba(251, 191, 36, 0.7)",
    grid: [
      "...kkkkkkkkkk...",
      "..kYYYYYYYYYYk..",
      "kkkYwwYYYYYYykkk",
      "kYkYwwYYYYYYykYk",
      "kYkYwwYYYYYYykYk",
      ".kkYYYYYYYYyykk.",
      "...kYYYYYYyyk...",
      "....kYYYYyyk....",
      ".....kkYYkk.....",
      "......kYYk......",
      "......kYYk......",
      ".....kYYYYk.....",
      "....kYyyyyYk....",
      "...kYYYYYYYYk...",
      "...kkkkkkkkkk...",
      "................",
    ],
  },
};

export const TRACK_ICON_MAP = {
  // Red Team
  "trilha-fundamentos": "network",
  "trilha-web-inspecao": "browser",
  "trilha-kali-arsenal": "sword",
  "trilha-web-headers-apis": "chip",
  "trilha-appsec-web": "bug",
  "trilha-red-metodologia": "scroll",
  "trilha-caixa-preta": "blackbox",
  "trilha-web-operacoes": "radar",
  // Blue Team
  "trilha-investigacao": "logs",
  "trilha-email-local": "mail",
  "trilha-redes-pacotes": "packet",
  "trilha-web-forense": "osint",
  "trilha-linux-forense": "linux",
  "trilha-automacao-scripts": "bot",
  "trilha-blue-soc-dfir": "soc",
  // Purple Team
  "trilha-purple-mitre": "purple",
  "trilha-purple-controles": "strategy",
  // DevSecOps
  "trilha-devsec-containers": "devsecops",
  "trilha-devsec-cicd": "pipeline",
  // OSINT
  "trilha-osint-dossies": "osint",
  "trilha-osint-investigacao": "dossier",
  // Crypto & Estego
  "trilha-crypto-cifras": "crypto",
  "trilha-crypto-estego": "estego",
};

export function RetroPixelIcon({ name = "red", size = 24, className = "", dimmed = false }) {
  const sprite = SPRITES[name] || SPRITES.red;
  const rects = [];

  sprite.grid.forEach((row, y) => {
    let x = 0;
    while (x < row.length) {
      const ch = row[x];
      const fill = BASE_PALETTE[ch];
      if (!fill) {
        x += 1;
        continue;
      }
      let span = 1;
      while (x + span < row.length && row[x + span] === ch) {
        span += 1;
      }
      rects.push(<rect key={`${x}-${y}`} x={x} y={y} width={span} height={1} fill={fill} />);
      x += span;
    }
  });

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 16 16"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      shapeRendering="crispEdges"
      className={`retro-pixel-icon ${className}`}
      style={{
        filter: dimmed ? "grayscale(0.7) opacity(0.75)" : `drop-shadow(0 0 5px ${sprite.glow})`,
      }}
      aria-hidden="true"
    >
      {rects}
    </svg>
  );
}

export function RetroDivisionIcon({ id = "red", size = 24, className = "" }) {
  const map = {
    red: "red",
    blue: "blue",
    purple: "purple",
    devsecops: "devsecops",
    osint: "osint",
    crypto: "crypto",
  };
  return <RetroPixelIcon name={map[id] || "red"} size={size} className={className} />;
}

export function RetroTrackIcon({ trilhaId, equipe = "red", size = 30, locked = false, className = "" }) {
  const iconName = TRACK_ICON_MAP[trilhaId] || equipe || "red";
  return <RetroPixelIcon name={iconName} size={size} dimmed={locked} className={className} />;
}

export function RetroLockIcon({ size = 16, className = "" }) {
  return <RetroPixelIcon name="lock" size={size} className={className} />;
}

export function RetroCrownIcon({ size = 14, className = "" }) {
  return <RetroPixelIcon name="crown" size={size} className={className} />;
}
