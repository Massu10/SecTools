import React, { useState } from "react";
import {
  Flag,
  Play,
  RotateCcw,
  Trophy,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  ChevronsUpDown,
} from "lucide-react";
import DifficultySkulls from "../Common/DifficultySkulls";

const STORAGE_KEY = "amanhecer_trilhas_abertas";

function carregarAbertas() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

export default function TracksView({
  usuarioAtivo,
  trilhas,
  labs,
  labAtivo,
  bancoStatus,
  onSelectLab,
  onGoUsers,
}) {
  const [abertas, setAbertas] = useState(carregarAbertas);

  const concluidos = new Set(usuarioAtivo?.labs_concluidos || []);
  const flagsPorLab = usuarioAtivo?.flags_capturadas || {};

  const totalFlagsGlobal = labs.reduce((acc, l) => acc + (l.flags?.length || 0), 0);
  const totalFlagsCapturadas = labs.reduce((acc, l) => {
    const cap = new Set(flagsPorLab[l.id] || []);
    return acc + (l.flags || []).filter((f) => cap.has(f.id)).length;
  }, 0);

  function toggleTrilha(trilhaId) {
    setAbertas((prev) => {
      const next = { ...prev, [trilhaId]: !prev[trilhaId] };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      return next;
    });
  }

  const todasAbertas = trilhas.length > 0 && trilhas.every((t) => Boolean(abertas[t.id]));

  function toggleTodas() {
    const novoEstado = !todasAbertas;
    const next = {};
    trilhas.forEach((t) => {
      next[t.id] = novoEstado;
    });
    setAbertas(next);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  }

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
            Escolha uma trilha abaixo para expandir os laboratórios, iniciar os containers com 1 clique
            e validar suas flags.
          </p>
          <div className="row" style={{ marginTop: 14 }}>
            <span className="badge neon">
              Nível: {usuarioAtivo?.nivel || "Iniciante"}
            </span>
            <span className={`badge ${bancoStatus?.conectado_mongodb ? "ok" : "warn"}`}>
              {bancoStatus?.conectado_mongodb ? "MongoDB conectado" : "Modo Local (JSON)"}
            </span>
            <button className="btn btn-sec btn-sm" onClick={onGoUsers}>
              <Trophy size={14} />
              Ver Ranking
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

      <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
        <span style={{ fontSize: "0.84rem", color: "var(--muted)" }}>
          Clique em qualquer trilha para expandir ou ocultar os laboratórios.
        </span>
        <button type="button" className="btn btn-sec btn-sm" onClick={toggleTodas}>
          <ChevronsUpDown size={14} />
          {todasAbertas ? "Recolher todas" : "Expandir todas"}
        </button>
      </div>

      {trilhas.map((trilha) => {
        const labsTrilha = labs.filter((l) => l.trilha_id === trilha.id);
        const feitos = labsTrilha.filter((l) => concluidos.has(l.id)).length;
        const pct = labsTrilha.length ? Math.round((feitos / labsTrilha.length) * 100) : 0;
        const isOpen = Boolean(abertas[trilha.id]);

        return (
          <div className={`track-card ${isOpen ? "is-open" : "is-collapsed"}`} key={trilha.id}>
            <button
              type="button"
              className="track-toggle-header"
              onClick={() => toggleTrilha(trilha.id)}
              aria-expanded={isOpen}
            >
              <div className="track-toggle-left">
                <span className="track-chevron">
                  {isOpen ? <ChevronDown size={18} /> : <ChevronRight size={18} />}
                </span>
                <div>
                  <h2 style={{ margin: "0 0 6px" }}>{trilha.titulo}</h2>
                  <p style={{ margin: 0, fontSize: "0.88rem", color: "var(--muted)" }}>
                    {trilha.descricao}
                  </p>
                </div>
              </div>

              <div className="row" style={{ flexShrink: 0 }}>
                <DifficultySkulls trilhaId={trilha.id} nivel={trilha.nivel} size={18} />
                <span className={`badge ${pct === 100 ? "ok" : "accent"}`}>
                  {feitos}/{labsTrilha.length} concluído(s)
                </span>
              </div>
            </button>

            {isOpen && (
              <div className="track-body">
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${pct}%` }} />
                </div>

                <div className="lab-grid">
                  {labsTrilha.map((lab) => {
                    const done = concluidos.has(lab.id);
                    const rodando = labAtivo?.lab_id === lab.id;
                    const totalF = (lab.flags || []).length;
                    const capSet = new Set(flagsPorLab[lab.id] || []);
                    const capF = (lab.flags || []).filter((f) => capSet.has(f.id)).length;

                    return (
                      <div className="lab-tile" key={lab.id}>
                        <div>
                          <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}>
                            <span className={`badge ${rodando || done ? "ok" : "neon"}`}>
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
                          <div style={{ marginBottom: 6 }}>
                            <DifficultySkulls trilhaId={lab.trilha_id} modo={lab.modo} size={15} />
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
            )}
          </div>
        );
      })}
    </section>
  );
}
