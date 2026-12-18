import React, { useEffect, useMemo, useState } from "react";
import {
  PxPlay,
  PxSquare,
  PxTrophy,
  PxChevronsUpDown,
  PxSparkles,
  PxCheckCircle,
  PxCompass,
  PxChevronDown,
  PxChevronRight,
} from "../Common/PixelUiIcons";
import {
  RetroDivisionIcon,
  RetroLabStatusLed,
  RetroPixelIcon,
  RetroCrownIcon,
  RetroLockIcon,
} from "../Common/RetroIcons";
import { calcularProgressoTrilhas } from "../../utils/progression";
import { DIVISIONS, DIVISION_IDS, getDivisionMeta } from "../../utils/divisions";
import DivisionSwitcher from "./DivisionSwitcher";
import KaliFilterBar from "./KaliFilterBar";
import TrackCard from "./TrackCard";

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
    return DIVISION_IDS.includes(raw) ? raw : "red";
  } catch {
    return "red";
  }
}

function obterAlvoLab(lab) {
  const host = lab?.como_rodar?.alvo_host;
  if (
    host === "web-labs" ||
    host === "app-interativo" ||
    host === "alvo-rede" ||
    host === "siem-lab" ||
    host === "linux-box" ||
    host === "cloud-api-lab"
  ) {
    return host;
  }
  const containers = lab?.como_rodar?.containers || [];
  if (containers.includes("amanhecer-cloud-api-lab")) return "cloud-api-lab";
  if (containers.includes("amanhecer-siem-lab")) return "siem-lab";
  if (containers.includes("amanhecer-linux-box")) return "linux-box";
  if (containers.includes("amanhecer-app-interativo")) return "app-interativo";
  if (containers.includes("amanhecer-web-labs")) return "web-labs";
  return "alvo-rede";
}

export default function TracksView({
  usuarioAtivo,
  trilhas,
  labs,
  carreiras = [],
  missaoDiaria = null,
  desafioSemanal = null,
  modoLivre = false,
  labAtivo,
  labAcaoId,
  labErro,
  bancoStatus,
  onSelectLab,
  onStartLab,
  onStopActiveLab,
  onGoUsers,
  onToggleModoLivre,
  onToggleFavorito,
}) {
  const [abertas, setAbertas] = useState(carregarAbertas);
  const [equipeFiltro, setEquipeFiltro] = useState(carregarEquipe);
  const [modoVisao, setModoVisao] = useState("divisoes");
  const [carreiraTrilhasAbertas, setCarreiraTrilhasAbertas] = useState({});
  const [buscaTexto, setBuscaTexto] = useState("");
  const [toolFiltro, setToolFiltro] = useState("");
  const [statusFiltro, setStatusFiltro] = useState("todos");
  const [alvoFiltro, setAlvoFiltro] = useState("todos");
  const [frameworkFiltro, setFrameworkFiltro] = useState("todos");
  const [togglingLivre, setTogglingLivre] = useState(false);

  useEffect(() => {
    function handleFocusSearch() {
      setModoVisao("divisoes");
      setTimeout(() => {
        const el = document.getElementById("busca-global-labs");
        if (el) {
          el.focus();
          el.select?.();
        }
      }, 40);
    }
    window.addEventListener("amanhecer:focus-search", handleFocusSearch);
    return () => window.removeEventListener("amanhecer:focus-search", handleFocusSearch);
  }, []);

  const concluidos = useMemo(
    () => new Set(usuarioAtivo?.labs_concluidos || []),
    [usuarioAtivo?.labs_concluidos]
  );
  const favoritosSet = useMemo(
    () => new Set(usuarioAtivo?.favoritos || []),
    [usuarioAtivo?.favoritos]
  );
  const notasDebriefing = usuarioAtivo?.notas_debriefing || {};
  const writeupsMap = usuarioAtivo?.writeups || {};
  const flagsPorLab = usuarioAtivo?.flags_capturadas || {};

  const { totalFlagsGlobal, totalFlagsCapturadas } = useMemo(() => {
    let total = 0;
    let cap = 0;
    labs.forEach((l) => {
      const fList = l.flags || [];
      total += fList.length;
      const capSet = new Set(flagsPorLab[l.id] || []);
      cap += fList.filter((f) => capSet.has(f.id)).length;
    });
    return { totalFlagsGlobal: total, totalFlagsCapturadas: cap };
  }, [labs, flagsPorLab]);

  const statsPorDivisao = useMemo(() => {
    const map = {};
    DIVISIONS.forEach((div) => {
      const ts = trilhas.filter((t) => (t.equipe || "red") === div.id);
      const ls = labs.filter((l) => (l.equipe || "red") === div.id);
      const feitos = ls.filter((l) => concluidos.has(l.id)).length;
      map[div.id] = { trilhas: ts, labs: ls, feitos };
    });
    return map;
  }, [trilhas, labs, concluidos]);

  const progressoTrilhas = useMemo(
    () => calcularProgressoTrilhas(trilhas, labs, concluidos, modoLivre),
    [trilhas, labs, concluidos, modoLivre]
  );

  const divisaoAtual = getDivisionMeta(equipeFiltro);
  const trilhasVisiveis = statsPorDivisao[divisaoAtual.id]?.trilhas || [];
  const labsDivisaoAtual = statsPorDivisao[divisaoAtual.id]?.labs || [];
  const feitosDivisaoAtual = statsPorDivisao[divisaoAtual.id]?.feitos || 0;

  const trilhasDesbloqueadasVisiveis = trilhasVisiveis.filter(
    (t) => progressoTrilhas[t.id]?.desbloqueada !== false
  );
  const qtdDesbloqueadas = trilhasDesbloqueadasVisiveis.length;
  const qtdBloqueadas = trilhasVisiveis.length - qtdDesbloqueadas;

  // Próximo lab recomendado (primeiro não concluído em uma trilha desbloqueada da divisão atual)
  const proximoLabRecomendado = useMemo(() => {
    for (const trilha of trilhasDesbloqueadasVisiveis) {
      const candidato = labs.find((l) => l.trilha_id === trilha.id && !concluidos.has(l.id));
      if (candidato) return candidato;
    }
    return labs.find((l) => !concluidos.has(l.id)) || labs[0] || null;
  }, [trilhasDesbloqueadasVisiveis, labs, concluidos]);

  const labContinuar = useMemo(() => {
    if (usuarioAtivo?.ultimo_lab_id) {
      const ultimo = labs.find((l) => l.id === usuarioAtivo.ultimo_lab_id);
      if (ultimo && (modoLivre || progressoTrilhas[ultimo.trilha_id]?.desbloqueada !== false)) {
        return { lab: ultimo, origem: "ultimo" };
      }
    }
    if (proximoLabRecomendado) {
      return { lab: proximoLabRecomendado, origem: "recomendado" };
    }
    return null;
  }, [usuarioAtivo?.ultimo_lab_id, labs, modoLivre, progressoTrilhas, proximoLabRecomendado]);

  const missaoConcluidaHoje = Boolean(
    missaoDiaria?.data &&
      Array.isArray(usuarioAtivo?.missao_diaria_concluida) &&
      usuarioAtivo.missao_diaria_concluida.includes(missaoDiaria.data)
  );

  const chaveSemana = desafioSemanal?.semana || "";
  const metaSemanal = Number(desafioSemanal?.meta || 3);
  const progressoSemanalAtual = chaveSemana
    ? Number(usuarioAtivo?.progresso_semanal?.[chaveSemana] || 0)
    : 0;
  const semanalConcluido = Boolean(
    chaveSemana &&
      Array.isArray(usuarioAtivo?.desafio_semanal_concluido) &&
      usuarioAtivo.desafio_semanal_concluido.includes(chaveSemana)
  );
  const pctSemanal =
    metaSemanal > 0 ? Math.min(100, Math.round((progressoSemanalAtual / metaSemanal) * 100)) : 0;

  const streakAtual = Number(usuarioAtivo?.streak_atual || 0);
  const melhorStreak = Number(usuarioAtivo?.melhor_streak || 0);

  const filtroAtivo = Boolean(
    buscaTexto.trim() ||
      toolFiltro ||
      statusFiltro !== "todos" ||
      alvoFiltro !== "todos" ||
      frameworkFiltro !== "todos"
  );

  function labCombinaFiltro(lab) {
    if (statusFiltro !== "todos") {
      const done = concluidos.has(lab.id);
      const capCount = (flagsPorLab[lab.id] || []).length;
      const rodando = labAtivo?.lab_id === lab.id;
      const isFav = favoritosSet.has(lab.id);
      const temWriteup = Boolean((writeupsMap[lab.id] || "").trim());

      if (statusFiltro === "nao_iniciados" && (done || capCount > 0 || rodando)) return false;
      if (statusFiltro === "em_andamento" && (done || (capCount === 0 && !rodando))) return false;
      if (statusFiltro === "concluidos" && !done) return false;
      if (statusFiltro === "favoritos" && !isFav) return false;
      if (statusFiltro === "sem_writeup" && temWriteup) return false;
    }

    if (alvoFiltro !== "todos") {
      if (alvoFiltro === "multi-container") {
        const isMulti = Boolean(
          lab?.como_rodar?.multi_container || (lab?.como_rodar?.containers || []).length > 1
        );
        if (!isMulti) return false;
      } else if (obterAlvoLab(lab) !== alvoFiltro) {
        return false;
      }
    }

    if (frameworkFiltro !== "todos") {
      const fw = lab.frameworks || {};
      const mitre = fw.mitre || [];
      const owasp = fw.owasp || [];
      const certs = fw.certificacoes || [];
      if (frameworkFiltro === "MITRE") {
        if (mitre.length === 0) return false;
      } else if (frameworkFiltro === "OWASP") {
        if (owasp.length === 0) return false;
      } else {
        const alvoFw = frameworkFiltro.toLowerCase();
        const todasTags = [...certs, ...owasp, ...mitre];
        if (!todasTags.some((t) => String(t).toLowerCase().includes(alvoFw))) return false;
      }
    }

    if (toolFiltro) {
      const tools = lab.ferramentas || [];
      const blob = `${lab.titulo} ${lab.resumo}`.toLowerCase();
      if (!tools.includes(toolFiltro) && !blob.includes(toolFiltro)) return false;
    }
    const q = buscaTexto.trim().toLowerCase();
    if (q) {
      const fwBlob = [
        ...(lab.frameworks?.mitre || []),
        ...(lab.frameworks?.owasp || []),
        ...(lab.frameworks?.certificacoes || []),
      ].join(" ");
      const blob = `${lab.codigo} ${lab.titulo} ${lab.resumo} ${(lab.ferramentas || []).join(" ")} ${fwBlob}`.toLowerCase();
      if (!blob.includes(q)) return false;
    }
    return true;
  }

  function limparFiltros() {
    setBuscaTexto("");
    setToolFiltro("");
    setStatusFiltro("todos");
    setAlvoFiltro("todos");
    setFrameworkFiltro("todos");
  }

  const trilhasRenderizaveis = trilhasVisiveis
    .map((trilha) => {
      const todosLabsTrilha = labs.filter((l) => l.trilha_id === trilha.id);
      const labsFiltrados = filtroAtivo ? todosLabsTrilha.filter(labCombinaFiltro) : todosLabsTrilha;
      return { trilha, todosLabsTrilha, labsFiltrados };
    })
    .filter((item) => !filtroAtivo || item.labsFiltrados.length > 0);

  const totalEncontradosFiltro = trilhasRenderizaveis.reduce(
    (acc, item) => acc + item.labsFiltrados.length,
    0
  );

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

  async function handleToggleModoLivreClick() {
    if (!onToggleModoLivre || togglingLivre) return;
    setTogglingLivre(true);
    try {
      await onToggleModoLivre(!modoLivre);
    } finally {
      setTogglingLivre(false);
    }
  }

  function toggleCarreiraTrilha(chave) {
    setCarreiraTrilhasAbertas((prev) => ({ ...prev, [chave]: !prev[chave] }));
  }

  const trilhasMap = useMemo(() => new Map(trilhas.map((t) => [t.id, t])), [trilhas]);

  return (
    <section>
      <div className="hero">
        <div style={{ flex: 1, minWidth: 260 }}>
          <h1>
            {usuarioAtivo
              ? `Olá, @${usuarioAtivo.apelido}!`
              : "Bem-vindo à Amanhecer Labs"}
          </h1>
          <p>
            Escolha uma das <strong>{DIVISIONS.length} divisões de cibersegurança</strong> ou uma
            trilha de carreira, inicie o lab com 1 clique e avance capturando flags reais.
          </p>
          <div className="row" style={{ marginTop: 14 }}>
            <span className="badge neon">
              Nível: {usuarioAtivo?.nivel || "Iniciante"}
            </span>
            {usuarioAtivo?.titulo_equipado && (
              <span className="badge reward">« {usuarioAtivo.titulo_equipado} »</span>
            )}
            <span className={`badge ${bancoStatus?.conectado_mongodb ? "ok" : "warn"}`}>
              {bancoStatus?.conectado_mongodb ? "MongoDB conectado" : "Modo Local (JSON)"}
            </span>
            <button type="button" className="btn btn-purple btn-sm" onClick={onGoUsers}>
              <PxTrophy size={15} />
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

      {/* Faixa de destaque: Continuar, Missão do Dia (2x XP), Streak e Modo Exploração Livre */}
      <div className="arcade-spotlight-strip">
        {/* 1. Continuar de onde parei */}
        <div className="spotlight-card spotlight-continue">
          <div className="spotlight-eyebrow">
            <PxPlay size={13} />
            {labContinuar?.origem === "ultimo" ? "Continuar de onde parei" : "Próximo Lab Recomendado"}
          </div>
          {labContinuar ? (
            <>
              <strong className="spotlight-title" title={labContinuar.lab.titulo}>
                [{labContinuar.lab.codigo}] {labContinuar.lab.titulo}
              </strong>
              <div className="spotlight-footer">
                <span className={`badge team-${labContinuar.lab.equipe || "red"}`}>
                  {getDivisionMeta(labContinuar.lab.equipe).short}
                </span>
                <button
                  type="button"
                  className="btn btn-cyan btn-sm"
                  onClick={() => onSelectLab(labContinuar.lab.id)}
                >
                  <PxPlay size={13} /> Abrir Lab
                </button>
              </div>
            </>
          ) : (
            <small style={{ color: "var(--muted)" }}>Nenhum lab disponível no catálogo.</small>
          )}
        </div>

        {/* 2. Missão do Dia (2x XP) */}
        <div className={`spotlight-card spotlight-daily ${missaoConcluidaHoje ? "is-done" : ""}`}>
          <div className="spotlight-eyebrow">
            <PxSparkles size={13} />
            Missão do Dia · 2× XP
          </div>
          {missaoDiaria ? (
            <>
              <strong className="spotlight-title" title={missaoDiaria.titulo}>
                [{missaoDiaria.codigo}] {missaoDiaria.titulo}
              </strong>
              <div className="spotlight-footer">
                <span className="badge reward">+{missaoDiaria.pontos_base || 0} pts ×2</span>
                {missaoConcluidaHoje ? (
                  <span className="badge ok" style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                    <PxCheckCircle size={12} /> Concluída Hoje!
                  </span>
                ) : (
                  <button
                    type="button"
                    className="btn btn-sm spotlight-daily-btn"
                    onClick={() => onSelectLab(missaoDiaria.lab_id)}
                  >
                    <PxPlay size={13} /> Jogar Missão
                  </button>
                )}
              </div>
            </>
          ) : (
            <small style={{ color: "var(--muted)" }}>Missão diária em preparo...</small>
          )}
        </div>

        {/* 2b. Desafio Semanal */}
        <div className={`spotlight-card weekly-challenge-banner ${semanalConcluido ? "is-done" : ""}`}>
          <div className="spotlight-eyebrow">
            <PxTrophy size={13} />
            Desafio Semanal {chaveSemana ? `· ${chaveSemana}` : ""}
          </div>
          {desafioSemanal ? (
            <>
              <strong className="spotlight-title" title={desafioSemanal.descricao || desafioSemanal.titulo}>
                {desafioSemanal.titulo}
              </strong>
              <div className="weekly-progress-track" aria-label={`Progresso semanal ${progressoSemanalAtual} de ${metaSemanal}`}>
                <div className="weekly-progress-fill" style={{ width: `${pctSemanal}%` }} />
              </div>
              <div className="spotlight-footer">
                <span className="badge neon">
                  {Math.min(progressoSemanalAtual, metaSemanal)}/{metaSemanal}
                </span>
                {semanalConcluido ? (
                  <span className="badge ok" style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                    <PxCheckCircle size={12} /> Concluído!
                  </span>
                ) : (
                  <span className="badge reward">+{desafioSemanal.bonus_xp || 200} XP</span>
                )}
              </div>
            </>
          ) : (
            <small style={{ color: "var(--muted)" }}>Desafio semanal em preparo...</small>
          )}
        </div>

        {/* 3. Ofensiva Diária (Streak) */}
        <div className={`spotlight-card spotlight-streak ${streakAtual > 0 ? "is-hot" : ""}`}>
          <div className="spotlight-eyebrow">Ofensiva Diária (Streak)</div>
          <div className="streak-main">
            <span className="streak-fire" aria-hidden="true">🔥</span>
            <strong>{streakAtual} dia(s)</strong>
          </div>
          <small className="spotlight-sub">
            Melhor sequência: <strong>{melhorStreak} dia(s)</strong>
          </small>
        </div>

        {/* 4. Toggle Modo Exploração Livre */}
        <div className={`spotlight-card spotlight-freemode ${modoLivre ? "is-on" : ""}`}>
          <div className="spotlight-eyebrow">Modo Exploração Livre</div>
          <div className="spotlight-toggle-row">
            <div>
              <strong style={{ display: "block", fontSize: "0.86rem" }}>
                {modoLivre ? "Todas as trilhas livres" : "Progressão guiada"}
              </strong>
              <small style={{ color: "var(--muted)", fontSize: "0.76rem" }}>
                {modoLivre
                  ? "Acesse qualquer trilha sem pré-requisito."
                  : "Ative para explorar qualquer nível."}
              </small>
            </div>
            <button
              type="button"
              role="switch"
              aria-checked={modoLivre}
              disabled={togglingLivre}
              className={`mode-toggle-btn ${modoLivre ? "on" : "off"}`}
              onClick={handleToggleModoLivreClick}
              title="Alternar Modo Exploração Livre"
            >
              <span className="mode-toggle-knob" />
              <span className="mode-toggle-label">{modoLivre ? "ON" : "OFF"}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Banner do lab atualmente em execução (controle 1-clique) */}
      {labAtivo?.lab_id && (
        <div className="active-lab-banner">
          <div className="row" style={{ gap: 10 }}>
            <RetroLabStatusLed online={true} loading={labAcaoId === "__parar__"} size={18} />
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
              <PxPlay size={15} />
              Ir para o Lab
            </button>
            <button
              type="button"
              className="btn btn-danger btn-sm"
              disabled={Boolean(labAcaoId)}
              onClick={() => onStopActiveLab?.()}
            >
              {labAcaoId === "__parar__" ? (
                <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
              ) : (
                <PxSquare size={14} />
              )}
              {labAcaoId === "__parar__" ? "Parando..." : "Parar Lab"}
            </button>
          </div>
        </div>
      )}

      {labErro && <div className="alert error">{labErro}</div>}

      {/* Alternador de visão: Por Divisões vs Modo Carreira */}
      <div className="view-mode-switch" role="tablist" aria-label="Modo de visualização do catálogo">
        <button
          type="button"
          role="tab"
          aria-selected={modoVisao === "divisoes"}
          className={`view-mode-btn ${modoVisao === "divisoes" ? "active" : ""}`}
          onClick={() => setModoVisao("divisoes")}
        >
          <PxCompass size={15} />
          Por Divisões ({DIVISIONS.length})
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={modoVisao === "carreiras"}
          className={`view-mode-btn ${modoVisao === "carreiras" ? "active" : ""}`}
          onClick={() => setModoVisao("carreiras")}
        >
          <PxTrophy size={15} />
          Modo Carreira ({carreiras.length})
        </button>
      </div>

      {modoVisao === "carreiras" ? (
        <div className="career-grid">
          {carreiras.map((carreira) => {
            const trilhasDaCarreira = (carreira.trilhas || [])
              .map((tid) => trilhasMap.get(tid))
              .filter(Boolean);
            const labsDaCarreira = trilhasDaCarreira.flatMap((t) =>
              labs.filter((l) => l.trilha_id === t.id)
            );
            const feitosCarreira = labsDaCarreira.filter((l) => concluidos.has(l.id)).length;
            const totalCarreira = labsDaCarreira.length;
            const pctCarreira =
              totalCarreira > 0 ? Math.round((feitosCarreira / totalCarreira) * 100) : 0;

            return (
              <div
                key={carreira.id}
                className="career-card"
                style={{ borderTopColor: carreira.cor || "var(--info)" }}
              >
                <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
                  <div>
                    <span
                      className="badge"
                      style={{
                        color: carreira.cor || "var(--info)",
                        borderColor: carreira.cor || "var(--info)",
                        marginBottom: 8,
                      }}
                    >
                      {carreira.badge || "Carreira"}
                    </span>
                    <h3 style={{ margin: "6px 0 4px" }}>{carreira.titulo}</h3>
                  </div>
                  <strong style={{ color: carreira.cor || "var(--primary)", fontFamily: "var(--font-mono)" }}>
                    {pctCarreira}%
                  </strong>
                </div>

                <p className="career-desc">{carreira.descricao}</p>

                <div className="career-progress-meta">
                  <span>{trilhasDaCarreira.length} trilhas na jornada</span>
                  <span>
                    {feitosCarreira}/{totalCarreira} labs concluídos
                  </span>
                </div>
                <div className="progress-bar" style={{ margin: "6px 0 14px" }}>
                  <div
                    className="progress-fill"
                    style={{
                      width: `${pctCarreira}%`,
                      background: carreira.cor || "var(--primary)",
                    }}
                  />
                </div>

                <div className="career-tracks-list">
                  {trilhasDaCarreira.map((t, idx) => {
                    const info = progressoTrilhas[t.id] || {
                      desbloqueada: true,
                      concluida: false,
                      feitos: 0,
                      total: 0,
                      pct: 0,
                    };
                    const labsT = labs.filter((l) => l.trilha_id === t.id);
                    const chave = `${carreira.id}:${t.id}`;
                    const aberta = Boolean(carreiraTrilhasAbertas[chave]);
                    const bloqueada = !info.desbloqueada && !modoLivre;

                    return (
                      <div key={t.id} className={`career-track-item ${bloqueada ? "locked" : ""}`}>
                        <button
                          type="button"
                          className="career-track-head"
                          onClick={() => toggleCarreiraTrilha(chave)}
                        >
                          <span className="row" style={{ gap: 8, flexWrap: "nowrap" }}>
                            {aberta ? <PxChevronDown size={14} /> : <PxChevronRight size={14} />}
                            <RetroDivisionIcon id={t.equipe || "red"} size={18} />
                            <span className="career-track-name">
                              {idx + 1}. {t.titulo}
                            </span>
                          </span>
                          <span className="row" style={{ gap: 6 }}>
                            {bloqueada ? (
                              <span className="badge" style={{ display: "inline-flex", gap: 4, alignItems: "center" }}>
                                <RetroLockIcon size={11} /> Bloqueada
                              </span>
                            ) : info.concluida ? (
                              <span className="badge ok">100%</span>
                            ) : (
                              <span className="badge accent">
                                {info.feitos}/{info.total}
                              </span>
                            )}
                          </span>
                        </button>

                        {aberta && (
                          <div className="career-labs-list">
                            {labsT.map((l) => {
                              const ok = concluidos.has(l.id);
                              return (
                                <button
                                  key={l.id}
                                  type="button"
                                  className={`career-lab-chip ${ok ? "is-done" : ""} ${bloqueada ? "is-locked" : ""}`}
                                  disabled={bloqueada}
                                  onClick={() => onSelectLab(l.id)}
                                  title={bloqueada ? "Ative o Modo Exploração Livre ou conclua a trilha anterior" : l.titulo}
                                >
                                  <span className="row" style={{ gap: 6 }}>
                                    {ok ? (
                                      <PxCheckCircle size={13} />
                                    ) : l.is_boss ? (
                                      <RetroCrownIcon size={13} />
                                    ) : (
                                      <PxPlay size={12} />
                                    )}
                                    <strong>{l.codigo}</strong>
                                    <span className="career-lab-title">{l.titulo}</span>
                                  </span>
                                  <span className="badge reward">+{l.pontos || 0}</span>
                                </button>
                              );
                            })}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <>
          <DivisionSwitcher
            activeId={divisaoAtual.id}
            statsPorDivisao={statsPorDivisao}
            onSelect={selecionarEquipe}
          />

          <KaliFilterBar
            divisaoShort={divisaoAtual.short}
            buscaTexto={buscaTexto}
            toolFiltro={toolFiltro}
            statusFiltro={statusFiltro}
            alvoFiltro={alvoFiltro}
            frameworkFiltro={frameworkFiltro}
            totalEncontrados={totalEncontradosFiltro}
            onBuscaChange={setBuscaTexto}
            onToolToggle={(tool) => setToolFiltro((prev) => (prev === tool ? "" : tool))}
            onStatusChange={setStatusFiltro}
            onAlvoChange={setAlvoFiltro}
            onFrameworkChange={setFrameworkFiltro}
            onClear={limparFiltros}
          />

          <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
            <span style={{ fontSize: "0.84rem", color: "var(--muted)" }}>
              {modoLivre ? (
                <>
                  <strong>Modo Exploração Livre ativo</strong> — todas as{" "}
                  <strong>{trilhasVisiveis.length}</strong> trilhas desta divisão estão liberadas.
                </>
              ) : (
                <>
                  <strong>{qtdDesbloqueadas}</strong> desbloqueada(s) • <strong>{qtdBloqueadas}</strong>{" "}
                  bloqueada(s). Conclua uma trilha completa para liberar a próxima.
                </>
              )}
            </span>
            <button type="button" className="btn btn-sec btn-sm" onClick={toggleTodas}>
              <PxChevronsUpDown size={15} />
              {todasAbertas ? "Recolher abertas" : "Expandir liberadas"}
            </button>
          </div>

          {trilhasVisiveis.length > 0 && (
            <div className="team-section">
              <div className={`team-section-header ${divisaoAtual.id}`}>
                <div className="row" style={{ gap: 12 }}>
                  <RetroDivisionIcon id={divisaoAtual.id} size={30} />
                  <div>
                    <h3>{divisaoAtual.sectionTitle}</h3>
                    <small>{divisaoAtual.sectionDesc}</small>
                  </div>
                </div>
                <span className={`badge team-${divisaoAtual.id}`}>
                  {trilhasVisiveis.length} trilhas • {feitosDivisaoAtual}/{labsDivisaoAtual.length} labs
                </span>
              </div>

              {trilhasRenderizaveis.length === 0 ? (
                <div className="empty-filter-state">
                  <p style={{ margin: "0 0 10px", color: "var(--muted)" }}>
                    Nenhum lab em <strong>{divisaoAtual.short}</strong> corresponde ao filtro atual.
                  </p>
                  <button
                    type="button"
                    className="btn btn-sec btn-sm"
                    onClick={limparFiltros}
                  >
                    Limpar filtros
                  </button>
                </div>
              ) : (
                trilhasRenderizaveis.map(({ trilha, todosLabsTrilha, labsFiltrados }) => {
                  const info = progressoTrilhas[trilha.id] || {
                    desbloqueada: true,
                    concluida: false,
                    feitos: 0,
                    total: todosLabsTrilha.length,
                    pct: 0,
                  };
                  const isOpen = info.desbloqueada && (filtroAtivo || Boolean(abertas[trilha.id]));
                  return (
                    <TrackCard
                      key={trilha.id}
                      trilha={trilha}
                      todosLabsTrilha={todosLabsTrilha}
                      labsVisiveis={labsFiltrados}
                      info={info}
                      isOpen={isOpen}
                      concluidos={concluidos}
                      favoritosSet={favoritosSet}
                      notasDebriefing={notasDebriefing}
                      flagsPorLab={flagsPorLab}
                      labAtivo={labAtivo}
                      labAcaoId={labAcaoId}
                      onToggle={toggleTrilha}
                      onSelectLab={onSelectLab}
                      onStartLab={onStartLab}
                      onStopActiveLab={onStopActiveLab}
                      onToggleFavorito={onToggleFavorito}
                    />
                  );
                })
              )}
            </div>
          )}
        </>
      )}
    </section>
  );
}
