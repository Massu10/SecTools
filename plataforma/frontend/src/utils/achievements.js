import { DIVISIONS } from "./divisions";

export function formatarTempo(segundos) {
  if (!segundos || segundos <= 0) return "—";
  const m = Math.floor(segundos / 60);
  const s = segundos % 60;
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

export function calcularMedalhas(usuario, trilhas = [], labs = []) {
  const concluidos = new Set(usuario?.labs_concluidos || []);
  const trilhasOk = new Set(usuario?.trilhas_concluidas || []);
  const semSpoiler = new Set(usuario?.labs_sem_spoiler || []);
  const flagsMap = usuario?.flags_capturadas || {};
  const totalFlags = Object.values(flagsMap).reduce(
    (acc, arr) => acc + (Array.isArray(arr) ? arr.length : 0),
    0
  );

  const bossesConcluidos = labs.filter((l) => l.is_boss && concluidos.has(l.id)).length;
  const divisoesComLab = DIVISIONS.filter((d) =>
    labs.some((l) => (l.equipe || "red") === d.id && concluidos.has(l.id))
  ).length;

  const lista = [
    {
      id: "primeiro-sangue",
      icone: "🚩",
      iconName: "flag",
      titulo: "Primeiro Sangue",
      descricao: "Capture sua primeira flag validada na plataforma.",
      desbloqueada: totalFlags >= 1,
      raridade: "comum",
    },
    {
      id: "primeira-missao",
      icone: "🚀",
      iconName: "pipeline",
      titulo: "Primeira Missão",
      descricao: "Conclua 100% do seu primeiro laboratório.",
      desbloqueada: concluidos.size >= 1,
      raridade: "comum",
    },
    {
      id: "modo-solo",
      icone: "✨",
      iconName: "star",
      titulo: "Sem Spoiler",
      descricao: "Conclua 1 lab sem abrir nenhuma dica nem o gabarito (+20% bônus).",
      desbloqueada: semSpoiler.size >= 1,
      raridade: "raro",
    },
    {
      id: "cacador-boss",
      icone: "👑",
      iconName: "crown",
      titulo: "Caçador de Boss",
      descricao: "Derrote seu primeiro Chefão (último lab de qualquer trilha).",
      desbloqueada: bossesConcluidos >= 1,
      raridade: "raro",
    },
    {
      id: "red-01",
      icone: "🎯",
      iconName: "red",
      titulo: "Operador Red 01",
      descricao: "Conclua 100% da trilha Red 01 (Fundamentos de Rede & Hashes).",
      desbloqueada: trilhasOk.has("trilha-fundamentos"),
      raridade: "raro",
    },
    {
      id: "blue-01",
      icone: "🛡️",
      iconName: "blue",
      titulo: "Sentinela Blue 01",
      descricao: "Conclua 100% da trilha Blue 01 (Higiene Web, EXIF & Logs).",
      desbloqueada: trilhasOk.has("trilha-investigacao"),
      raridade: "raro",
    },
    {
      id: "purple-01",
      icone: "⚡",
      iconName: "purple",
      titulo: "Mente Roxa",
      descricao: "Conclua 100% da trilha Purple 01 (MITRE ATT&CK & Detecção).",
      desbloqueada: trilhasOk.has("trilha-purple-mitre"),
      raridade: "epico",
    },
    {
      id: "devsec-01",
      icone: "🐳",
      iconName: "devsecops",
      titulo: "Guardião DevSecOps",
      descricao: "Conclua 100% da trilha DevSec 01 (Containers & Segredos Git).",
      desbloqueada: trilhasOk.has("trilha-devsec-containers"),
      raridade: "epico",
    },
    {
      id: "osint-01",
      icone: "🔍",
      iconName: "osint",
      titulo: "Detetive OSINT",
      descricao: "Conclua 100% da trilha OSINT 01 (Mistério do Projeto Aurora).",
      desbloqueada: trilhasOk.has("trilha-osint-dossies"),
      raridade: "raro",
    },
    {
      id: "crypto-01",
      icone: "🔐",
      iconName: "crypto",
      titulo: "Decifrador Crypto",
      descricao: "Conclua 100% da trilha Crypto 01 (Encodings, Cifras & XOR).",
      desbloqueada: trilhasOk.has("trilha-crypto-cifras"),
      raridade: "raro",
    },
    {
      id: "cloud-01",
      icone: "☁️",
      iconName: "cloud",
      titulo: "Guardião da Nuvem",
      descricao: "Conclua 100% da trilha Cloud 01 (IAM, Buckets, IMDSv2 & Logs).",
      desbloqueada: trilhasOk.has("trilha-cloud-iam-storage"),
      raridade: "epico",
    },
    {
      id: "ai-01",
      icone: "🤖",
      iconName: "ai",
      titulo: "Sentinela de IA",
      descricao: "Conclua 100% da trilha AI 01 (Segurança de IA, LLMs & Guardrails).",
      desbloqueada: trilhasOk.has("trilha-ai-llm-seguranca"),
      raridade: "epico",
    },
    {
      id: "ad-01",
      icone: "🏛️",
      iconName: "ad",
      titulo: "Protetor do Domínio",
      descricao: "Conclua 100% da trilha AD 01 (Active Directory, Kerberos & Identidade).",
      desbloqueada: trilhasOk.has("trilha-ad-identity-hardening"),
      raridade: "epico",
    },
    {
      id: "mobile-01",
      icone: "📱",
      iconName: "mobile",
      titulo: "Auditor Mobile",
      descricao: "Conclua 100% da trilha Mobile 01 (Android, iOS & OWASP MASVS).",
      desbloqueada: trilhasOk.has("trilha-mobile-masvs-fundamentos"),
      raridade: "raro",
    },
    {
      id: "iot-01",
      icone: "📡",
      iconName: "iot",
      titulo: "Guardião IoT & Rádio",
      descricao: "Conclua 100% da trilha IoT 01 (Wi-Fi, MQTT, Firmware & Hardware).",
      desbloqueada: trilhasOk.has("trilha-iot-hardware-wireless"),
      raridade: "raro",
    },
    {
      id: "rev-01",
      icone: "🔬",
      iconName: "reversing",
      titulo: "Analista de Binários",
      descricao: "Conclua 100% da trilha Rev 01 (Engenharia Reversa & Binários ELF).",
      desbloqueada: trilhasOk.has("trilha-reversa-binarios-elf"),
      raridade: "epico",
    },
    {
      id: "db-01",
      icone: "🗄️",
      iconName: "database",
      titulo: "Cofre de Dados",
      descricao: "Conclua 100% da trilha DB 01 (Segurança de Bancos SQL, NoSQL & Cache).",
      desbloqueada: trilhasOk.has("trilha-database-data-security"),
      raridade: "raro",
    },
    {
      id: "grc-01",
      icone: "⚖️",
      iconName: "grc",
      titulo: "Estrategista GRC",
      descricao: "Conclua 100% da trilha GRC 01 (Governança, Riscos & LGPD).",
      desbloqueada: trilhasOk.has("trilha-grc-lgpd-compliance"),
      raridade: "raro",
    },
    {
      id: "ot-01",
      icone: "🏭",
      iconName: "ot",
      titulo: "Defensor Industrial",
      descricao: "Conclua 100% da trilha OT 01 (Modelo Purdue, ICS & Redes Industriais).",
      desbloqueada: trilhasOk.has("trilha-ot-ics-industrial"),
      raridade: "epico",
    },
    {
      id: "dez-labs",
      icone: "🎖️",
      iconName: "sword",
      titulo: "Veterano (10 Labs)",
      descricao: "Conclua pelo menos 10 laboratórios na Amanhecer Labs.",
      desbloqueada: concluidos.size >= 10,
      raridade: "raro",
    },
    {
      id: "vinte-cinco-labs",
      icone: "🏅",
      iconName: "trophy",
      titulo: "Especialista (25 Labs)",
      descricao: "Conclua pelo menos 25 laboratórios na plataforma.",
      desbloqueada: concluidos.size >= 25,
      raridade: "epico",
    },
    {
      id: "cinquenta-labs",
      icone: "🔥",
      iconName: "radar",
      titulo: "Lenda (50 Labs)",
      descricao: "Conclua 50 laboratórios nas trilhas da Amanhecer Labs.",
      desbloqueada: concluidos.size >= 50,
      raridade: "lendario",
    },
    {
      id: "cem-flags",
      icone: "🚩",
      iconName: "flag",
      titulo: "Caçador de 100 Flags",
      descricao: "Capture 100 ou mais flags validadas no servidor.",
      desbloqueada: totalFlags >= 100,
      raridade: "epico",
    },
    {
      id: "full-spectrum",
      icone: "🌈",
      iconName: "estego",
      titulo: `Full-Spectrum (${DIVISIONS.length} Divisões)`,
      descricao: `Conclua ao menos 1 lab em cada uma das ${DIVISIONS.length} divisões de segurança.`,
      desbloqueada: divisoesComLab >= DIVISIONS.length,
      raridade: "lendario",
    },
    {
      id: "mestre-amanhecer",
      icone: "☁️",
      iconName: "amanhecer",
      titulo: "Mestre Amanhecer",
      descricao: "Conclua todas as trilhas da Amanhecer Labs.",
      desbloqueada: trilhas.length > 0 && trilhasOk.size >= trilhas.length,
      raridade: "lendario",
    },
  ];

  return {
    medalhas: lista,
    desbloqueadas: lista.filter((m) => m.desbloqueada).length,
    total: lista.length,
    totalFlags,
    bossesConcluidos,
    semSpoilerCount: semSpoiler.size,
  };
}

export function gerarRelatorioMarkdown(usuario, trilhas = [], labs = [], resumoMedalhas) {
  const concluidos = new Set(usuario?.labs_concluidos || []);
  const tempos = usuario?.tempos_labs || {};
  const semSpoiler = new Set(usuario?.labs_sem_spoiler || []);
  const dataHoje = new Date().toLocaleDateString("pt-BR");

  const ferramentasSet = new Set();
  labs
    .filter((l) => concluidos.has(l.id))
    .forEach((l) => (l.ferramentas || []).forEach((f) => ferramentasSet.add(f)));

  const linhas = [
    `# Portfólio de Cibersegurança — Amanhecer Labs`,
    ``,
    `- **Nickname:** \`@${usuario?.apelido || "visitante"}\``,
    `- **Nível Atual:** ${usuario?.nivel || "Iniciante"}`,
    `- **Pontuação Total:** ${usuario?.pontos || 0} pts`,
    `- **Labs Concluídos:** ${concluidos.size}/${labs.length}`,
    `- **Flags Capturadas:** ${resumoMedalhas.totalFlags}`,
    `- **Labs Sem Spoiler (+20%):** ${resumoMedalhas.semSpoilerCount}`,
    `- **Bosses Derrotados:** ${resumoMedalhas.bossesConcluidos}`,
    `- **Medalhas Desbloqueadas:** ${resumoMedalhas.desbloqueadas}/${resumoMedalhas.total}`,
    `- **Gerado em:** ${dataHoje}`,
    ``,
    `## Progresso por Divisão`,
    ``,
    `| Divisão | Labs Concluídos | Progresso |`,
    `| :--- | :---: | :---: |`,
  ];

  DIVISIONS.forEach((d) => {
    const ls = labs.filter((l) => (l.equipe || "red") === d.id);
    const ok = ls.filter((l) => concluidos.has(l.id)).length;
    const pct = ls.length ? Math.round((ok / ls.length) * 100) : 0;
    linhas.push(`| ${d.title} | ${ok}/${ls.length} | ${pct}% |`);
  });

  linhas.push(``, `## Ferramentas Praticadas`, ``);
  linhas.push(
    ferramentasSet.size > 0
      ? Array.from(ferramentasSet)
          .sort()
          .map((t) => `\`${t}\``)
          .join(" · ")
      : "_Conclua seu primeiro lab para listar automaticamente as ferramentas dominadas._"
  );

  linhas.push(``, `## Medalhas Conquistadas`, ``);
  const ganhas = resumoMedalhas.medalhas.filter((m) => m.desbloqueada);
  if (ganhas.length === 0) {
    linhas.push(`_Nenhuma medalha desbloqueada ainda._`);
  } else {
    ganhas.forEach((m) => {
      linhas.push(`- ${m.icone} **${m.titulo}** — ${m.descricao}`);
    });
  }

  linhas.push(``, `## Laboratórios Concluídos`, ``);
  const labsOk = labs.filter((l) => concluidos.has(l.id));
  if (labsOk.length === 0) {
    linhas.push(`_Nenhum laboratório concluído ainda._`);
  } else {
    labsOk.forEach((l) => {
      const soloTag = semSpoiler.has(l.id) ? " · Sem Spoiler" : "";
      const bossTag = l.is_boss ? " · BOSS" : "";
      const tempoTag = tempos[l.id] ? ` · Tempo: ${formatarTempo(tempos[l.id])}` : "";
      linhas.push(`- **[${l.codigo}] ${l.titulo}** (${l.modo}${bossTag}${soloTag}${tempoTag})`);
    });
  }

  return linhas.join("\n") + "\n";
}
