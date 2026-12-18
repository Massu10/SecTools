import React, { useMemo, useState } from "react";
import {
  PxPlay,
  PxSquare,
  PxTrophy,
  PxChevronsUpDown,
  PxSparkles,
} from "../Common/PixelUiIcons";
import { RetroDivisionIcon, RetroLabStatusLed, RetroPixelIcon } from "../Common/RetroIcons";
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
  const [buscaTexto, setBuscaTexto] = useState("");
  const [toolFiltro, setToolFiltro] = useState("");

  const concluidos = useMemo(
    () => new Set(usuarioAtivo?.labs_concluidos || []),
    [usuarioAtivo?.labs_concluidos]
  );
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
    () => calcularProgressoTrilhas(trilhas, labs, concluidos),
    [trilhas, labs, concluidos]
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
    return null;
  }, [trilhasDesbloqueadasVisiveis, labs, concluidos]);

  const filtroAtivo = Boolean(buscaTexto.trim() || toolFiltro);

  function labCombinaFiltro(lab) {
    if (toolFiltro) {
      const tools = lab.ferramentas || [];
      const blob = `${lab.titulo} ${lab.resumo}`.toLowerCase();
      if (!tools.includes(toolFiltro) && !blob.includes(toolFiltro)) return false;
    }
    const q = buscaTexto.trim().toLowerCase();
    if (q) {
      const blob = `${lab.codigo} ${lab.titulo} ${lab.resumo} ${(lab.ferramentas || []).join(" ")}`.toLowerCase();
      if (!blob.includes(q)) return false;
    }
    return true;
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
            Escolha uma das <strong>6 divisões de cibersegurança</strong>, inicie o lab com 1 clique
            e desbloqueie as próximas trilhas conforme avança.
          </p>
          <div className="row" style={{ marginTop: 14 }}>
            <span className="badge neon">
              Nível: {usuarioAtivo?.nivel || "Iniciante"}
            </span>
            <span className={`badge ${bancoStatus?.conectado_mongodb ? "ok" : "warn"}`}>
              {bancoStatus?.conectado_mongodb ? "MongoDB conectado" : "Modo Local (JSON)"}
            </span>
            <button type="button" className="btn btn-purple btn-sm" onClick={onGoUsers}>
              <PxTrophy size={15} />
              Ver Ranking
            </button>
            {proximoLabRecomendado && (
              <button
                type="button"
                className="btn btn-cyan btn-sm"
                onClick={() => onSelectLab(proximoLabRecomendado.id)}
                title={proximoLabRecomendado.titulo}
              >
                <PxSparkles size={15} />
                Continuar: {proximoLabRecomendado.codigo}
              </button>
            )}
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

      <DivisionSwitcher
        activeId={divisaoAtual.id}
        statsPorDivisao={statsPorDivisao}
        onSelect={selecionarEquipe}
      />

      <KaliFilterBar
        divisaoShort={divisaoAtual.short}
        buscaTexto={buscaTexto}
        toolFiltro={toolFiltro}
        totalEncontrados={totalEncontradosFiltro}
        onBuscaChange={setBuscaTexto}
        onToolToggle={(tool) => setToolFiltro((prev) => (prev === tool ? "" : tool))}
        onClear={() => {
          setBuscaTexto("");
          setToolFiltro("");
        }}
      />

      <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
        <span style={{ fontSize: "0.84rem", color: "var(--muted)" }}>
          <strong>{qtdDesbloqueadas}</strong> desbloqueada(s) • <strong>{qtdBloqueadas}</strong>{" "}
          bloqueada(s). Conclua uma trilha completa para liberar a próxima.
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
                onClick={() => {
                  setBuscaTexto("");
                  setToolFiltro("");
                }}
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
                  flagsPorLab={flagsPorLab}
                  labAtivo={labAtivo}
                  labAcaoId={labAcaoId}
                  onToggle={toggleTrilha}
                  onSelectLab={onSelectLab}
                  onStartLab={onStartLab}
                  onStopActiveLab={onStopActiveLab}
                />
              );
            })
          )}
        </div>
      )}
    </section>
  );
}
