import React from "react";
import {
  Flag,
  Play,
  Square,
  RotateCcw,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  ArrowRightLeft,
} from "lucide-react";
import DifficultySkulls from "../Common/DifficultySkulls";
import {
  RetroDivisionIcon,
  RetroTrackIcon,
  RetroLockIcon,
  RetroCrownIcon,
} from "../Common/RetroIcons";
import { getDivisionMeta } from "../../utils/divisions";

export default function TrackCard({
  trilha,
  todosLabsTrilha,
  labsVisiveis,
  info,
  isOpen,
  concluidos,
  flagsPorLab,
  labAtivo,
  labAcaoId,
  onToggle,
  onSelectLab,
  onStartLab,
  onStopActiveLab,
}) {
  const equipe = trilha.equipe || "red";
  const divMeta = getDivisionMeta(equipe);
  const { desbloqueada, feitos, pct } = info;
  const ocupado = Boolean(labAcaoId);
  const parandoAgora = labAcaoId === "__parar__";

  return (
    <div
      className={`track-card team-${equipe} ${
        !desbloqueada ? "is-locked" : isOpen ? "is-open" : "is-collapsed"
      }`}
    >
      <button
        type="button"
        className="track-toggle-header"
        onClick={() => onToggle(trilha.id)}
        aria-expanded={isOpen}
        disabled={!desbloqueada}
      >
        <div className="track-toggle-left">
          <span className={`track-chevron ${!desbloqueada ? "is-locked" : ""}`}>
            {!desbloqueada ? (
              <RetroLockIcon size={16} />
            ) : isOpen ? (
              <ChevronDown size={18} />
            ) : (
              <ChevronRight size={18} />
            )}
          </span>
          <span className={`track-retro-icon-box team-${equipe} ${!desbloqueada ? "is-locked" : ""}`}>
            <RetroTrackIcon trilhaId={trilha.id} equipe={equipe} size={30} locked={!desbloqueada} />
          </span>
          <div>
            <div className="row" style={{ gap: 8, marginBottom: 6 }}>
              <span className={`badge team-${equipe}`}>
                <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                  <RetroDivisionIcon id={equipe} size={13} /> {divMeta.short}
                </span>
              </span>
              <span style={{ fontSize: "0.75rem", color: "var(--muted)" }}>{trilha.nivel}</span>
            </div>
            <h2 style={{ margin: "0 0 6px" }}>{trilha.titulo}</h2>
            <p style={{ margin: 0, fontSize: "0.88rem", color: "var(--muted)" }}>
              {trilha.descricao}
            </p>
            {!desbloqueada && info.requisitoTitulo && (
              <div className="track-lock-note">
                <RetroLockIcon size={14} />
                <span>
                  Conclua todos os labs de <strong>{info.requisitoTitulo}</strong>
                  {info.requisitoTotal > 0
                    ? ` (faltam ${info.requisitoFaltam}/${info.requisitoTotal})`
                    : ""}{" "}
                  para liberar esta trilha.
                </span>
              </div>
            )}
          </div>
        </div>

        <div className="row" style={{ flexShrink: 0 }}>
          <DifficultySkulls trilhaId={trilha.id} nivel={trilha.nivel} size={18} />
          {!desbloqueada ? (
            <span className="badge locked-badge" style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
              <RetroLockIcon size={13} />
              Bloqueada
            </span>
          ) : (
            <span className={`badge ${pct === 100 ? "ok" : "accent"}`}>
              {feitos}/{todosLabsTrilha.length} concluído(s)
            </span>
          )}
        </div>
      </button>

      {isOpen && (
        <div className="track-body">
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${pct}%` }} />
          </div>

          <div className="lab-grid">
            {labsVisiveis.map((lab) => {
              const done = concluidos.has(lab.id);
              const rodando = labAtivo?.lab_id === lab.id;
              const outroRodando = Boolean(labAtivo?.lab_id && labAtivo.lab_id !== lab.id);
              const iniciandoEste = labAcaoId === lab.id;
              const totalF = (lab.flags || []).length;
              const capSet = new Set(flagsPorLab[lab.id] || []);
              const capF = (lab.flags || []).filter((f) => capSet.has(f.id)).length;
              const tools = (lab.ferramentas || []).slice(0, 3);

              return (
                <div className={`lab-tile ${rodando ? "is-running" : ""} ${done ? "is-done" : ""}`} key={lab.id}>
                  <div>
                    <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}>
                      <span className={`badge ${rodando || done ? "ok" : `team-${equipe}`}`}>
                        {rodando ? (
                          "● Rodando"
                        ) : done ? (
                          <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                            <CheckCircle2 size={11} /> Concluído
                          </span>
                        ) : (
                          lab.codigo || lab.modo
                        )}
                      </span>
                      <span className="badge accent">
                        <Flag size={11} style={{ verticalAlign: "middle", marginRight: 3 }} />
                        {capF}/{totalF} • {lab.pontos} pts
                      </span>
                    </div>

                    <div className="row" style={{ gap: 6, marginBottom: 6 }}>
                      <DifficultySkulls trilhaId={lab.trilha_id} modo={lab.modo} size={15} />
                      {lab.is_boss && (
                        <span className="badge boss" style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                          <RetroCrownIcon size={13} /> BOSS
                        </span>
                      )}
                    </div>

                    <h4>{lab.titulo}</h4>
                    <p>{lab.resumo}</p>

                    {tools.length > 0 && (
                      <div className="lab-tools-row">
                        {tools.map((t) => (
                          <span className="lab-tool-tag" key={t}>
                            {t}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="lab-tile-actions">
                    {rodando ? (
                      <>
                        <button
                          type="button"
                          className="btn btn-cyan btn-sm"
                          style={{ flex: 1 }}
                          onClick={() => onSelectLab(lab.id)}
                        >
                          <Play size={14} />
                          Abrir (Online)
                        </button>
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          disabled={ocupado}
                          onClick={() => onStopActiveLab?.()}
                          title="Parar este laboratório"
                        >
                          <Square size={13} />
                          {parandoAgora ? "..." : "Parar"}
                        </button>
                      </>
                    ) : outroRodando ? (
                      <>
                        <button
                          type="button"
                          className="btn btn-cyan btn-sm"
                          style={{ flex: 1 }}
                          disabled={ocupado}
                          onClick={() => onStartLab?.(lab.id, true)}
                          title="Para o lab atual e inicia este automaticamente"
                        >
                          <ArrowRightLeft size={14} />
                          {iniciandoEste ? "Trocando..." : "Trocar e Iniciar"}
                        </button>
                        <button
                          type="button"
                          className="btn btn-sec btn-sm"
                          onClick={() => onSelectLab(lab.id)}
                        >
                          {done ? <RotateCcw size={13} /> : "Abrir"}
                        </button>
                      </>
                    ) : (
                      <>
                        <button
                          type="button"
                          className="btn btn-cyan btn-sm"
                          style={{ flex: 1 }}
                          disabled={ocupado}
                          onClick={() => onStartLab?.(lab.id, false)}
                        >
                          <Play size={14} />
                          {iniciandoEste ? "Iniciando..." : "Iniciar Lab"}
                        </button>
                        <button
                          type="button"
                          className="btn btn-sec btn-sm"
                          onClick={() => onSelectLab(lab.id)}
                        >
                          {done ? (
                            <>
                              <RotateCcw size={13} /> Revisar
                            </>
                          ) : (
                            "Detalhes"
                          )}
                        </button>
                      </>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
