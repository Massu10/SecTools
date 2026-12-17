import React from "react";
import { Award, Play, RotateCcw, Users } from "lucide-react";

export default function TracksView({
  usuarioAtivo,
  trilhas,
  labs,
  bancoStatus,
  onSelectLab,
  onGoUsers,
}) {
  const concluidos = new Set(usuarioAtivo?.labs_concluidos || []);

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
            Escolha uma trilha abaixo para avançar nos laboratórios isolados e acumular pontos no ranking.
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
              {concluidos.size}/{labs.length}
            </b>
            <small>Concluídos</small>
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
                  {feitos}/{labsTrilha.length} ({pct}%)
                </span>
              </div>
            </div>

            <div className="progress-bar">
              <div className="progress-fill" style={{ width: `${pct}%` }} />
            </div>

            <div className="lab-grid">
              {labsTrilha.map((lab) => {
                const done = concluidos.has(lab.id);
                return (
                  <div className="lab-tile" key={lab.id}>
                    <div>
                      <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}>
                        <span className={`badge ${done ? "ok" : "neon"}`}>
                          {done ? "Concluído" : lab.modo}
                        </span>
                        <span className="badge accent">
                          <Award size={11} style={{ verticalAlign: "middle", marginRight: 3 }} />
                          +{lab.pontos} pts
                        </span>
                      </div>
                      <h4>{lab.titulo}</h4>
                      <p>{lab.resumo}</p>
                    </div>
                    <button
                      className={`btn ${done ? "btn-sec" : ""} btn-sm`}
                      onClick={() => onSelectLab(lab.id)}
                    >
                      {done ? <RotateCcw size={14} /> : <Play size={14} />}
                      {done ? "Revisar Lab" : "Iniciar Lab"}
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
