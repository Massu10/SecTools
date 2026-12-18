import React from "react";

/**
 * Biblioteca de sprites retrô em pixel art (grade 16x16) — CRT Dark Arcade.
 * Paleta sincronizada com:
 * - Fundo/Contorno: #0B0E14 / #131823 / #232C3F
 * - Primária (Verde Menta Cyber): #00F090
 * - Secundária (Roxo Arcade): #9D4EDD
 * - Acento (Rosa/Vermelho Neon): #FF2A6D
 * - Informação (Ciano CRT): #05D9E8
 * - Recompensa (Âmbar Retrô): #FFC857
 * - Texto: #E2E8F0 / #8B9BB4
 */

const BASE_PALETTE = {
  ".": null,
  k: "#0B0E14", // contorno escuro CRT
  w: "#E2E8F0", // brilho branco gelo
  d: "#131823", // superfície escura interna
  s: "#232C3F", // borda / chumbo pixel
  g: "#8B9BB4", // cinza azulado
  l: "#CBD5E1", // prata claro
  // Rosa/Vermelho Neon (Alerta / Crítico / Red Team)
  r: "#FF2A6D",
  R: "#FF6B9A",
  x: "#B5174B",
  // Ciano CRT (Informação / Dicas / Blue Team)
  c: "#05D9E8",
  C: "#7CF0FA",
  b: "#038EA0",
  // Roxo Arcade (Gamificação / XP / Purple Team)
  p: "#9D4EDD",
  P: "#CFA2FA",
  v: "#6928A8",
  // Verde Menta Cyber (Sucesso / Online / Terminal / DevSecOps)
  e: "#00F090",
  E: "#7CFFD0",
  f: "#00A866",
  // Âmbar Retrô (Recompensa / Pontos / Ouro / OSINT & Crypto Key)
  y: "#FFC857",
  Y: "#FFE49E",
  a: "#C48A18",
  o: "#FF9F43",
  O: "#FFC68A",
  // Magenta / Estego
  m: "#E056FD",
  M: "#F5B8FF",
  q: "#9B25B8",
};

const SPRITES = {
  // 1. Red Team — Mira Sniper Neon (#FF2A6D)
  red: {
    glow: "rgba(255, 42, 109, 0.55)",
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

  // 2. Blue Team — Escudo Cibernético Ciano CRT (#05D9E8)
  blue: {
    glow: "rgba(5, 217, 232, 0.55)",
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

  // 3. Purple Team — Escudo com Raio Arcade (#9D4EDD + #FFC857)
  purple: {
    glow: "rgba(157, 78, 221, 0.6)",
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

  // 4. DevSecOps — Cubo Container Verde Menta Cyber (#00F090)
  devsecops: {
    glow: "rgba(0, 240, 144, 0.55)",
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

  // 5. OSINT — Binóculos Investigativos (Metáfora OSINT)
  binoculars: {
    glow: "rgba(5, 217, 232, 0.55)",
    grid: [
      "................",
      "...kkk....kkk...",
      "..ksssk..ksssk..",
      "..ksgsk..ksgsk..",
      ".kssssskksssssk.",
      ".ksCCsskssCCssk.",
      ".ksCwkssssCwksk.",
      "kssCCskkkkCCsssk",
      "kssssskyyksssssk",
      "ksCCcskkkkCCcssk",
      "ksCwwcskksCwwcsk",
      "ksCcccskksCcccsk",
      ".kbbbbk..kbbbbk.",
      "..kkkk....kkkk..",
      "................",
      "................",
    ],
  },

  // 6. Forensics — Lupa Forense (#05D9E8 / #FFC857)
  magnifier: {
    glow: "rgba(5, 217, 232, 0.55)",
    grid: [
      "....kkkkkk......",
      "..kkYYYYYYkk....",
      ".kYYkkCCkkYYk...",
      ".kYkCwwwwCkYk...",
      "kYYkCwCCcCkYYk..",
      "kYYkCCCCCCkYYk..",
      "kYYkCCccCCkYYk..",
      "kYYkCccccCkYYk..",
      ".kYkCccccCkYk...",
      ".kYYkkCCkkYYk...",
      "..kkYYYYYYYkk...",
      "....kkkkkkYYak..",
      "..........kYYak.",
      "...........kYYak",
      "............kaak",
      ".............kk.",
    ],
  },

  // Alias retrocompatível para osint -> binóculos
  osint: {
    glow: "rgba(5, 217, 232, 0.55)",
    grid: [
      "................",
      "...kkk....kkk...",
      "..ksssk..ksssk..",
      "..ksgsk..ksgsk..",
      ".kssssskksssssk.",
      ".ksCCsskssCCssk.",
      ".ksCwkssssCwksk.",
      "kssCCskkkkCCsssk",
      "kssssskyyksssssk",
      "ksCCcskkkkCCcssk",
      "ksCwwcskksCwwcsk",
      "ksCcccskksCcccsk",
      ".kbbbbk..kbbbbk.",
      "..kkkk....kkkk..",
      "................",
      "................",
    ],
  },

  // 7. Cryptography — Chave Dourada de Masmorra (#FFC857)
  crypto: {
    glow: "rgba(255, 200, 87, 0.6)",
    grid: [
      "....kkkkkk......",
      "..kkYYYYYYkk....",
      ".kYYyykkyyYYk...",
      ".kYykk..kkyYk...",
      ".kYyk.ww.kyYk...",
      ".kYykk..kkyYk...",
      ".kYYyykkyyYYk...",
      "..kkYYyyYYkk....",
      "....kkyykk......",
      ".....kYyk.......",
      ".....kYykkk.....",
      ".....kYyYYk.....",
      ".....kYykkk.....",
      ".....kYyaYYk....",
      ".....kYayyk.....",
      "......kkkk......",
    ],
  },

  // 8. Web Exploitation — Globo Terrestre em Pixel (#05D9E8 + #00F090)
  globe: {
    glow: "rgba(5, 217, 232, 0.58)",
    grid: [
      ".....kkkkkk.....",
      "...kkCCCCCCkk...",
      "..kCCeeccceCCk..",
      ".kCCeeekeeecCCk.",
      ".kCeeeekeecccCk.",
      "kCCceekkcccccCCk",
      "kCcccckkeeccccCk",
      "kkkkkkkkkkkkkkkk",
      "kCcccekkeeecbcCk",
      "kCCccekkeecbbCCk",
      ".kCccekkccbbbCk.",
      ".kCCcckkcbbbbCk.",
      "..kCCcbbcbbbbk..",
      "...kkbbbbbbkk...",
      ".....kkkkkk.....",
      "................",
    ],
  },

  // 9. Reverse Engineering — Engrenagem Pixel Art (#9D4EDD + #05D9E8)
  gear: {
    glow: "rgba(157, 78, 221, 0.6)",
    grid: [
      "......kkkk......",
      "..kk..kPPk..kk..",
      ".kPPkkpPPpkkPPk.",
      ".kPppppPPppppPk.",
      "..kpPPkkkkPPpk..",
      "..kPPkddddkPPk..",
      "kkPPkdCCCCdkPPkk",
      "kPPPkdCwwCdkPPPk",
      "kPPPkdCwwCdkPPPk",
      "kkPPkdCCCCdkPPkk",
      "..kPPkddddkPPk..",
      "..kpPPkkkkPPpk..",
      ".kPppvvPPvvppPk.",
      ".kPPkkvvvvkkPPk.",
      "..kk..kvvk..kk..",
      "......kkkk......",
    ],
  },

  // 10. Forensics — Fita Cassete Retrô (#05D9E8 + #9D4EDD + #FFC857)
  cassette: {
    glow: "rgba(5, 217, 232, 0.55)",
    grid: [
      "................",
      "................",
      ".kkkkkkkkkkkkkk.",
      "kssssssssssssssk",
      "ksCCCCCCCCCCCCsk",
      "ksCYYYYYYYYYYCsk",
      "ksCkkkkkkkkkkCsk",
      "ksCkddwkkwddkCsk",
      "ksCkdwkPPkwdkCsk",
      "ksCkddwkkwddkCsk",
      "ksCkkkkkkkkkkCsk",
      "ksssskkkkkkssssk",
      "ksssksggggsksssk",
      "kssssssssssssssk",
      ".kkkkkkkkkkkkkk.",
      "................",
    ],
  },

  // 11. Pwn / Binary — Raio Neon (#05D9E8 + #FFC857)
  bolt: {
    glow: "rgba(255, 200, 87, 0.65)",
    grid: [
      "........kkkk....",
      ".......kYYyk....",
      "......kYYyk.....",
      ".....kYwwyk.....",
      "....kYwwyk......",
      "...kYwwykkkkk...",
      "..kYYYYYYYYYYk..",
      "..kkkkkkYwwyk...",
      ".......kYwwk....",
      "......kYYyk.....",
      ".....kYYyk......",
      "....kYYyk.......",
      "...kYYyk........",
      "...kYyk.........",
      "...kkk..........",
      "................",
    ],
  },

  // 12. Hints — Poção Mágica Pixel Art (#05D9E8 + #9D4EDD)
  potion: {
    glow: "rgba(5, 217, 232, 0.6)",
    grid: [
      "......kkkk......",
      ".....kYYYYk.....",
      ".....kyaayk.....",
      "....kkkkkkkk....",
      ".....kCwwCk.....",
      ".....kCddCk.....",
      "....kCddddCk....",
      "...kCdCCCCdCk...",
      "..kCdCwCCccCCk..",
      "..kCdCCCCccCCk..",
      "..kCccppppccCk..",
      "..kCcpppppvCCk..",
      "...kCCppppCCk...",
      "....kCCCCCCk....",
      ".....kkkkkk.....",
      "................",
    ],
  },

  // 13. Hints / Loading — Disquete 3.5" Pixel Art (#9D4EDD + #05D9E8)
  floppy: {
    glow: "rgba(157, 78, 221, 0.58)",
    grid: [
      ".kkkkkkkkkkkk...",
      "kPPkwwwwwwkPPk..",
      "kPPkwsssswkPPPk.",
      "kPPkwskkwwkPPPPk",
      "kPPkwskkwwkPPPPk",
      "kPPkwwwwwwkPPPPk",
      "kPPkkkkkkkkPPPPk",
      "kPPPPPPPPPPPPPPk",
      "kPPkkkkkkkkkkPPk",
      "kPPkwwwwwwwwkPPk",
      "kPPkwCCCCCCwkPPk",
      "kPPkwwwwwwwwkPPk",
      "kPPkwggggggwkPPk",
      "kPPkwwwwwwwwkPPk",
      "kPPPPPPPPPPPPPPk",
      ".kkkkkkkkkkkkkk.",
    ],
  },

  // 14. Container Loading — Ampulheta Pixel Art (#FFC857 + #05D9E8)
  hourglass: {
    glow: "rgba(255, 200, 87, 0.65)",
    grid: [
      "..kkkkkkkkkkkk..",
      "..kYYYYYYYYYYk..",
      "...kCwwwwwwCk...",
      "...kCdYYYYdCk...",
      "....kCdyydCk....",
      ".....kCyyCk.....",
      "......kCyk......",
      "......kCyk......",
      ".....kCdydCk....",
      "....kCddydCCk...",
      "...kCddyyydCk...",
      "...kCdYYYYdCk...",
      "...kCYYYYYYCk...",
      "..kYYYYYYYYYYk..",
      "..kkkkkkkkkkkk..",
      "................",
    ],
  },

  // 15. Checkpoint Flag — Pendente (Ciano CRT / Cinza)
  flagPending: {
    glow: "rgba(5, 217, 232, 0.45)",
    grid: [
      "..kk............",
      ".kggk...........",
      ".kggk...........",
      ".kggk...........",
      ".kggk...........",
      ".kggkkkkkkkkk...",
      ".kggkcccccccck..",
      ".kggkcCCcccccCk.",
      ".kggkccccccccCk.",
      ".kggkbbbbbbbbk..",
      ".kggkkkkkkkkk...",
      ".kggk...........",
      ".kggk...........",
      "kssssk..........",
      "kkkkkk..........",
      "................",
    ],
  },

  // 16. Checkpoint Flag — Capturada (Verde Menta Cyber #00F090 + Topo Ouro #FFC857!)
  flagCaptured: {
    glow: "rgba(0, 240, 144, 0.72)",
    grid: [
      "..kk............",
      ".kYYkkkkkkkkk...",
      ".kYYkEEEEEEEEk..",
      ".kYYkEEwwEEEEEk.",
      ".kYYkEEeeeeeeEk.",
      ".kYYkEeEEEEeeEk.",
      ".kYYkEeeeeeeEEk.",
      ".kYYkffffffffk..",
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

  // 17. Red 01 — Terminal & Rede (Monitor CRT Verde Menta)
  network: {
    glow: "rgba(0, 240, 144, 0.55)",
    grid: [
      ".kkkkkkkkkkkkkk.",
      "kssssssssssssssk",
      "kskkkkkkkkkkkksk",
      "kskddddddddddksk",
      "kskdEEdddddkdksk",
      "kskddEEdddkddksk",
      "kskdEEddCCCCdksk",
      "kskddddddddddksk",
      "kskddRRddRRddksk",
      "kskddddddddddksk",
      "kskkkkkkkkkkkksk",
      "kggggggggggggggk",
      ".kkkkkksskkkkkk.",
      ".....kssssk.....",
      "...kksssssskk...",
      "...kkkkkkkkkk...",
    ],
  },

  // 18. Janela Browser Web
  browser: {
    glow: "rgba(5, 217, 232, 0.55)",
    grid: [
      ".kkkkkkkkkkkkkk.",
      "krrkyykeeksssssk",
      "kssssssssssssssk",
      "kkkkkkkkkkkkkkkk",
      "kddddddddddddddk",
      "kdCCddddddddCCdk",
      "kddCCdEEEEdeCddk",
      "kdCCddEwwEddCCdk",
      "kdddddEEEEdddddk",
      "kddkkkkkkkkkkddk",
      "kddkllllllllkddk",
      "kddddddddddddddk",
      "kddggggggggggddk",
      "kddddddddddddddk",
      ".kkkkkkkkkkkkkk.",
      "................",
    ],
  },

  // 19. Pwn / Binary / Arsenal Kali — Espada Cyber-Katana (#FF2A6D + #05D9E8)
  sword: {
    glow: "rgba(255, 42, 109, 0.6)",
    grid: [
      "............kkk.",
      "...........kwwCk",
      "..........kwwCCk",
      ".........kwwCCk.",
      "........kwwCCk..",
      ".......kwwCCk...",
      "......kwwCCk....",
      ".....kwwCCk.....",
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

  // 20. Microchip API / Headers / JWT
  chip: {
    glow: "rgba(5, 217, 232, 0.6)",
    grid: [
      "....k..k..k..k..",
      "....k..k..k..k..",
      "..kkkkkkkkkkkk..",
      ".kCCccccccccCCk.",
      "kkCkddddddddkCkk",
      "..CkdEEwwEEdkC..",
      "kkCkdEwwwwEdkCkk",
      "..CkdEwkwwEdkC..",
      "kkCkdEwwwwEdkCkk",
      "..CkdEEwwEEdkC..",
      "kkCkddddddddkCkk",
      ".kCCccccccccCCk.",
      "..kkkkkkkkkkkk..",
      "....k..k..k..k..",
      "....k..k..k..k..",
      "................",
    ],
  },

  // 21. AppSec / Reverse — Bug OWASP (#FF2A6D + #00F090)
  bug: {
    glow: "rgba(255, 42, 109, 0.62)",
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

  // 22. Pergaminho / Hints / Relatório Pentest (#FFC857)
  scroll: {
    glow: "rgba(255, 200, 87, 0.55)",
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

  // 23. Caixa-Preta (? Mystery Cube #FFC857)
  blackbox: {
    glow: "rgba(255, 200, 87, 0.62)",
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

  // 24. Radar / Operações Web Caixa-Preta (#00F090 + #FF2A6D)
  radar: {
    glow: "rgba(0, 240, 144, 0.58)",
    grid: [
      ".....kkkkkk.....",
      "...kkEEEEEEkk...",
      "..kEkkddddkkEk..",
      ".kEkdddkkdddkEk.",
      ".kEkdRRkkdddkEk.",
      "kEkddRRkkdEEdkEk",
      "kEkddddkkEEddkEk",
      "kEkkkkkkkkkkkkEk",
      "kEkddddkkddddkEk",
      "kEkddddkkddRRkEk",
      ".kEkdddkkdddkEk.",
      ".kEkdddkkdddkEk.",
      "..kEkkddddkkEk..",
      "...kkEEEEEEkk...",
      ".....kkkkkk.....",
      "................",
    ],
  },

  // 25. Clipboard de Logs & EXIF
  logs: {
    glow: "rgba(5, 217, 232, 0.55)",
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

  // 26. Envelope Webmail / Anti-Phishing
  mail: {
    glow: "rgba(5, 217, 232, 0.58)",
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

  // 27. Monitor de Pacotes (.pcap / Onda)
  packet: {
    glow: "rgba(5, 217, 232, 0.58)",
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

  // 28. Linux Forense & Hardening (Prompt >_)
  linux: {
    glow: "rgba(157, 78, 221, 0.58)",
    grid: [
      ".kkkkkkkkkkkkkk.",
      "kPPPPppppppPPPPk",
      "kPkkkkkkkkkkkkPk",
      "kPkddddddddddkPk",
      "kPkdEEdddddddkPk",
      "kPkddEEddddddkPk",
      "kPkdddEEdddddkPk",
      "kPkddEEddddddkPk",
      "kPkdEEddCCCCCkPk",
      "kPkddddddddddkPk",
      "kPkddddddddddkPk",
      "kPkkkkkkkkkkkkPk",
      "kvvvvvvvvvvvvvvk",
      ".kkkkkkkkkkkkkk.",
      "................",
      "................",
    ],
  },

  // 29. Robô Arcade (Automação Python/Shell)
  bot: {
    glow: "rgba(5, 217, 232, 0.6)",
    grid: [
      ".......kk.......",
      "......kEEk......",
      ".......kk.......",
      "...kkkkkkkkkk...",
      "..kCCCCCCCCCCk..",
      ".kCddddddddddCk.",
      ".kCdYwwddwwYdCk.",
      ".kCdYEEddEEYdCk.",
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

  // 30. SOC Sirene / Escudo Alerta DFIR
  soc: {
    glow: "rgba(0, 240, 144, 0.6)",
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

  // 31. Cavalo de Xadrez (Estratégia & Tabletop)
  strategy: {
    glow: "rgba(157, 78, 221, 0.6)",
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

  // 32. Foguete CI/CD & Supply Chain
  pipeline: {
    glow: "rgba(0, 240, 144, 0.6)",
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

  // 33. Pasta Secreta (Caso Arquivado)
  dossier: {
    glow: "rgba(255, 200, 87, 0.58)",
    grid: [
      "................",
      "..kkkkkk........",
      ".kYYYYYYk.......",
      ".kYyyyyYYkkkkkk.",
      ".kYYYYYYYYYYYYk.",
      ".kYyyyyyyyyyyYk.",
      ".kYyydRRRRdyyYk.",
      ".kYyydRwwRdyyYk.",
      ".kYyydRRRRdyyYk.",
      ".kYyyyyyyyyyyYk.",
      ".kYyydkkkkdyyYk.",
      ".kYyyyyyyyyyyYk.",
      ".kYYYYYYYYYYYYk.",
      "..kkkkkkkkkkkk..",
      "................",
      "................",
    ],
  },

  // 34. Olho Investigativo (OSINT / Esteganografia)
  eye: {
    glow: "rgba(157, 78, 221, 0.6)",
    grid: [
      "................",
      "................",
      ".....kkkkkk.....",
      "...kkPPPPPPkk...",
      "..kPPppppppPPk..",
      ".kPPpkkCCkkpPPk.",
      "kPPpkCwwwwCkpPPk",
      "kPPpkCwkkwCkpPPk",
      "kPPpkCwkkwCkpPPk",
      "kPPpkCwwwwCkpPPk",
      ".kPPpkkCCkkpPPk.",
      "..kPPppppppPPk..",
      "...kkPPPPPPkk...",
      ".....kkkkkk.....",
      "................",
      "................",
    ],
  },

  // Alias retrocompatível para estego -> engrenagem/olho
  estego: {
    glow: "rgba(157, 78, 221, 0.6)",
    grid: [
      "......kkkk......",
      "..kk..kPPk..kk..",
      ".kPPkkpPPpkkPPk.",
      ".kPppppPPppppPk.",
      "..kpPPkkkkPPpk..",
      "..kPPkddddkPPk..",
      "kkPPkdCCCCdkPPkk",
      "kPPPkdCwwCdkPPPk",
      "kPPPkdCwwCdkPPPk",
      "kkPPkdCCCCdkPPkk",
      "..kPPkddddkPPk..",
      "..kpPPkkkkPPpk..",
      ".kPppvvPPvvppPk.",
      ".kPPkkvvvvkkPPk.",
      "..kk..kvvk..kk..",
      "......kkkk......",
    ],
  },

  // 35. Cadeado Retrô (Trilhas Bloqueadas / Crypto)
  lock: {
    glow: "rgba(255, 200, 87, 0.55)",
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

  // 36. Coroa Arcade (Boss Labs #FFC857)
  crown: {
    glow: "rgba(255, 200, 87, 0.7)",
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

  // 37. Bandeira CTF Retrô (Medalhas de Flags)
  flag: {
    glow: "rgba(0, 240, 144, 0.65)",
    grid: [
      "..kk............",
      ".kYYkkkkkkkkk...",
      ".kYYkEEEEEEEEk..",
      ".kYYkEEwwEEEEEk.",
      ".kYYkEEEEEEEEkk.",
      ".kYYkeeeeeeeeek.",
      ".kYYkEEEEEEEEk..",
      ".kYYkffffffffk..",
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

  // 38. Estrela Arcade (Bônus Sem Spoiler / Full-Spectrum)
  star: {
    glow: "rgba(255, 200, 87, 0.65)",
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

  // 39. Troféu Arcade (Ranking / Conquistas #FFC857)
  trophy: {
    glow: "rgba(255, 200, 87, 0.68)",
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

  // 40. Terminal Retrô (Programação & Automação Shell/Python #00F090)
  terminal: {
    glow: "rgba(0, 240, 144, 0.6)",
    grid: [
      "................",
      ".kkkkkkkkkkkkkk.",
      "kssssssssssssssk",
      "ksrkskekkkkkkksk",
      "kkkkkkkkkkkkkkkk",
      "kddddddddddddddk",
      "kddEEddddddddddk",
      "kdddEEdddddddddk",
      "kddddEEddddddddk",
      "kdddEEddEEEEEddk",
      "kddEEddddddddddk",
      "kddddddddddddddk",
      "kddCCddCCCCCdddk",
      "kddddddddddddddk",
      ".kkkkkkkkkkkkkk.",
      "................",
    ],
  },

  // 41. Cloud Security — Nuvem Ciano + Cadeado Dourado (#05D9E8 + #FFC857)
  cloud: {
    glow: "rgba(5, 217, 232, 0.62)",
    grid: [
      "................",
      ".....kkkkk......",
      "....kCCCCCk.....",
      "..kkCwwwwwCkk...",
      ".kCCCwwwwwCCCk..",
      "kCCcccCCCcccCCk.",
      "kCcbbckkkcbbcck.",
      "kCbbckYYYkcbbck.",
      "kCbbckYdkYcbcck.",
      ".kbbkkYYYkkbbk..",
      "..kkkYYYYYkkk...",
      "....kYyyyYk.....",
      "....kYykYYk.....",
      "....kYYYYYk.....",
      ".....kkkkk......",
      "................",
    ],
  },

  // 42. API Security — Endpoint Chaves JSON Neon (#FF2A6D + #FFC857)
  api: {
    glow: "rgba(255, 42, 109, 0.58)",
    grid: [
      "................",
      "...kkk....kkk...",
      "..kRRk....kRRk..",
      "..kRk..kk..kRk..",
      ".kRRk.kYYk.kRRk.",
      ".kRk.kYyyYk.kRk.",
      "kRRk.kYwwYk.kRRk",
      "krrk..kYYk..krrk",
      "kRRk..kYYk..kRRk",
      ".kRk.kYwwYk.kRk.",
      ".kRRk.kYYk.kRRk.",
      "..kRk..kk..kRk..",
      "..kRRk....kRRk..",
      "...kkk....kkk...",
      "................",
      "................",
    ],
  },

  // 43. Análise Estática & Assinaturas — Escudo Binário Ciano/Menta (#05D9E8 + #00F090)
  yara: {
    glow: "rgba(5, 217, 232, 0.6)",
    grid: [
      ".....kkkkkk.....",
      "...kkCCCCCCkk...",
      "..kCCdddddbCCk..",
      ".kCCdEEddEEdbCk.",
      ".kCddEEddEEddbk.",
      ".kCddEddddEddbk.",
      ".kCddddEEddddbk.",
      ".kCddEEEEEEddbk.",
      "..kCdddEEdddbk..",
      "..kCCdEEdEEdbk..",
      "...kCCddddbbk...",
      "....kCCddbbk....",
      ".....kCcbbk.....",
      "......kcbk......",
      ".......kk.......",
      "................",
    ],
  },

  // 44. AI & LLM Security — Núcleo Neural Neon (#9D4EDD + #05D9E8)
  ai: {
    glow: "rgba(167, 139, 250, 0.62)",
    grid: [
      "................",
      "....kkkkkkkk....",
      "..kkPPppppPPkk..",
      ".kPPddCCddCCPPk.",
      ".kPddCwwCCwwdPk.",
      "kPPdCwwCCwwCdPPk",
      "kPpdCCCCCCCCdpPk",
      "kPpddPPwwPPddpPk",
      "kPpddPwwwwPddpPk",
      "kPPdCCCCCCCCdPPk",
      ".kPddCddCddCdPk.",
      ".kPPddPPddPPvPk.",
      "..kkvvppppvvkk..",
      "....kkvvvvkk....",
      "......kkkk......",
      "................",
    ],
  },

  // 45. Active Directory & Identity — Árvore de Domínio (#60A5FA + #FFC857)
  ad: {
    glow: "rgba(96, 165, 250, 0.6)",
    grid: [
      "................",
      ".....kkkkkk.....",
      ".....kYYYYk.....",
      ".....kYwwYk.....",
      ".....kYYYYk.....",
      ".....kkCCkk.....",
      ".......kCk......",
      "..kkkkkkkkkkkk..",
      "..kCCk.kCk.kCCk.",
      ".kkkkk.kkk.kkkkk",
      ".kCCCk.kCk.kCCCk",
      ".kCwkCkCwkCkCwkC",
      ".kCCCk.kCk.kCCCk",
      ".kkkkk.kkk.kkkkk",
      "................",
      "................",
    ],
  },

  // 46. Mobile Security — Smartphone + Escudo Menta (#00F090 + #CBD5E1)
  mobile: {
    glow: "rgba(52, 211, 153, 0.6)",
    grid: [
      "....kkkkkkkk....",
      "...kllllllllk...",
      "...klkddddklk...",
      "...klddddddlk...",
      "...kldkkkkdlk...",
      "...kldkEEkdlk...",
      "...kldkEwEdlk...",
      "...kldkEEedlk...",
      "...kldkEeedlk...",
      "...klddkekdlk...",
      "...kldddkddlk...",
      "...klddddddlk...",
      "...kllkwwkllk...",
      "...kllllllllk...",
      "....kkkkkkkk....",
      "................",
    ],
  },

  // 47. IoT, Hardware & Wireless — Antena & Ondas de Rádio (#FB923C + #FFC857)
  iot: {
    glow: "rgba(251, 146, 60, 0.6)",
    grid: [
      "................",
      "..kk........kk..",
      ".kOOk..kk..kOOk.",
      "kOk..kOOOOk..kOk",
      "kOk.kOk..kOk.kOk",
      "kOk..k.kk.k..kOk",
      ".kOk..kYYk..kOk.",
      "..kk..kYYk..kk..",
      ".......kk.......",
      "......kllk......",
      ".....kllggk.....",
      "....kllggssk....",
      "...kllggssssk...",
      "..kkkkkkkkkkkk..",
      "................",
      "................",
    ],
  },

  // 48. Engenharia Reversa — Binário ELF & Engrenagem Neon (#FF2A6D + #E2E8F0)
  reversing: {
    glow: "rgba(244, 63, 94, 0.6)",
    grid: [
      "................",
      "..kkkkkkkkkkkk..",
      ".kddddddddddddk.",
      ".kdRRdwdRRdwwdk.",
      ".kdRddwdRddwddk.",
      ".kdRRdwdRRdwwdk.",
      ".kddddddddddddk.",
      ".kdwwdRRdwdRRdk.",
      ".kdwddRddwdRddk.",
      ".kdwwdRRdwdRRdk.",
      ".kddddddddddddk.",
      ".kdRRRRRRRRRRdk.",
      ".kddddddddddddk.",
      "..kkkkkkkkkkkk..",
      "................",
      "................",
    ],
  },

  // 49. Database & Data Security — Cilindro de Banco Ciano/Menta (#2DD4BF + #05D9E8)
  database: {
    glow: "rgba(45, 212, 191, 0.6)",
    grid: [
      "................",
      "...kkkkkkkkkk...",
      "..kCCCCCCCCCCk..",
      ".kCCwwwwwwwwCCk.",
      ".kCCccccccccCCk.",
      ".kbbkkkkkkkkbbk.",
      ".kbbccccccccbbk.",
      ".kbbccEEEEccbbk.",
      ".kbbkkkkkkkkbbk.",
      ".kbbccccccccbbk.",
      ".kbbccEEEEccbbk.",
      ".kbbkkkkkkkkbbk.",
      ".kbbccccccccbbk.",
      "..kbbbbbbbbbbk..",
      "...kkkkkkkkkk...",
      "................",
    ],
  },

  // 50. GRC & LGPD — Balança / Selo Dourado de Governança (#FACC15 + #FFC857)
  grc: {
    glow: "rgba(250, 204, 21, 0.62)",
    grid: [
      ".......kk.......",
      "......kYYk......",
      "..kkkkkkkkkkkk..",
      ".kYYYYYYYYYYYYk.",
      ".kYkk..kYk..kkYk",
      ".kYk...kYk...kYk",
      "kYyk..kYk...kyYk",
      "kYYYk.kYk..kYYYk",
      "kYyyk.kYk..kyyYk",
      ".kkk...kYk...kkk",
      ".......kYk......",
      "......kYYYk.....",
      "....kkYYYYYkk...",
      "...kYYYYYYYYYk..",
      "...kkkkkkkkkkk..",
      "................",
    ],
  },

  // 51. OT / ICS Industrial — Planta Industrial & Escudo (#F97316 + #FFC857)
  ot: {
    glow: "rgba(249, 115, 22, 0.6)",
    grid: [
      "................",
      "..kkk...........",
      "..kOOk..........",
      "..kOok..kkk.....",
      "..kOok.ksssk....",
      "..kOok.ksOsk.kk.",
      "..kOokkksOskkOOk",
      ".kOOOOOOOOOOOOOk",
      ".kOOyyOOOOyyOOOk",
      ".kOOyyOOOOyyOOOk",
      ".kOOOOOOOOOOOOOk",
      ".kOOssOOOOssOOOk",
      ".kOOssOOOOssOOOk",
      ".kkkkkkkkkkkkkkk",
      "................",
      "................",
    ],
  },

  // 52. SecArch — Blueprint / Escudo Arquitetural (#818CF8 / #CFA2FA + #05D9E8)
  secarch: {
    glow: "rgba(129, 140, 248, 0.6)",
    grid: [
      "................",
      "..kkkkkkkkkkkk..",
      ".kssssssssssssk.",
      ".ksPPPPccPPPPsk.",
      ".ksPddkwwkddPsk.",
      ".ksPdkwCCwkdPsk.",
      ".ksPdkwccwkdPsk.",
      ".kssckkkkkkcssk.",
      ".ksPdkPPPPkdPsk.",
      ".ksPdkPwwPkdPsk.",
      ".ksPddkPPkddPsk.",
      "..ksPPkcckPPsk..",
      "...ksskkkkssk...",
      "....kksssskk....",
      "......kkkk......",
      "................",
    ],
  },

  // 53. CTI — Diamond Model & Radar de Inteligência (#E879F9 / #F5B8FF)
  cti: {
    glow: "rgba(232, 121, 249, 0.62)",
    grid: [
      "................",
      ".......kk.......",
      "......kMMk......",
      ".....kMmmMk.....",
      "....kMmqqmMk....",
      "...kMmqwwqmMk...",
      "..kMmqwCCwqmMk..",
      ".kMmqwCkkCwqmMk.",
      ".kMmqwCkkCwqmMk.",
      "..kMmqwCCwqmMk..",
      "...kMmqwwqmMk...",
      "....kMmqqmMk....",
      ".....kMmmMk.....",
      "......kMMk......",
      ".......kk.......",
      "................",
    ],
  },

  // 54. Engenharia Social (Fator Humano) — Escudo Humano (#FB7185 / #FF6B9A)
  soceng: {
    glow: "rgba(251, 113, 133, 0.6)",
    grid: [
      "................",
      "..kkkkkkkkkkkk..",
      ".kRRRRRRRRRRRRk.",
      ".kRrrrrrrrrrrRk.",
      ".kRrkkwwwwkkrRk.",
      ".kRrkwwOOwwkrRk.",
      ".kRrkwwOOwwkrRk.",
      ".kRrrkkwwkkrrRk.",
      ".kRrkRRRRRRkrRk.",
      ".kRrkwRRRRwkrRk.",
      "..kRkwwwwwwkrk..",
      "..kRrrrrrrrrRk..",
      "...kRxxxxxxRk...",
      "....kRxxxxRk....",
      ".....kkkkkk.....",
      "................",
    ],
  },

  // 55. Web3 Security — Cubo Blockchain / Smart Contract (#4ADE80 / #00F090)
  web3: {
    glow: "rgba(74, 222, 128, 0.6)",
    grid: [
      "................",
      "......kkkk......",
      "....kkEEEEkk....",
      "..kkEEEEEEEEkk..",
      ".kEEkEEEEEEkEEk.",
      ".kEekEkkkkEkfEk.",
      ".kEekEkyyEkffEk.",
      ".kEekEkyyEkffEk.",
      ".kEekEkkkkEkffk.",
      ".kEeekeeeeekffk.",
      ".kffekeeeeekffk.",
      "..kkfekeeekfkk..",
      "....kkfeeekk....",
      "......kkkk......",
      "................",
      "................",
    ],
  },

  // 56. Blue Team — Memória RAM & Forense Windows (#05D9E8 / #7CF0FA)
  memory: {
    glow: "rgba(5, 217, 232, 0.58)",
    grid: [
      "................",
      "................",
      "..kkkkkkkkkkkk..",
      ".kssssssssssssk.",
      ".ksCCskCCskCCsk.",
      ".ksccskccskccsk.",
      ".ksccskccskccsk.",
      ".ksccskccskccsk.",
      ".kssssssssssssk.",
      ".kyykyykkyykyyk.",
      "..kkkkkkkkkkkk..",
      "................",
      "................",
      "................",
      "................",
      "................",
    ],
  },

  // 57. Blue Team — Motor SIEM Ao Vivo & Telemetria JSONL (#05D9E8 / #FF2A6D)
  siem: {
    glow: "rgba(5, 217, 232, 0.65)",
    grid: [
      "................",
      ".kkkkkkkkkkkkkk.",
      "kssssssssssssssk",
      "ksddddddddddddsk",
      "ksdCCddCddddrdsk",
      "ksdccdCcdCCdRdsk",
      "ksdCdcCdcdddrdsk",
      "ksddddcdddddddsk",
      "ksdeeeedyyyyddsk",
      "ksddddddddddddsk",
      "kssssssssssssssk",
      ".kkkkkksskkkkkk.",
      "......kssk......",
      "....kksssskk....",
      "...kkkkkkkkkk...",
      "................",
    ],
  },

  // 58. DevSecOps — Linux SSH Live & Hardening CIS (#00F090 / #FFC857)
  ssh: {
    glow: "rgba(0, 240, 144, 0.62)",
    grid: [
      "................",
      ".kkkkkkkkkkkkkk.",
      "kssssssssssssssk",
      "ksrdydeedssssssk",
      "kssssssssssssssk",
      "ksddddddddddddsk",
      "ksdEdddddyydddsk",
      "ksddEdddyYYyddsk",
      "ksdEdddddyydddsk",
      "ksdddeeeeddyddsk",
      "ksdddddddddyydsk",
      "ksdddddddddyddsk",
      "kssssssssssssssk",
      ".kkkkkkkkkkkkkk.",
      "................",
      "................",
    ],
  },
  // 20. NetSec — Firewall / Roteador Escudo Ciano-Menta 16x16
  netsec: {
    glow: "rgba(20, 184, 166, 0.62)",
    grid: [
      "................",
      "..kkkkkkkkkkkk..",
      ".kccEccccccEcck.",
      ".kckkkkkkkkkkck.",
      ".kcdccwccwccdek.",
      ".kckkkkkkkkkkck.",
      ".kceEccccccEeck.",
      ".kckkkkkkkkkkck.",
      "..kcckcccckcck..",
      "...kkkkeeekk....",
      "....kceeecek....",
      "....kcewwcek....",
      ".....kcecek.....",
      "......kcck......",
      ".......kk.......",
      "................",
    ],
  },
};

export const TRACK_ICON_MAP = {
  // Red Team — Pwn/Binary (espada/raio), Web (globo), AppSec (bug), Terminal
  "trilha-fundamentos": "network",
  "trilha-web-inspecao": "globe",
  "trilha-kali-arsenal": "sword",
  "trilha-web-headers-apis": "chip",
  "trilha-appsec-web": "bug",
  "trilha-red-metodologia": "scroll",
  "trilha-caixa-preta": "blackbox",
  "trilha-web-operacoes": "radar",
  "trilha-red-automacao-pentest": "terminal",
  "trilha-red-api-security": "api",
  "trilha-red-arena-interativa": "sword",
  // Blue Team — Forensics (lupa / fita cassete), E-mail, Pacotes, Automação, SOC, Estática
  "trilha-investigacao": "magnifier",
  "trilha-email-local": "mail",
  "trilha-redes-pacotes": "packet",
  "trilha-web-forense": "cassette",
  "trilha-linux-forense": "linux",
  "trilha-automacao-scripts": "bot",
  "trilha-blue-soc-dfir": "soc",
  "trilha-blue-yara-artefatos": "yara",
  "trilha-blue-windows-memoria": "memory",
  "trilha-blue-siem-live": "siem",
  // Purple Team — Escudo + Raio / Estratégia / Radar Detecção / Cyber Range
  "trilha-purple-mitre": "purple",
  "trilha-purple-controles": "strategy",
  "trilha-purple-engenharia-deteccao": "radar",
  "trilha-purple-cyber-range": "radar",
  // DevSecOps — Containers / Pipeline / K8s / Linux SSH Live
  "trilha-devsec-containers": "devsecops",
  "trilha-devsec-cicd": "pipeline",
  "trilha-devsec-k8s-iac": "chip",
  "trilha-devsec-linux-ssh-live": "ssh",
  // OSINT — Binóculos / Olho Investigativo / Globo
  "trilha-osint-dossies": "binoculars",
  "trilha-osint-investigacao": "eye",
  "trilha-osint-documentos-infra": "scroll",
  // Crypto & Estego / Reverse — Chave Dourada de Masmorra / Engrenagem / Cadeado
  "trilha-crypto-cifras": "crypto",
  "trilha-crypto-estego": "gear",
  "trilha-crypto-moderna-assinaturas": "lock",
  // Cloud Security — Nuvem + Rede + Cluster + Patch-and-Verify
  "trilha-cloud-iam-storage": "cloud",
  "trilha-cloud-redes-vpc": "network",
  "trilha-cloud-kubernetes-serverless": "pipeline",
  "trilha-cloud-remediacao-live": "cloud",
  // SecArch 03 — OpenAPI / GraphQL / PKCE Live
  "trilha-secarch-api-graphql-live": "secarch",
  // Novas 8 Divisões
  "trilha-ai-llm-seguranca": "ai",
  "trilha-ad-identity-hardening": "ad",
  "trilha-mobile-masvs-fundamentos": "mobile",
  "trilha-iot-hardware-wireless": "iot",
  "trilha-reversa-binarios-elf": "reversing",
  "trilha-database-data-security": "database",
  "trilha-grc-lgpd-compliance": "grc",
  "trilha-ot-ics-industrial": "ot",
  // Novas 4 Divisões
  "trilha-secarch-threat-modeling": "secarch",
  "trilha-cti-inteligencia-ameacas": "cti",
  "trilha-soceng-defesa-humana": "soceng",
  "trilha-web3-smart-contracts": "web3",
  // Track 02 — Trilhas Avançadas das 12 Divisões Recentes
  "trilha-ai-operacoes-governanca": "ai",
  "trilha-ad-defesa-identidade-avancada": "ad",
  "trilha-mobile-apis-resiliencia": "mobile",
  "trilha-iot-redes-gestao-frota": "iot",
  "trilha-reversa-hardening-analise": "reversing",
  "trilha-database-resiliencia-auditoria": "database",
  "trilha-grc-auditoria-continuidade": "grc",
  "trilha-ot-resposta-resiliencia": "ot",
  "trilha-secarch-cloud-resiliencia": "secarch",
  "trilha-cti-operacionalizacao": "cti",
  "trilha-soceng-simulacoes-metricas": "soceng",
  "trilha-web3-governanca-monitoramento": "web3",
  // 20ª Divisão (NetSec) + Expansão Abrangência Total
  "trilha-netsec-perimetro-vpn": "netsec",
  "trilha-netsec-wireless-voip": "iot",
  "trilha-blue-kql-hardening": "siem",
  "trilha-cloud-multicloud-azure-gcp": "cloud",
  "trilha-crypto-pki-pqc": "lock",
  "trilha-ai-rag-atlas-mcp": "ai",
  "trilha-red-clientside-codereview": "bug",
  "trilha-grc-crise-forense-legal": "grc",
  // Pacote Final: Track 03 + CTF Capstone Mestre Amanhecer
  "trilha-database-datalakes-vector": "database",
  "trilha-mobile-webviews-pinning-attest": "mobile",
  "trilha-ot-protocolos-iec62443": "ot",
  "trilha-reversa-pe-macros-memory": "reversing",
  "trilha-ad-tier0-paw-bloodhound": "ad",
  "trilha-purple-capstone-final": "trophy",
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
    red: "sword",
    blue: "blue",
    purple: "purple",
    devsecops: "devsecops",
    osint: "binoculars",
    crypto: "crypto",
    cloud: "cloud",
    ai: "ai",
    ad: "ad",
    mobile: "mobile",
    iot: "iot",
    reversing: "reversing",
    database: "database",
    grc: "grc",
    ot: "ot",
    secarch: "secarch",
    cti: "cti",
    soceng: "soceng",
    web3: "web3",
    netsec: "netsec",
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

/**
 * Bandeirinha de checkpoint retrô (estilo Mario/Sonic):
 * - Pendente: ciano CRT rebaixada
 * - Capturada: verde menta cyber (#00F090) erguida com topo dourado (#FFC857)
 */
export function RetroCheckpointFlag({ captured = false, size = 20, className = "" }) {
  return (
    <RetroPixelIcon
      name={captured ? "flagCaptured" : "flagPending"}
      size={size}
      className={`${captured ? "checkpoint-flag-captured" : "checkpoint-flag-pending"} ${className}`}
    />
  );
}

/**
 * Status visual do container do Lab:
 * - loading: ampulheta / disquete pixel art animado enquanto sobe/troca/para o container
 * - online: LED/geminha pixelada piscando em verde menta (#00F090)
 * - offline/standby: LED apagado/vermelho neon (#FF2A6D)
 */
export function RetroLabStatusLed({ online = false, loading = false, size = 16 }) {
  if (loading) {
    return (
      <span className="status-loading-wrap" title="Carregando container...">
        <RetroPixelIcon name="hourglass" size={size} className="pixel-hourglass-anim" />
      </span>
    );
  }
  return (
    <span
      className={`status-led ${online ? "online" : "offline"}`}
      aria-label={online ? "Online" : "Standby"}
      title={online ? "Container Online" : "Container em Standby"}
    />
  );
}
