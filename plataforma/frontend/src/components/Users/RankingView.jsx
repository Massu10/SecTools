import React, { useState } from "react";
import {
  PxCrown,
  PxMedal,
  PxFlag,
  PxAward,
  PxRefresh,
  PxCloud,
  PxDrive,
} from "../Common/PixelUiIcons";
import { RetroPixelIcon } from "../Common/RetroIcons";

function contarLabs(u) {
  if (!u) return 0;
  if (typeof u.labs_count === "number") return u.labs_count;
  return Array.isArray(u.labs_concluidos) ? u.labs_concluidos.length : 0;
}

function ehMesmoUsuario(u, ativo) {
  if (!u || !ativo) return false;
  if (u.id && ativo.id && u.id === ativo.id) return true;
  return String(u.apelido || "").toLowerCase() === String(ativo.apelido || "").toLowerCase();
}

function PodiumSlot({ place, user, isCurrentUser, totalLabs }) {
  const config = {
    1: { label: "1º", cls: "podium-first", icon: <PxCrown size={26} />, tag: "Líder" },
    2: { label: "2º", cls: "podium-second", icon: <PxMedal size={24} />, tag: "Prata" },
    3: { label: "3º", cls: "podium-third", icon: <PxAward size={24} />, tag: "Bronze" },
  }[place];

  return (
    <div className={`podium-col ${config.cls}`}>
      <div className={`podium-player ${user ? "" : "empty"} ${isCurrentUser ? "is-me" : ""}`}>
        <div className="podium-icon">{config.icon}</div>
        {user ? (
          <>
            <strong className="podium-name">@{user.apelido}</strong>
            <div className="podium-meta">
              <span className="badge neon">{user.nivel || "Iniciante"}</span>
              {isCurrentUser && <span className="badge ok">Você</span>}
            </div>
            <div className="podium-score">{user.pontos || 0} PTS</div>
            <small className="podium-labs">
              {contarLabs(user)}/{totalLabs} labs
            </small>
          </>
        ) : (
          <>
            <strong className="podium-name" style={{ color: "var(--muted)" }}>
              Vaga aberta
            </strong>
            <span className="podium-handle">Capture flags para subir</span>
            <div className="podium-score" style={{ opacity: 0.4 }}>
              — PTS
            </div>
          </>
        )}
      </div>

      <div className="podium-pedestal">
        <span className="podium-rank">{config.label}</span>
        <small>{config.tag}</small>
      </div>
    </div>
  );
}

export default function RankingView({ usuarios, usuarioAtivo, totalLabs, rankingMeta, onRefresh }) {
  const [atualizando, setAtualizando] = useState(false);
  const [syncMsg, setSyncMsg] = useState("");

  const top10 = usuarios.slice(0, 10);
  const first = usuarios[0] || null;
  const second = usuarios[1] || null;
  const third = usuarios[2] || null;

  const onlineAtivo = rankingMeta?.fonte === "google_sheets";
  const onlineConfigurado = Boolean(rankingMeta?.ranking_online?.habilitado);

  const minhaPosicao = usuarioAtivo
    ? usuarios.findIndex((u) => ehMesmoUsuario(u, usuarioAtivo)) + 1
    : 0;

  async function handleRefresh() {
    setAtualizando(true);
    setSyncMsg("");
    try {
      const res = await onRefresh?.();
      if (res?.fonte === "google_sheets") {
        setSyncMsg("Ranking atualizado diretamente da planilha no Google Drive!");
      } else {
        setSyncMsg("Ranking local atualizado (configure RANKING_ONLINE_URL no .env para puxar do Google Drive).");
      }
    } catch (err) {
      setSyncMsg(err.message);
    } finally {
      setAtualizando(false);
    }
  }

  return (
    <section>
      <div className="card ranking-hero">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}>
          <div>
            <h1 style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
              <RetroPixelIcon name="trophy" size={28} />
              Ranking — Hall da Fama
            </h1>
            <p style={{ color: "var(--muted)", margin: 0 }}>
              Os 3 maiores pontuadores sobem ao pódio da Amanhecer Labs. Apenas o nickname público é
              exibido no ranking.
            </p>
            <div className="row" style={{ marginTop: 12 }}>
              <span
                className={`badge ${onlineAtivo ? "ok" : "warn"}`}
                style={{ display: "inline-flex", alignItems: "center", gap: 5 }}
              >
                {onlineAtivo ? <PxCloud size={13} /> : <PxDrive size={13} />}
                {onlineAtivo
                  ? "Online (Google Sheets)"
                  : onlineConfigurado
                    ? "Planilha offline — usando local"
                    : "Modo Local (Google Sheets não configurado)"}
              </span>
              <button
                type="button"
                className="btn btn-purple btn-sm"
                onClick={handleRefresh}
                disabled={atualizando}
              >
                <PxRefresh size={14} />
                {atualizando ? "Atualizando..." : "Atualizar Ranking"}
              </button>
            </div>
          </div>

          {minhaPosicao > 0 && (
            <div className="stat-pill">
              <b>#{minhaPosicao}</b>
              <small>Sua posição</small>
            </div>
          )}
        </div>

        {syncMsg && (
          <div className="alert info" style={{ marginTop: 12, marginBottom: 0 }}>
            {syncMsg}
          </div>
        )}

        {/* Pódio visual: 2º - 1º - 3º */}
        <div className="podium-stage">
          <PodiumSlot
            place={2}
            user={second}
            isCurrentUser={ehMesmoUsuario(second, usuarioAtivo)}
            totalLabs={totalLabs}
          />
          <PodiumSlot
            place={1}
            user={first}
            isCurrentUser={ehMesmoUsuario(first, usuarioAtivo)}
            totalLabs={totalLabs}
          />
          <PodiumSlot
            place={3}
            user={third}
            isCurrentUser={ehMesmoUsuario(third, usuarioAtivo)}
            totalLabs={totalLabs}
          />
        </div>
      </div>

      <div className="card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 12 }}>
          <h3 style={{ margin: 0, display: "flex", alignItems: "center", gap: 8 }}>
            <PxFlag size={17} />
            Top 10 Jogadores
          </h3>
          <span className="badge accent">
            Exibindo {top10.length} de {usuarios.length} jogador(es)
          </span>
        </div>

        <table>
          <thead>
            <tr>
              <th style={{ width: 70 }}>Pos.</th>
              <th>Nickname</th>
              <th>Nível</th>
              <th>Flags</th>
              <th>Labs</th>
              <th style={{ textAlign: "right" }}>Pontuação</th>
            </tr>
          </thead>
          <tbody>
            {top10.length === 0 ? (
              <tr>
                <td colSpan={6} style={{ color: "var(--muted)", textAlign: "center", padding: 24 }}>
                  Nenhum jogador pontuou ainda.
                </td>
              </tr>
            ) : (
              top10.map((u, idx) => {
                const pos = idx + 1;
                const isMe = ehMesmoUsuario(u, usuarioAtivo);
                const totalFlags =
                  typeof u.total_flags === "number"
                    ? u.total_flags
                    : Object.values(u.flags_capturadas || {}).reduce(
                        (acc, arr) => acc + (Array.isArray(arr) ? arr.length : 0),
                        0
                      );
                const rankCls =
                  pos === 1 ? "rank-gold" : pos === 2 ? "rank-cyan" : pos === 3 ? "rank-magenta" : "";

                return (
                  <tr key={u.id || u.apelido} className={isMe ? "ranking-row-me" : ""}>
                    <td>
                      <span className={`rank-pill ${rankCls}`}>#{pos}</span>
                    </td>
                    <td>
                      <strong>@{u.apelido}</strong>
                      {isMe && (
                        <span className="badge ok" style={{ marginLeft: 8 }}>
                          Você
                        </span>
                      )}
                    </td>
                    <td>
                      <span className="badge neon">{u.nivel || "Iniciante"}</span>
                    </td>
                    <td>{totalFlags}</td>
                    <td>
                      {contarLabs(u)}/{totalLabs}
                    </td>
                    <td style={{ textAlign: "right" }}>
                      <strong className="ranking-pts">{u.pontos || 0} pts</strong>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
