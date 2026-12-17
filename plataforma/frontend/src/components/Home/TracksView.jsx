import React from "react";
import { Award, Flag, Play, RotateCcw, Users, CheckCircle2 } from "lucide-react";

export default function TracksView({
  usuarioAtivo,
  trilhas,
  labs,
  bancoStatus,
  onSelectLab,
  onGoUsers,
}) {
  const concluidos = new Set(usuarioAtivo?.labs_concluidos || []);
  const flagsPorLab = usuarioAtivo?.flags_capturadas || {};

  const totalFlagsGlobal = labs.reduce((acc, l) => acc + (l.flags?.length || 0), 0);
  const totalFlagsCapturadas = labs.reduce((acc, l) => {
    const cap = new Set(flagsPorLab[l.id] || []);
    return acc + (l.flags || []).filter((f) => cap.has(f.id)).length;
  }, 0);

  return (
    <section>
      <div className="hero">
        <div>
          <h1>
            {usuarioAtivo
              ? `Olá, ${usuarioAtivo.nome}!`
              : "Bem-vindo à Amanhecer Labs"}
          </h1>
          <p>
            Escolha um laboratório abaixo para acessar o roteiro, comandos Docker, dicas, gabarito e
            validação de flags.
          </p>
          <div className="row" style={{ marginTop: 14 }}>
            <span className={`badge ${bancoStatus?.conectado_mongodb ? "ok" : "warn"}`}>
              {bancoStatus?.conectado_mongodb ? "MongoDB conectado" : "Modo Local (JSON)"}
            </span>
            <button className="btn btn-sec btn-sm" onClick={onGoUsers}>
              <Users size={14} />
              Ver Ranking / Perfis
            </button>
          </div>
        </div>

        <div className="stats-row">
          <div className="stat-pill">
            <b>{usuarioAtivo?.pontos || 0}</b>
            <small>Pontos</small>
          </div>
          <div className="stat-pill">
            <b>
              {totalFlagsCapturadas}/{totalFlagsGlobal}
            </b>
            <small>Flags</small>
          </div>
          <div className="stat-pill">
            <b>
              {concluidos.size}/{labs.length}
            </b>
            <small>Labs OK</small>
          </div>
        </div>
      </div>

      {trilhas.map((trilha) => {
        const labsTrilha = labs.filter((l) => l.trilha_id === trilha.id);
        const feitos = labsTrilha.filter((l) => concluidos.has(l.id)).length;
        const pct = labsTrilha.length ? Math.round((feitos / labsTrilha.length) * 100) : 0;

        return (
          <div className="track-card" key={trilha.id}>
            <div className="track-header">
              <div>
                <h2 style={{ margin: "0 0 4px" }}>{trilha.titulo}</h2>
                <p style={{ margin: 0, fontSize: "0.88rem", color: "var(--muted)" }}>
                  {trilha.descricao}
                </p>
              </div>
              <div className="row">
                <span className="badge neon">{trilha.nivel}</span>
                <span className={`badge ${pct === 100 ? "ok" : "accent"}`}>
                  {feitos}/{labsTrilha.length} concluído(s)
                </span>
              </div>
            </div>

            <div className="progress-bar">
              <div className="progress-fill" style={{ width: `${pct}%` }} />
            </div>

            <div className="lab-grid">
              {labsTrilha.map((lab) => {
                const done = concluidos.has(lab.id);
                const totalF = (lab.flags || []).length;
                const capSet = new Set(flagsPorLab[lab.id] || []);
                const capF = (lab.flags || []).filter((f) => capSet.has(f.id)).length;

                return (
                  <div className="lab-tile" key={lab.id}>
                    <div>
                      <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}>
                        <span className={`badge ${done ? "ok" : "neon"}`}>
                          {done ? (
                            <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                              <CheckCircle2 size={11} /> Concluído
                            </span>
                          ) : (
                            lab.codigo || lab.modo
                          )}
                        </span>
                        {totalF > 0 ? (
                          <span className="badge accent">
                            <Flag size={11} style={{ verticalAlign: "middle", marginRight: 3 }} />
                            {capF}/{totalF} • {lab.pontos} pts
                          </span>
                        ) : (
                          <span className="badge">
                            <Award size={11} style={{ verticalAlign: "middle", marginRight: 3 }} />
                            {lab.modo}
                          </span>
                        )}
                      </div>
                      <h4>{lab.titulo}</h4>
                      <p>{lab.resumo}</p>
                    </div>
                    <button
                      className={`btn ${done ? "btn-sec" : ""} btn-sm`}
                      onClick={() => onSelectLab(lab.id)}
                    >
                      {done ? <RotateCcw size={14} /> : <Play size={14} />}
                      {done ? "Revisar Lab" : "Abrir Lab"}
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        );
      })}
    </section>
  );
}
