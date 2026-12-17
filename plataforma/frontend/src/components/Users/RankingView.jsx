import React from "react";
import { Crown, Medal, Trophy, Flag, Award } from "lucide-react";

function PodiumSlot({ place, user, isCurrentUser, totalLabs }) {
  const config = {
    1: {
      label: "1º",
      cls: "podium-first",
      icon: <Crown size={26} />,
      tag: "Líder",
    },
    2: {
      label: "2º",
      cls: "podium-second",
      icon: <Medal size={22} />,
      tag: "Prata",
    },
    3: {
      label: "3º",
      cls: "podium-third",
      icon: <Award size={22} />,
      tag: "Bronze",
    },
  }[place];

  return (
    <div className={`podium-col ${config.cls}`}>
      <div className={`podium-player ${user ? "" : "empty"} ${isCurrentUser ? "is-me" : ""}`}>
        <div className="podium-icon">{config.icon}</div>
        {user ? (
          <>
            <strong className="podium-name">{user.nome}</strong>
            <span className="podium-handle">@{user.apelido}</span>
            <div className="podium-meta">
              <span className="badge neon">{user.nivel}</span>
              {isCurrentUser && <span className="badge ok">Você</span>}
            </div>
            <div className="podium-score">{user.pontos || 0} PTS</div>
            <small className="podium-labs">
              {(user.labs_concluidos || []).length}/{totalLabs} labs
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

export default function RankingView({ usuarios, usuarioAtivo, totalLabs }) {
  const top10 = usuarios.slice(0, 10);
  const first = usuarios[0] || null;
  const second = usuarios[1] || null;
  const third = usuarios[2] || null;

  const minhaPosicao = usuarioAtivo
    ? usuarios.findIndex((u) => u.id === usuarioAtivo.id) + 1
    : 0;

  return (
    <section>
      <div className="card ranking-hero">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}>
          <div>
            <h1 style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
              <Trophy size={22} color="#fbbf24" />
              Ranking — Hall da Fama
            </h1>
            <p style={{ color: "var(--muted)", margin: 0 }}>
              Os 3 maiores pontuadores sobem ao pódio da Amanhecer Labs. Complete labs e capture flags
              para escalar o Top 10!
            </p>
          </div>
          {minhaPosicao > 0 && (
            <div className="stat-pill">
              <b>#{minhaPosicao}</b>
              <small>Sua posição</small>
            </div>
          )}
        </div>

        {/* Pódio visual: 2º - 1º - 3º */}
        <div className="podium-stage">
          <PodiumSlot
            place={2}
            user={second}
            isCurrentUser={Boolean(second && usuarioAtivo?.id === second.id)}
            totalLabs={totalLabs}
          />
          <PodiumSlot
            place={1}
            user={first}
            isCurrentUser={Boolean(first && usuarioAtivo?.id === first.id)}
            totalLabs={totalLabs}
          />
          <PodiumSlot
            place={3}
            user={third}
            isCurrentUser={Boolean(third && usuarioAtivo?.id === third.id)}
            totalLabs={totalLabs}
          />
        </div>
      </div>

      <div className="card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 12 }}>
          <h3 style={{ margin: 0, display: "flex", alignItems: "center", gap: 8 }}>
            <Flag size={16} />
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
              <th>Jogador</th>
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
                const isMe = usuarioAtivo?.id === u.id;
                const totalFlags = Object.values(u.flags_capturadas || {}).reduce(
                  (acc, arr) => acc + (Array.isArray(arr) ? arr.length : 0),
                  0
                );
                const rankCls =
                  pos === 1 ? "rank-gold" : pos === 2 ? "rank-cyan" : pos === 3 ? "rank-magenta" : "";

                return (
                  <tr key={u.id} className={isMe ? "ranking-row-me" : ""}>
                    <td>
                      <span className={`rank-pill ${rankCls}`}>#{pos}</span>
                    </td>
                    <td>
                      <strong>{u.nome}</strong>{" "}
                      <span style={{ color: "var(--muted)" }}>@{u.apelido}</span>
                      {isMe && (
                        <span className="badge ok" style={{ marginLeft: 8 }}>
                          Você
                        </span>
                      )}
                    </td>
                    <td>
                      <span className="badge neon">{u.nivel}</span>
                    </td>
                    <td>{totalFlags}</td>
                    <td>
                      {(u.labs_concluidos || []).length}/{totalLabs}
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
