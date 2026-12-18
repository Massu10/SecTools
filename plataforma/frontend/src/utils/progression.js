import { DIVISION_IDS } from "./divisions";

/**
 * Calcula o estado de desbloqueio sequencial das trilhas por equipe.
 * A 1ª trilha de cada divisão começa desbloqueada; cada trilha seguinte exige 100%
 * dos labs da trilha anterior concluídos (exceto quando modoLivre === true).
 */
export function calcularProgressoTrilhas(
  trilhas = [],
  labs = [],
  concluidosInput = [],
  modoLivre = false
) {
  const concluidos = concluidosInput instanceof Set ? concluidosInput : new Set(concluidosInput || []);
  const mapa = {};

  DIVISION_IDS.forEach((equipe) => {
    const grupo = trilhas.filter((t) => (t.equipe || "red") === equipe);
    let anteriorDesbloqueada = true;
    let anteriorConcluida = true;
    let anteriorInfo = null;

    grupo.forEach((trilha, idx) => {
      const labsTrilha = labs.filter((l) => l.trilha_id === trilha.id);
      const total = labsTrilha.length;
      const feitos = labsTrilha.filter((l) => concluidos.has(l.id)).length;
      const pct = total > 0 ? Math.round((feitos / total) * 100) : 0;
      const concluida = total > 0 && feitos === total;
      const desbloqueada = modoLivre
        ? true
        : idx === 0
          ? true
          : anteriorDesbloqueada && anteriorConcluida;

      mapa[trilha.id] = {
        desbloqueada,
        concluida,
        feitos,
        total,
        pct,
        requisitoId: idx === 0 ? null : anteriorInfo?.id || null,
        requisitoTitulo: idx === 0 ? null : anteriorInfo?.titulo || null,
        requisitoFaltam: idx === 0 ? 0 : Math.max(0, (anteriorInfo?.total || 0) - (anteriorInfo?.feitos || 0)),
        requisitoTotal: idx === 0 ? 0 : anteriorInfo?.total || 0,
      };

      anteriorDesbloqueada = desbloqueada;
      anteriorConcluida = concluida;
      anteriorInfo = { id: trilha.id, titulo: trilha.titulo, feitos, total };
    });
  });

  return mapa;
}

export function verificarAcessoLabUI(
  labId,
  trilhas = [],
  labs = [],
  concluidosInput = [],
  modoLivre = false
) {
  const lab = labs.find((l) => l.id === labId);
  if (!lab) return { permitido: false, motivo: "Laboratório não encontrado." };
  if (modoLivre) return { permitido: true, motivo: "" };
  const progresso = calcularProgressoTrilhas(trilhas, labs, concluidosInput, modoLivre);
  const info = progresso[lab.trilha_id];
  if (info && !info.desbloqueada) {
    return {
      permitido: false,
      motivo: `Trilha bloqueada! Conclua todos os labs de "${info.requisitoTitulo}" para desbloquear.`,
    };
  }
  return { permitido: true, motivo: "" };
}
