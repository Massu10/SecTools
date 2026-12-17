import React, { useState } from "react";
import {
  Flag,
  Play,
  Square,
  RotateCcw,
  Trophy,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  ChevronsUpDown,
  Crosshair,
  Shield,
  ArrowRightLeft,
  Lock,
} from "lucide-react";
import DifficultySkulls from "../Common/DifficultySkulls";
import { calcularProgressoTrilhas } from "../../utils/progression";

const STORAGE_KEY = "amanhecer_trilhas_abertas";
const TEAM_STORAGE_KEY = "amanhecer_equipe_filtro";

function carregarAbertas() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

function carregarEquipe() {
  try {
    const raw = localStorage.getItem(TEAM_STORAGE_KEY);
    return raw === "blue" ? "blue" : "red";
  } catch {
    return "red";
  }
}

export default function TracksView({
  usuarioAtivo,
  trilhas,
  labs,
  labAtivo,
  labAcaoId,
  labErro,
  bancoStatus,
  onSelectLab,
  onStartLab,
  onStopActiveLab,
  onGoUsers,
}) {
  const [abertas, setAbertas] = useState(carregarAbertas);
  const [equipeFiltro, setEquipeFiltro] = useState(carregarEquipe);

  const concluidos = new Set(usuarioAtivo?.labs_concluidos || []);
  const flagsPorLab = usuarioAtivo?.flags_capturadas || {};

  const totalFlagsGlobal = labs.reduce((acc, l) => acc + (l.flags?.length || 0), 0);
  const totalFlagsCapturadas = labs.reduce((acc, l) => {
    const cap = new Set(flagsPorLab[l.id] || []);
    return acc + (l.flags || []).filter((f) => cap.has(f.id)).length;
  }, 0);

  const trilhasRed = trilhas.filter((t) => (t.equipe || "red") === "red");
  const trilhasBlue = trilhas.filter((t) => t.equipe === "blue");
  const labsRed = labs.filter((l) => (l.equipe || "red") === "red");
  const labsBlue = labs.filter((l) => l.equipe === "blue");
  const feitosRed = labsRed.filter((l) => concluidos.has(l.id)).length;
  const feitosBlue = labsBlue.filter((l) => concluidos.has(l.id)).length;

  const trilhasVisiveis = equipeFiltro === "blue" ? trilhasBlue : trilhasRed;
  const progressoTrilhas = calcularProgressoTrilhas(trilhas, labs, concluidos);
  const trilhasDesbloqueadasVisiveis = trilhasVisiveis.filter(
    (t) => progressoTrilhas[t.id]?.desbloqueada !== false
  );
  const qtdDesbloqueadas = trilhasDesbloqueadasVisiveis.length;
  const qtdBloqueadas = trilhasVisiveis.length - qtdDesbloqueadas;

  function selecionarEquipe(valor) {
    setEquipeFiltro(valor);
    localStorage.setItem(TEAM_STORAGE_KEY, valor);
  }

  function toggleTrilha(trilhaId) {
    if (progressoTrilhas[trilhaId]?.desbloqueada === false) return;
    setAbertas((prev) => {
      const next = { ...prev, [trilhaId]: !prev[trilhaId] };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      return next;
    });
  }

  const todasAbertas =
    trilhasDesbloqueadasVisiveis.length > 0 &&
    trilhasDesbloqueadasVisiveis.every((t) => Boolean(abertas[t.id]));

  function toggleTodas() {
    const novoEstado = !todasAbertas;
    setAbertas((prev) => {
      const next = { ...prev };
      trilhasDesbloqueadasVisiveis.forEach((t) => {
        next[t.id] = novoEstado;
      });
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      return next;
    });
  }

  function renderTrilhaCard(trilha) {
    const equipe = trilha.equipe === "blue" ? "blue" : "red";
    const labsTrilha = labs.filter((l) => l.trilha_id === trilha.id);
    const info = progressoTrilhas[trilha.id] || {
      desbloqueada: true,
      concluida: false,
      feitos: 0,
      total: labsTrilha.length,
      pct: 0,
    };
    const { desbloqueada, feitos, pct } = info;
    const isOpen = desbloqueada && Boolean(abertas[trilha.id]);

    return (
      <div
        className={`track-card team-${equipe} ${
          !desbloqueada ? "is-locked" : isOpen ? "is-open" : "is-collapsed"
        }`}
        key={trilha.id}
      >
        <button
          type="button"
          className="track-toggle-header"
          onClick={() => toggleTrilha(trilha.id)}
          aria-expanded={isOpen}
          disabled={!desbloqueada}
        >
          <div className="track-toggle-left">
            <span className={`track-chevron ${!desbloqueada ? "is-locked" : ""}`}>
              {!desbloqueada ? (
                <Lock size={16} />
              ) : isOpen ? (
                <ChevronDown size={18} />
              ) : (
                <ChevronRight size={18} />
              )}
            </span>
            <div>
              <div className="row" style={{ gap: 8, marginBottom: 6 }}>
                <span className={`badge ${equipe === "blue" ? "team-blue" : "team-red"}`}>
                  {equipe === "blue" ? (
                    <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                      <Shield size={11} /> BLUE TEAM
                    </span>
                  ) : (
                    <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                      <Crosshair size={11} /> RED TEAM
                    </span>
                  )}
                </span>
                <span style={{ fontSize: "0.75rem", color: "var(--muted)" }}>{trilha.nivel}</span>
              </div>
              <h2 style={{ margin: "0 0 6px" }}>{trilha.titulo}</h2>
              <p style={{ margin: 0, fontSize: "0.88rem", color: "var(--muted)" }}>
                {trilha.descricao}
              </p>
              {!desbloqueada && info.requisitoTitulo && (
                <div className="track-lock-note">
                  <Lock size={13} />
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
              <span className="badge locked-badge">
                <Lock size={11} style={{ marginRight: 4, verticalAlign: "middle" }} />
                Bloqueada
              </span>
            ) : (
              <span className={`badge ${pct === 100 ? "ok" : "accent"}`}>
                {feitos}/{labsTrilha.length} concluído(s)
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
              {labsTrilha.map((lab) => {
                const done = concluidos.has(lab.id);
                const rodando = labAtivo?.lab_id === lab.id;
                const outroRodando = Boolean(labAtivo?.lab_id && labAtivo.lab_id !== lab.id);
                const ocupado = Boolean(labAcaoId);
                const iniciandoEste = labAcaoId === lab.id;
                const parandoAgora = labAcaoId === "__parar__";
                const totalF = (lab.flags || []).length;
                const capSet = new Set(flagsPorLab[lab.id] || []);
                const capF = (lab.flags || []).filter((f) => capSet.has(f.id)).length;

                return (
                  <div className="lab-tile" key={lab.id}>
                    <div>
                      <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}>
                        <span
                          className={`badge ${
                            rodando || done ? "ok" : equipe === "blue" ? "team-blue" : "team-red"
                          }`}
                        >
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

  return (
    <section>
      <div className="hero">
        <div>
          <h1>
            {usuarioAtivo
              ? `Olá, @${usuarioAtivo.apelido}!`
              : "Bem-vindo à Amanhecer Labs"}
          </h1>
          <p>
            Escolha entre as divisões <strong>Red Team (Offensive)</strong> e{" "}
            <strong>Blue Team (Defensive)</strong>, inicie o ambiente com 1 clique e valide suas
            flags.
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

      {/* Banner do lab atualmente em execução (controle 1-clique) */}
      {labAtivo?.lab_id && (
        <div className="active-lab-banner">
          <div className="row" style={{ gap: 10 }}>
            <span className="status-dot online" />
            <div>
              <strong style={{ display: "block", fontSize: "0.92rem" }}>
                Lab Online: {labAtivo.titulo || labAtivo.lab_id}
              </strong>
              <small style={{ color: "var(--muted)" }}>
                Apenas 1 laboratório roda por vez. Você pode abrir o lab ativo ou encerrar em 1 clique.
              </small>
            </div>
          </div>
          <div className="row">
            <button
              type="button"
              className="btn btn-cyan btn-sm"
              onClick={() => onSelectLab(labAtivo.lab_id)}
            >
              <Play size={14} />
              Ir para o Lab
            </button>
            <button
              type="button"
              className="btn btn-danger btn-sm"
              disabled={Boolean(labAcaoId)}
              onClick={() => onStopActiveLab?.()}
            >
              <Square size={14} />
              {labAcaoId === "__parar__" ? "Parando..." : "Parar Lab"}
            </button>
          </div>
        </div>
      )}

      {labErro && <div className="alert error">{labErro}</div>}

      {/* Seletor de Divisão: Red Team (Offensive) | Blue Team (Defensive) */}
      <div className="team-switcher" role="tablist" aria-label="Divisão Red Team e Blue Team">
        <button
          type="button"
          role="tab"
          aria-selected={equipeFiltro === "red"}
          className={`team-tab red ${equipeFiltro === "red" ? "active" : ""}`}
          onClick={() => selecionarEquipe("red")}
        >
          <div className="team-tab-top">
            <span className="team-tab-icon">
              <Crosshair size={18} />
            </span>
            <div>
              <strong className="team-tab-title">Red Team · Offensive</strong>
              <small className="team-tab-sub">Recon, Kali, AppSec, Metodologia &amp; Caixa-Preta</small>
            </div>
          </div>
          <div className="team-tab-meta">
            <span>{trilhasRed.length} trilhas</span>
            <span>
              {feitosRed}/{labsRed.length} labs
            </span>
          </div>
        </button>

        <button
          type="button"
          role="tab"
          aria-selected={equipeFiltro === "blue"}
          className={`team-tab blue ${equipeFiltro === "blue" ? "active" : ""}`}
          onClick={() => selecionarEquipe("blue")}
        >
          <div className="team-tab-top">
            <span className="team-tab-icon">
              <Shield size={18} />
            </span>
            <div>
              <strong className="team-tab-title">Blue Team · Defensive</strong>
              <small className="team-tab-sub">Logs, E-mail, Pacotes, Forense, Automação &amp; SOC</small>
            </div>
          </div>
          <div className="team-tab-meta">
            <span>{trilhasBlue.length} trilhas</span>
            <span>
              {feitosBlue}/{labsBlue.length} labs
            </span>
          </div>
        </button>
      </div>

      <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
        <span style={{ fontSize: "0.84rem", color: "var(--muted)" }}>
          <strong>{qtdDesbloqueadas}</strong> desbloqueada(s) • <strong>{qtdBloqueadas}</strong>{" "}
          bloqueada(s). Conclua uma trilha completa para liberar a próxima.
        </span>
        <button type="button" className="btn btn-sec btn-sm" onClick={toggleTodas}>
          <ChevronsUpDown size={14} />
          {todasAbertas ? "Recolher abertas" : "Expandir liberadas"}
        </button>
      </div>

      {equipeFiltro === "red" && trilhasRed.length > 0 && (
        <div className="team-section">
          <div className="team-section-header red">
            <div className="row" style={{ gap: 10 }}>
              <Crosshair size={18} />
              <div>
                <h3>Red Team — Offensive Security</h3>
                <small>
                  Segurança ofensiva ética: reconhecimento, enumeração, arsenal Kali, AppSec e
                  operações caixa-preta.
                </small>
              </div>
            </div>
            <span className="badge team-red">
              {trilhasRed.length} trilhas • {feitosRed}/{labsRed.length} labs
            </span>
          </div>
          {trilhasRed.map(renderTrilhaCard)}
        </div>
      )}

      {equipeFiltro === "blue" && trilhasBlue.length > 0 && (
        <div className="team-section">
          <div className="team-section-header blue">
            <div className="row" style={{ gap: 10 }}>
              <Shield size={18} />
              <div>
                <h3>Blue Team — Defensive Security</h3>
                <small>
                  Segurança defensiva: análise de e-mails, monitoramento de rede, forense web/Linux,
                  scripts de automação e SOC/DFIR.
                </small>
              </div>
            </div>
            <span className="badge team-blue">
              {trilhasBlue.length} trilhas • {feitosBlue}/{labsBlue.length} labs
            </span>
          </div>
          {trilhasBlue.map(renderTrilhaCard)}
        </div>
      )}
    </section>
  );
}
