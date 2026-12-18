import React from "react";
import { PxClose, PxPlay, PxSparkles, PxTimer, PxAward } from "./PixelUiIcons";
import { RetroCrownIcon, RetroPixelIcon } from "./RetroIcons";
import { formatarTempo } from "../../utils/achievements";

const RANK_META = {
  S: {
    cls: "rank-s",
    titulo: "EXECUÇÃO PERFEITA",
    sub: "Concluído solo, sem dicas e sem gabarito!",
  },
  A: {
    cls: "rank-a",
    titulo: "ALTA PRECISÃO",
    sub: "Excelente desempenho com apenas 1 dica usada.",
  },
  B: {
    cls: "rank-b",
    titulo: "MISSÃO CUMPRIDA",
    sub: "Todas as flags validadas sem abrir o gabarito.",
  },
  C: {
    cls: "rank-c",
    titulo: "TREINO GUIADO",
    sub: "Concluído com apoio do gabarito. Revise os comandos!",
  },
};

export default function MissionDebriefingModal({
  debriefing,
  lab,
  proximoLab,
  onClose,
  onNextLab,
  onWriteup,
}) {
  if (!debriefing || !lab) return null;

  const rank = String(debriefing.rank || "B").toUpperCase();
  const meta = RANK_META[rank] || RANK_META.B;
  const tempoSeg = Number(debriefing.tempo_segundos || 0);
  const dicasUsadas = Number(debriefing.dicas_usadas || 0);
  const abriuGabarito = Boolean(debriefing.abriu_gabarito);
  const comboAtual = Number(debriefing.combo_atual || 0);

  const linhasXp = [
    { label: "Pontos Base do Lab", valor: Number(debriefing.pontos_base || 0), sempre: true },
    {
      label: dicasUsadas === 0 ? "Bônus Solo (+20% Sem Spoiler)" : "Bônus 1 Dica (+10%)",
      valor: Number(debriefing.bonus_sem_spoiler || 0),
    },
    {
      label: `Bônus Combo (${comboAtual}x sem erro)`,
      valor: Number(debriefing.bonus_combo || 0),
    },
    {
      label: "Bônus Missão do Dia (2× XP)",
      valor: Number(debriefing.bonus_missao_diaria || 0),
    },
    {
      label: "Bônus Desafio Semanal",
      valor: Number(debriefing.bonus_semanal || 0),
    },
    {
      label: "Bônus FIRST BLOOD!",
      valor: Number(debriefing.bonus_first_blood || 0),
      destaque: true,
    },
  ].filter((item) => item.sempre || item.valor > 0);

  const totalXp = Number(debriefing.total_xp_lab || 0);

  return (
    <div
      className="debriefing-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose?.();
      }}
    >
      <div
        className={`debriefing-modal ${meta.cls}`}
        role="dialog"
        aria-modal="true"
        aria-label={`Mission Debriefing Rank ${rank}`}
      >
        <div className="debriefing-top">
          <div className="row" style={{ gap: 8 }}>
            {lab.is_boss ? <RetroCrownIcon size={18} /> : <PxSparkles size={16} />}
            <span className="debriefing-eyebrow">
              {lab.is_boss ? "BOSS DEFEATED · MISSION DEBRIEFING" : "STAGE CLEAR · MISSION DEBRIEFING"}
            </span>
          </div>
          <button
            type="button"
            className="icon-btn"
            onClick={onClose}
            aria-label="Fechar Debriefing"
            title="Fechar (Esc)"
          >
            <PxClose size={16} />
          </button>
        </div>

        <div className="debriefing-hero">
          <div className={`debriefing-rank-badge ${meta.cls}`} aria-label={`Rank ${rank}`}>
            <span className="debriefing-rank-label">RANK</span>
            <strong className="debriefing-rank-letter">{rank}</strong>
          </div>

          <div className="debriefing-summary">
            <div className="row" style={{ gap: 6, marginBottom: 6 }}>
              <span className="badge neon">{lab.codigo || "LAB"}</span>
              {debriefing.first_blood && (
                <span className="badge first-blood-seal">⚡ FIRST BLOOD!</span>
              )}
              {comboAtual >= 2 && (
                <span className="badge combo-badge">🔥 COMBO {comboAtual}x</span>
              )}
            </div>
            <h2 className="debriefing-lab-title">{lab.titulo}</h2>
            <p className="debriefing-rank-caption">
              <strong>{meta.titulo}:</strong> {meta.sub}
            </p>
          </div>
        </div>

        <div className="debriefing-telemetry">
          <div className="debriefing-stat">
            <small>Tempo de Missão</small>
            <strong>
              <PxTimer size={13} /> {tempoSeg > 0 ? formatarTempo(tempoSeg) : "—"}
            </strong>
          </div>
          <div className="debriefing-stat">
            <small>Dicas Usadas</small>
            <strong>{dicasUsadas}</strong>
          </div>
          <div className="debriefing-stat">
            <small>Gabarito</small>
            <strong>{abriuGabarito ? "Aberto" : "Não aberto"}</strong>
          </div>
        </div>

        <div className="debriefing-xp-box">
          <div className="debriefing-xp-head">
            <PxAward size={15} />
            <span>Detalhamento de XP da Missão</span>
          </div>
          <div className="debriefing-xp-rows">
            {linhasXp.map((linha) => (
              <div
                key={linha.label}
                className={`debriefing-xp-row ${linha.destaque ? "is-highlight" : ""}`}
              >
                <span>{linha.label}</span>
                <strong>+{linha.valor} XP</strong>
              </div>
            ))}
          </div>
          <div className="debriefing-xp-total">
            <span>TOTAL GANHO NESTE LAB</span>
            <strong>+{totalXp} XP</strong>
          </div>
        </div>

        <div className="debriefing-actions">
          {proximoLab && (
            <button
              type="button"
              className="btn btn-cyan"
              onClick={() => onNextLab?.(proximoLab.id)}
              title={`Ir para [${proximoLab.codigo}] ${proximoLab.titulo}`}
            >
              <PxPlay size={15} />
              Ir para Próximo Lab ({proximoLab.codigo})
            </button>
          )}
          <button
            type="button"
            className="btn btn-purple"
            onClick={() => onWriteup?.()}
          >
            <RetroPixelIcon name="scroll" size={16} />
            Escrever Write-up
          </button>
          <button type="button" className="btn btn-sec" onClick={onClose}>
            Fechar
          </button>
        </div>
      </div>
    </div>
  );
}
