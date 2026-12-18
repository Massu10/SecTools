import React from "react";
import {
  PxPlay,
  PxSquare,
  PxRotateCcw,
  PxCheckCircle,
  PxChevronDown,
  PxChevronRight,
  PxSwap,
} from "../Common/PixelUiIcons";
import DifficultySkulls from "../Common/DifficultySkulls";
import {
  RetroDivisionIcon,
  RetroTrackIcon,
  RetroLockIcon,
  RetroCrownIcon,
  RetroCheckpointFlag,
  RetroLabStatusLed,
  RetroPixelIcon,
} from "../Common/RetroIcons";
import { getDivisionMeta } from "../../utils/divisions";

export default function TrackCard({
  trilha,
  todosLabsTrilha,
  labsVisiveis,
  info,
  isOpen,
  concluidos,
  favoritosSet,
  notasDebriefing = {},
  flagsPorLab,
  labAtivo,
  labAcaoId,
  onToggle,
  onSelectLab,
  onStartLab,
  onStopActiveLab,
  onToggleFavorito,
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
              <PxChevronDown size={16} />
            ) : (
              <PxChevronRight size={16} />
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
              const isFav = Boolean(favoritosSet?.has(lab.id));
              const notaRank = notasDebriefing?.[lab.id] || "";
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
                          <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
                            <RetroLabStatusLed online={true} loading={parandoAgora} size={12} />
                            Rodando
                          </span>
                        ) : iniciandoEste ? (
                          <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                            <RetroLabStatusLed online={false} loading={true} size={13} />
                            Subindo...
                          </span>
                        ) : done ? (
                          <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                            <PxCheckCircle size={12} /> Concluído
                          </span>
                        ) : (
                          lab.codigo || lab.modo
                        )}
                      </span>
                      <div className="row" style={{ gap: 6 }}>
                        <span className={`badge ${totalF > 0 && capF === totalF ? "ok" : "reward"}`}>
                          <RetroCheckpointFlag
                            captured={totalF > 0 && capF === totalF}
                            size={14}
                          />
                          {capF}/{totalF} • {lab.pontos} pts
                        </span>
                        <button
                          type="button"
                          className={`fav-btn ${isFav ? "is-fav" : ""}`}
                          onClick={(e) => {
                            e.stopPropagation();
                            onToggleFavorito?.(lab.id);
                          }}
                          title={isFav ? "Remover dos favoritos" : "Favoritar este lab"}
                          aria-label={isFav ? "Remover dos favoritos" : "Favoritar este lab"}
                          aria-pressed={isFav}
                        >
                          {isFav ? "★" : "☆"}
                        </button>
                      </div>
                    </div>

                    <div className="row" style={{ gap: 6, marginBottom: 6 }}>
                      <DifficultySkulls trilhaId={lab.trilha_id} modo={lab.modo} size={15} />
                      {lab.is_boss && (
                        <span className="badge boss" style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                          <RetroCrownIcon size={13} /> BOSS
                        </span>
                      )}
                      {(lab.como_rodar?.multi_container || (lab.como_rodar?.containers || []).length > 1) && (
                        <span className="badge range-badge">
                          RANGE {(lab.como_rodar?.containers || []).length} NÓS
                        </span>
                      )}
                      {notaRank && (
                        <span
                          className={`badge debrief-rank-pill rank-${String(notaRank).toLowerCase()}`}
                          title={`Nota de Mission Debriefing: Rank ${notaRank}`}
                        >
                          Rank {notaRank}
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
                          <PxPlay size={15} />
                          Abrir (Online)
                        </button>
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          disabled={ocupado}
                          onClick={() => onStopActiveLab?.()}
                          title="Parar este laboratório"
                        >
                          {parandoAgora ? (
                            <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
                          ) : (
                            <PxSquare size={14} />
                          )}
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
                          {iniciandoEste ? (
                            <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
                          ) : (
                            <PxSwap size={15} />
                          )}
                          {iniciandoEste ? "Trocando..." : "Trocar e Iniciar"}
                        </button>
                        <button
                          type="button"
                          className="btn btn-sec btn-sm"
                          onClick={() => onSelectLab(lab.id)}
                        >
                          {done ? <PxRotateCcw size={14} /> : "Abrir"}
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
                          {iniciandoEste ? (
                            <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
                          ) : (
                            <PxPlay size={15} />
                          )}
                          {iniciandoEste ? "Subindo..." : "Iniciar Lab"}
                        </button>
                        <button
                          type="button"
                          className="btn btn-sec btn-sm"
                          onClick={() => onSelectLab(lab.id)}
                        >
                          {done ? (
                            <>
                              <PxRotateCcw size={14} /> Revisar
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
