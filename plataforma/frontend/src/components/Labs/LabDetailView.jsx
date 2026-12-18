import React, { useEffect, useState } from "react";
import {
  PxArrowLeft,
  PxEye,
  PxEyeOff,
  PxCheckCircle,
  PxRefresh,
  PxBook,
  PxShield,
  PxContainer,
  PxSparkles,
  PxTimer,
  PxCopy,
  PxCheck,
  PxAward,
} from "../Common/PixelUiIcons";
import { renderMarkdown } from "../../utils/markdown";
import { api } from "../../api";
import DifficultySkulls from "../Common/DifficultySkulls";
import {
  RetroDivisionIcon,
  RetroTrackIcon,
  RetroCrownIcon,
  RetroCheckpointFlag,
  RetroLabStatusLed,
  RetroPixelIcon,
} from "../Common/RetroIcons";
import { getDivisionMeta } from "../../utils/divisions";
import { formatarTempo } from "../../utils/achievements";
import {
  playFlagSound,
  playBossClearSound,
  playErrorSound,
} from "../../utils/arcadeFx";
import LabControlBar from "./LabControlBar";
import FlagsPanel from "./FlagsPanel";

function resolverComandoKali(cmd, destinoKali, hostKali) {
  const bruto = String(cmd?.parametros || cmd?.ferramenta || "").trim();
  return bruto
    .replace(/(@)(?:\$\{ALVO\}|\$ALVO)/g, `$1${hostKali}`)
    .replace(/(?:\$\{ALVO\}|\$ALVO)(?=:)/g, hostKali)
    .replace(/\$\{ALVO\}|\$ALVO/g, destinoKali)
    .replace(/web-labs:8085/g, `${hostKali}:8085`)
    .replace(/app-interativo:8086/g, `${hostKali}:8086`)
    .replace(/siem-lab:8087/g, `${hostKali}:8087`)
    .replace(/linux-box:2222/g, `${hostKali}:2222`)
    .replace(/linux-box:8088/g, `${hostKali}:8088`)
    .replace(/cloud-api-lab:8089/g, `${hostKali}:8089`)
    .replace(/\b(?:alvo-rede|siem-lab|linux-box|cloud-api-lab)\b/g, hostKali)
    .replace(/\bALVO(?=:)/g, hostKali)
    .replace(/\bALVO\b/g, destinoKali);
}

export default function LabDetailView({
  lab,
  usuarioAtivo,
  hostKali: hostKaliProp = "192.168.56.1",
  initialSubtab = "",
  onConsumeInitialSubtab,
  onBack,
  onGoLab,
  onLabAtivoChange,
  onRefreshUser,
  onNotifyToast,
  onToggleFavorito,
  onOpenCheatsheet,
  onMissionDebriefing,
}) {
  const [subtab, setSubtab] = useState("roteiro");
  const [gabaritoVisivel, setGabaritoVisivel] = useState(false);
  const [confirmarGabarito, setConfirmarGabarito] = useState(false);
  const [segundosMissao, setSegundosMissao] = useState(0);

  // Estado das flags
  const [inputsFlag, setInputsFlag] = useState({});
  const [feedbacks, setFeedbacks] = useState({});
  const [enviandoId, setEnviandoId] = useState("");

  // Copiar comandos Kali
  const [cmdCopiadoIdx, setCmdCopiadoIdx] = useState(-1);

  // Quiz conceitual
  const [quizFeedbacks, setQuizFeedbacks] = useState({});
  const [quizEnviandoId, setQuizEnviandoId] = useState("");

  // Write-up pessoal
  const [writeupTexto, setWriteupTexto] = useState(usuarioAtivo?.writeups?.[lab.id] || "");
  const [writeupPreview, setWriteupPreview] = useState(false);
  const [salvandoWriteup, setSalvandoWriteup] = useState(false);
  const [writeupMsg, setWriteupMsg] = useState({ tipo: "", texto: "" });

  // Estado do ambiente Docker do lab (1 clique)
  const [labStatus, setLabStatus] = useState(null);
  const [loadingStatus, setLoadingStatus] = useState(false);
  const [acaoEmCurso, setAcaoEmCurso] = useState("");
  const [msgAmbiente, setMsgAmbiente] = useState({ tipo: "", texto: "" });

  const somAtivo = usuarioAtivo?.som_ativo !== false;
  const flagsDef = lab.flags || [];
  const quizDef = lab.quiz || [];
  const capturadasSet = new Set(usuarioAtivo?.flags_capturadas?.[lab.id] || []);
  const quizzesConcluidosSet = new Set(usuarioAtivo?.quizzes_concluidos?.[lab.id] || []);
  const totalFlags = flagsDef.length;
  const totalCapturadas = flagsDef.filter((f) => capturadasSet.has(f.id)).length;
  const concluido = Boolean(usuarioAtivo?.labs_concluidos?.includes(lab.id));
  const pctFlags = totalFlags > 0 ? Math.round((totalCapturadas / totalFlags) * 100) : 0;
  const dicasUsadasCount = (usuarioAtivo?.dicas_usadas?.[lab.id] || []).length;
  const abriuGabarito = Boolean((usuarioAtivo?.gabaritos_abertos || []).includes(lab.id));
  const concluiuSemSpoiler = Boolean((usuarioAtivo?.labs_sem_spoiler || []).includes(lab.id));
  const concluiuDicaParcial = Boolean((usuarioAtivo?.labs_dica_parcial || []).includes(lab.id));
  const melhorTempo = usuarioAtivo?.tempos_labs?.[lab.id] || 0;
  const isFavorito = Boolean((usuarioAtivo?.favoritos || []).includes(lab.id));
  const notaDebriefing = usuarioAtivo?.notas_debriefing?.[lab.id] || "";

  async function carregarStatusLab() {
    setLoadingStatus(true);
    try {
      const data = await api.statusLab(lab.id);
      setLabStatus(data);
      onLabAtivoChange?.(data.docker);
    } catch {
      setLabStatus(null);
    } finally {
      setLoadingStatus(false);
    }
  }

  useEffect(() => {
    setSubtab(initialSubtab || "roteiro");
    if (initialSubtab) onConsumeInitialSubtab?.();
    setGabaritoVisivel(false);
    setConfirmarGabarito(false);
    setSegundosMissao(0);
    setInputsFlag({});
    setFeedbacks({});
    setQuizFeedbacks({});
    setCmdCopiadoIdx(-1);
    setWriteupTexto(usuarioAtivo?.writeups?.[lab.id] || "");
    setWriteupPreview(false);
    setWriteupMsg({ tipo: "", texto: "" });
    setMsgAmbiente({ tipo: "", texto: "" });
    carregarStatusLab();
  }, [lab.id]);

  useEffect(() => {
    if (initialSubtab) {
      setSubtab(initialSubtab);
      onConsumeInitialSubtab?.();
    }
  }, [initialSubtab, onConsumeInitialSubtab]);

  useEffect(() => {
    if (!labStatus?.docker?.este_lab_ativo || concluido) return undefined;
    const id = setInterval(() => {
      setSegundosMissao((s) => s + 1);
    }, 1000);
    return () => clearInterval(id);
  }, [labStatus?.docker?.este_lab_ativo, concluido, lab.id]);

  async function registrarUsoDica(idx) {
    if (!usuarioAtivo || concluido) return;
    const ja = (usuarioAtivo.dicas_usadas?.[lab.id] || []).includes(idx);
    if (ja) return;
    try {
      await api.registrarAjuda(usuarioAtivo.id, lab.id, "dica", idx);
      await onRefreshUser?.();
    } catch {
      // ignora erro silencioso
    }
  }

  async function revelarGabaritoConfirmado() {
    setConfirmarGabarito(false);
    setGabaritoVisivel(true);
    if (!usuarioAtivo || concluido || abriuGabarito) return;
    try {
      await api.registrarAjuda(usuarioAtivo.id, lab.id, "gabarito");
      await onRefreshUser?.();
    } catch {
      // ignora erro silencioso
    }
  }

  async function executarAcaoLab(acao, forcarTroca = false) {
    setAcaoEmCurso(forcarTroca ? "trocar" : acao);
    setMsgAmbiente({ tipo: "", texto: "" });
    try {
      const res =
        acao === "resetar"
          ? await api.resetarLab(lab.id)
          : await api.controlarLab(lab.id, acao, forcarTroca);
      setLabStatus(res);
      onLabAtivoChange?.(res.docker);
      if ((acao === "iniciar" || acao === "reiniciar" || acao === "resetar") && !res.docker?.este_lab_ativo) {
        setMsgAmbiente({
          tipo: "error",
          texto: "Os containers do lab não ficaram online. Verifique a aba Ambiente & Portas.",
        });
      } else {
        const msgs = {
          iniciar: forcarTroca
            ? "Lab anterior encerrado e este laboratório iniciado!"
            : "Ambiente do lab iniciado e pronto para uso!",
          reiniciar: "Ambiente reiniciado com sucesso!",
          resetar: "Container recriado do zero em estado limpo e pronto para uso!",
          parar: "Ambiente do lab parado. Você já pode iniciar outro laboratório.",
        };
        setMsgAmbiente({ tipo: "success", texto: msgs[acao] || "Ação concluída." });
      }
    } catch (err) {
      setMsgAmbiente({ tipo: "error", texto: err.message });
      await carregarStatusLab();
    } finally {
      setAcaoEmCurso("");
    }
  }

  async function enviarFlag(e, flagId) {
    e.preventDefault();
    if (!usuarioAtivo) return;
    const valor = (inputsFlag[flagId] || "").trim();
    if (!valor) return;

    setEnviandoId(flagId);
    try {
      const res = await api.submeterFlag(
        usuarioAtivo.id,
        lab.id,
        flagId,
        valor,
        segundosMissao > 0 ? segundosMissao : null
      );
      setFeedbacks((prev) => ({
        ...prev,
        [flagId]: { ok: res.correta, texto: res.mensagem },
      }));
      if (res.correta) {
        setInputsFlag((prev) => ({ ...prev, [flagId]: "" }));
        if (res.acabou_de_concluir && lab.is_boss) {
          playBossClearSound(somAtivo);
          onNotifyToast?.({
            tipo: "boss",
            titulo: "BOSS DERROTADO!",
            detalhe: `${lab.codigo} — ${lab.titulo} vencido!`,
          });
        } else if (res.acabou_de_concluir) {
          playFlagSound(somAtivo);
          onNotifyToast?.({
            tipo: "flag",
            titulo: "STAGE CLEAR!",
            detalhe: res.sem_spoiler
              ? `${lab.codigo} concluído Sem Spoiler (+20% bônus)!`
              : `${lab.codigo} — ${lab.titulo} 100% concluído!`,
          });
        } else {
          playFlagSound(somAtivo);
          onNotifyToast?.({
            tipo: "flag",
            titulo: "STAGE CLEAR!",
            detalhe: res.mensagem,
          });
        }

        if (Number(res.bonus_missao_diaria || 0) > 0) {
          onNotifyToast?.({
            tipo: "daily",
            titulo: "MISSÃO DO DIA 2×!",
            detalhe: `Bônus diário de +${res.bonus_missao_diaria} pts creditado!`,
          });
        }

        if (Number(res.bonus_semanal || 0) > 0) {
          onNotifyToast?.({
            tipo: "medal",
            titulo: "DESAFIO SEMANAL CONCLUÍDO!",
            detalhe: `Bônus semanal de +${res.bonus_semanal} XP creditado!`,
          });
        }

        await onRefreshUser();

        if (res.acabou_de_concluir && res.debriefing) {
          onMissionDebriefing?.(res.debriefing, lab);
        }
      } else {
        playErrorSound(somAtivo);
      }
    } catch (err) {
      playErrorSound(somAtivo);
      setFeedbacks((prev) => ({
        ...prev,
        [flagId]: { ok: false, texto: err.message },
      }));
    } finally {
      setEnviandoId("");
    }
  }

  async function handleResponderQuiz(quizId, opcaoIdx) {
    if (!usuarioAtivo || quizEnviandoId) return;
    setQuizEnviandoId(`${quizId}:${opcaoIdx}`);
    try {
      const res = await api.responderQuiz(usuarioAtivo.id, lab.id, quizId, opcaoIdx);
      setQuizFeedbacks((prev) => ({
        ...prev,
        [quizId]: {
          correta: Boolean(res.correta),
          opcaoIdx,
          pontosGanhos: Number(res.pontos_ganhos || 0),
          jaRespondido: Boolean(res.ja_respondido),
          explicacao: res.explicacao || "",
        },
      }));
      if (res.correta) {
        playFlagSound(somAtivo);
        if (Number(res.pontos_ganhos || 0) > 0) {
          onNotifyToast?.({
            tipo: "flag",
            titulo: "QUIZ CONCLUÍDO!",
            detalhe: `+${res.pontos_ganhos} pts extras adicionados ao seu perfil.`,
          });
        }
        await onRefreshUser?.();
      } else {
        playErrorSound(somAtivo);
      }
    } catch (err) {
      playErrorSound(somAtivo);
      setQuizFeedbacks((prev) => ({
        ...prev,
        [quizId]: { correta: false, opcaoIdx, explicacao: err.message || "Erro ao validar resposta." },
      }));
    } finally {
      setQuizEnviandoId("");
    }
  }

  async function handleSalvarWriteup() {
    if (!usuarioAtivo || salvandoWriteup) return;
    setSalvandoWriteup(true);
    setWriteupMsg({ tipo: "", texto: "" });
    try {
      await api.salvarWriteup(usuarioAtivo.id, lab.id, writeupTexto);
      await onRefreshUser?.();
      setWriteupMsg({
        tipo: "success",
        texto: "Write-up salvo! Ele entra automaticamente no seu Portfólio Markdown exportável.",
      });
    } catch (err) {
      setWriteupMsg({ tipo: "error", texto: err.message || "Erro ao salvar write-up." });
    } finally {
      setSalvandoWriteup(false);
    }
  }

  const comoRodar = lab.como_rodar || { resumo: "", portas: [], containers: [] };
  const dockerInfo = labStatus?.docker || {};
  const labOnline = Boolean(dockerInfo.este_lab_ativo);
  const outroAtivo = Boolean(dockerInfo.outro_lab_ativo);
  const dockerDisponivel = Boolean(dockerInfo.disponivel);

  const hostKali = labStatus?.host_kali || hostKaliProp || "127.0.0.1";
  const destinoKali =
    comoRodar?.alvo_host === "siem-lab"
      ? `${hostKali}:8087`
      : comoRodar?.alvo_host === "linux-box"
        ? hostKali
        : comoRodar?.alvo_host === "app-interativo"
          ? `${hostKali}:8086`
          : comoRodar?.alvo_host === "web-labs"
            ? `${hostKali}:8085`
            : hostKali;

  function copiarComandoKali(cmd, idx) {
    const resolvido = resolverComandoKali(cmd, destinoKali, hostKali);
    navigator.clipboard?.writeText(resolvido);
    setCmdCopiadoIdx(idx);
    setTimeout(() => setCmdCopiadoIdx((prev) => (prev === idx ? -1 : prev)), 1600);
  }

  const quizzesOkCount = quizDef.filter((q) => quizzesConcluidosSet.has(q.id)).length;
  const temWriteupSalvo = Boolean((usuarioAtivo?.writeups?.[lab.id] || "").trim());

  return (
    <section>
      <div className="card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
          <div className="row">
            <button type="button" className="btn btn-sec btn-sm" onClick={onBack}>
              <PxArrowLeft size={15} /> Todos os Labs
            </button>
            <span className={`badge team-${lab.equipe || "red"}`}>
              <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                <RetroDivisionIcon id={lab.equipe || "red"} size={14} /> {getDivisionMeta(lab.equipe).badgeLabel}
              </span>
            </span>
            <span className="badge neon">{lab.codigo || lab.modo}</span>
            {lab.is_boss && (
              <span className="badge boss" style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                <RetroCrownIcon size={14} /> BOSS DA TRILHA
              </span>
            )}
            <DifficultySkulls trilhaId={lab.trilha_id} modo={lab.modo} size={17} showLabel />
            {lab.pontos > 0 && <span className="badge reward">+{lab.pontos} pts</span>}
          </div>

          <div className="row">
            <button
              type="button"
              className={`fav-btn fav-btn-lg ${isFavorito ? "is-fav" : ""}`}
              onClick={() => onToggleFavorito?.(lab.id)}
              title={isFavorito ? "Remover dos favoritos" : "Favoritar este lab"}
              aria-label={isFavorito ? "Remover dos favoritos" : "Favoritar este lab"}
              aria-pressed={isFavorito}
            >
              {isFavorito ? "★ Favorito" : "☆ Favoritar"}
            </button>
            <button
              type="button"
              className="btn btn-sec btn-sm"
              onClick={() => onOpenCheatsheet?.()}
              title="Abrir Cheatsheet de comandos (atalho ?)"
            >
              <RetroPixelIcon name="terminal" size={14} />
              Cheatsheet
            </button>
            {notaDebriefing && (
              <span
                className={`badge debrief-rank-pill rank-${String(notaDebriefing).toLowerCase()}`}
                title={`Nota de Mission Debriefing: Rank ${notaDebriefing}`}
              >
                Rank {notaDebriefing}
              </span>
            )}
            {(labOnline || melhorTempo > 0) && (
              <span className="badge timer-pill" title="Cronômetro de missão">
                <PxTimer size={13} />
                {concluido && melhorTempo > 0
                  ? `Recorde ${formatarTempo(melhorTempo)}`
                  : formatarTempo(segundosMissao)}
              </span>
            )}
            {concluido ? (
              <span className="badge ok" style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                <PxCheckCircle size={13} />{" "}
                {concluiuSemSpoiler
                  ? "Concluído (+20% Solo)"
                  : concluiuDicaParcial
                    ? "Concluído (+10% 1 Dica)"
                    : "Lab Concluído"}
              </span>
            ) : (
              <>
                {abriuGabarito ? (
                  <span className="badge warn">Gabarito aberto (70% pts restantes)</span>
                ) : dicasUsadasCount === 0 ? (
                  <span className="badge bonus-pill" title="0 dicas = +20% · 1 dica = +10% · 2+ dicas = 0%">
                    <PxSparkles size={13} /> Bônus Solo +20%
                  </span>
                ) : dicasUsadasCount === 1 ? (
                  <span className="badge reward" title="1 dica usada: ainda garante +10% ao concluir sem gabarito">
                    <PxSparkles size={13} /> Bônus 1 Dica +10%
                  </span>
                ) : (
                  <span className="badge">2+ dicas abertas (0% bônus · 100% pts base)</span>
                )}
                {totalFlags > 0 && (
                  <span className="badge accent">
                    <RetroCheckpointFlag captured={concluido} size={14} />
                    {totalCapturadas}/{totalFlags} flags ({pctFlags}%)
                  </span>
                )}
              </>
            )}
          </div>
        </div>

        <div className="row" style={{ gap: 12, marginBottom: 6, alignItems: "center" }}>
          <span className={`track-retro-icon-box team-${lab.equipe || "red"}`} style={{ width: 42, height: 42 }}>
            <RetroTrackIcon trilhaId={lab.trilha_id} equipe={lab.equipe || "red"} size={28} />
          </span>
          <h1 style={{ marginBottom: 0 }}>{lab.titulo}</h1>
        </div>
        <p style={{ marginTop: 0, color: "var(--muted)", marginBottom: 10 }}>{lab.resumo}</p>

        {lab.frameworks &&
          ((lab.frameworks.mitre || []).length > 0 ||
            (lab.frameworks.owasp || []).length > 0 ||
            (lab.frameworks.certificacoes || []).length > 0) && (
            <div className="lab-frameworks-row" aria-label="Frameworks e certificações cobertos neste lab">
              {(lab.frameworks.mitre || []).map((tag) => (
                <span key={`m-${tag}`} className="fw-chip fw-mitre" title="MITRE ATT&CK">
                  MITRE · {tag}
                </span>
              ))}
              {(lab.frameworks.owasp || []).map((tag) => (
                <span key={`o-${tag}`} className="fw-chip fw-owasp" title="OWASP">
                  OWASP · {tag}
                </span>
              ))}
              {(lab.frameworks.certificacoes || []).map((tag) => (
                <span key={`c-${tag}`} className="fw-chip fw-cert" title="Certificação de mercado">
                  {tag}
                </span>
              ))}
            </div>
          )}

        <LabControlBar
          labOnline={labOnline}
          outroAtivo={outroAtivo}
          dockerDisponivel={dockerDisponivel}
          labStatus={labStatus}
          dockerInfo={dockerInfo}
          comoRodar={comoRodar}
          acaoEmCurso={acaoEmCurso}
          onExecutarAcao={executarAcaoLab}
          onGoLab={onGoLab}
        />

        {msgAmbiente.texto && (
          <div className={`alert ${msgAmbiente.tipo}`} style={{ marginBottom: 14 }}>
            {msgAmbiente.texto}
          </div>
        )}

        {totalFlags > 0 && (
          <div className="progress-bar" style={{ marginTop: 0, marginBottom: 18 }}>
            <div className="progress-fill" style={{ width: `${pctFlags}%` }} />
          </div>
        )}

        <div className="subtabs">
          <button
            type="button"
            className={`subtab ${subtab === "roteiro" ? "active" : ""}`}
            onClick={() => setSubtab("roteiro")}
          >
            <PxBook size={16} /> Roteiro
          </button>
          <button
            type="button"
            className={`subtab ${subtab === "rodar" ? "active" : ""}`}
            onClick={() => setSubtab("rodar")}
          >
            <PxContainer size={16} /> Ambiente &amp; Portas
          </button>
          <button
            type="button"
            className={`subtab ${subtab === "flags" ? "active" : ""}`}
            onClick={() => setSubtab("flags")}
          >
            <RetroCheckpointFlag captured={concluido} size={17} /> Submeter Flags
            {totalFlags > 0 && (
              <span className={`badge ${concluido ? "ok" : "accent"}`} style={{ marginLeft: 4 }}>
                {totalCapturadas}/{totalFlags}
              </span>
            )}
          </button>
          <button
            type="button"
            className={`subtab ${subtab === "dicas" ? "active" : ""}`}
            onClick={() => setSubtab("dicas")}
          >
            <RetroPixelIcon name="potion" size={17} /> Dicas &amp; Comandos
          </button>
          {quizDef.length > 0 && (
            <button
              type="button"
              className={`subtab ${subtab === "quiz" ? "active" : ""}`}
              onClick={() => setSubtab("quiz")}
            >
              <PxAward size={16} /> Quiz Conceitual
              <span
                className={`badge ${quizzesOkCount === quizDef.length ? "ok" : "reward"}`}
                style={{ marginLeft: 4 }}
              >
                {quizzesOkCount}/{quizDef.length}
              </span>
            </button>
          )}
          <button
            type="button"
            className={`subtab ${subtab === "writeup" ? "active" : ""}`}
            onClick={() => setSubtab("writeup")}
          >
            <RetroPixelIcon name="scroll" size={17} /> Meu Write-up
            {temWriteupSalvo && (
              <span className="badge ok" style={{ marginLeft: 4 }}>
                Salvo
              </span>
            )}
          </button>
          <button
            type="button"
            className={`subtab ${subtab === "gabarito" ? "active" : ""}`}
            onClick={() => setSubtab("gabarito")}
          >
            <PxShield size={16} /> Gabarito
          </button>
        </div>

        {/* Aba 1: Roteiro */}
        {subtab === "roteiro" && (
          <div dangerouslySetInnerHTML={{ __html: renderMarkdown(lab.conteudo) }} />
        )}

        {/* Aba 2: Ambiente & Portas */}
        {subtab === "rodar" && (
          <div>
            <div className="row" style={{ justifyContent: "space-between", marginBottom: 10 }}>
              <h3 style={{ margin: 0 }}>Containers deste Lab</h3>
              <button
                type="button"
                className="btn btn-sec btn-sm"
                onClick={carregarStatusLab}
                disabled={loadingStatus}
              >
                <PxRefresh size={14} />
                {loadingStatus ? "Atualizando..." : "Atualizar status"}
              </button>
            </div>

            {!dockerDisponivel && labStatus && (
              <div className="alert error" style={{ marginBottom: 12 }}>
                {dockerInfo.detalhe || "Controle Docker indisponível fora do container da plataforma."}
              </div>
            )}

            <div className="status-grid" style={{ marginBottom: 18 }}>
              {(dockerInfo.containers || []).map((c) => (
                <div className="status-item" key={c.nome}>
                  <div className="row" style={{ gap: 10 }}>
                    <RetroLabStatusLed online={Boolean(c.ativo)} loading={Boolean(acaoEmCurso)} size={16} />
                    <div>
                      <strong>{c.nome}</strong>
                      <div style={{ fontSize: "0.78rem", color: "var(--muted)" }}>
                        {c.ativo ? "Em execução" : "Em standby (inicie pelo botão Iniciar Lab acima)"}
                      </div>
                    </div>
                  </div>
                  <span className={`badge ${c.ativo ? "ok" : "neon"}`}>
                    {c.ativo ? "Online" : "Standby"}
                  </span>
                </div>
              ))}
            </div>

            <h3>Portas do alvo (acessíveis pela VM Kali)</h3>
            <div className="status-grid" style={{ marginBottom: 18 }}>
              {(labStatus?.servicos || comoRodar.portas || []).map((s) => (
                <div className="status-item" key={s.porta}>
                  <div>
                    <strong>
                      {(labStatus?.host_kali || "127.0.0.1")}:{s.porta}
                    </strong>
                    <div style={{ fontSize: "0.8rem", color: "var(--muted)" }}>{s.nome}</div>
                  </div>
                  {labStatus ? (
                    <span className={`badge ${s.ativo ? "ok" : "neon"}`}>
                      {s.ativo ? "Ativo" : "Standby"}
                    </span>
                  ) : (
                    <span className="badge">...</span>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Aba 3: Submeter Flags */}
        {subtab === "flags" && (
          <FlagsPanel
            lab={lab}
            flagsDef={flagsDef}
            capturadasSet={capturadasSet}
            inputsFlag={inputsFlag}
            feedbacks={feedbacks}
            enviandoId={enviandoId}
            onInputChange={(flagId, val) =>
              setInputsFlag((prev) => ({ ...prev, [flagId]: val }))
            }
            onSubmitFlag={enviarFlag}
          />
        )}

        {/* Aba 4: Dicas & Comandos */}
        {subtab === "dicas" && (
          <div>
            <h3 style={{ marginTop: 0, display: "flex", alignItems: "center", gap: 8 }}>
              <RetroPixelIcon name="potion" size={20} />
              Dicas Progressivas
            </h3>
            <div className="bonus-ladder-banner">
              <strong>Escada de Bônus ao concluir (sem gabarito):</strong>{" "}
              <span className="ladder-step ok">0 dicas = +20%</span>
              <span>·</span>
              <span className="ladder-step reward">1 dica = +10%</span>
              <span>·</span>
              <span className="ladder-step muted">2+ dicas = 0%</span>
            </div>
            {(lab.dicas || []).map((dica, idx) => (
              <details
                className="dica"
                key={idx}
                onToggle={(e) => {
                  if (e.currentTarget.open) registrarUsoDica(idx);
                }}
              >
                <summary>
                  <RetroPixelIcon name={idx % 2 === 0 ? "floppy" : "scroll"} size={17} />
                  <span>Dica {idx + 1}</span>
                </summary>
                <p>{dica}</p>
              </details>
            ))}

            {(lab.comandos_dicas || []).length > 0 && (
              <div style={{ marginTop: 22 }}>
                <h3 style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <RetroPixelIcon name="terminal" size={20} />
                  Instruções de Comandos deste Lab
                </h3>
                <p style={{ color: "var(--muted)", fontSize: "0.88rem", marginTop: 0 }}>
                  Ferramentas recomendadas. O botão <strong>Copiar (Kali)</strong> já substitui{" "}
                  <code>$ALVO</code> por <code>{destinoKali}</code>.
                </p>
                <table>
                  <thead>
                    <tr>
                      <th>Ferramenta</th>
                      <th>O que faz</th>
                      <th>Parâmetros úteis</th>
                      <th style={{ width: 132, textAlign: "right" }}>Ação</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(lab.comandos_dicas || []).map((cmd, idx) => (
                      <tr key={idx}>
                        <td>
                          <code>{cmd.ferramenta}</code>
                        </td>
                        <td>{cmd.uso || cmd.objetivo}</td>
                        <td>
                          <code>{cmd.parametros}</code>
                        </td>
                        <td style={{ textAlign: "right" }}>
                          <button
                            type="button"
                            className={`btn btn-sm copy-cmd-btn ${cmdCopiadoIdx === idx ? "btn-cyan" : "btn-sec"}`}
                            onClick={() => copiarComandoKali(cmd, idx)}
                            title={`Copiar comando pronto para Kali (${destinoKali})`}
                          >
                            {cmdCopiadoIdx === idx ? <PxCheck size={13} /> : <PxCopy size={13} />}
                            {cmdCopiadoIdx === idx ? "Copiado!" : "Copiar (Kali)"}
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* Aba 5: Quiz Conceitual */}
        {subtab === "quiz" && quizDef.length > 0 && (
          <div>
            <div className="row" style={{ justifyContent: "space-between", marginBottom: 12 }}>
              <div>
                <h3 style={{ margin: "0 0 4px", display: "flex", alignItems: "center", gap: 8 }}>
                  <PxAward size={19} />
                  Quiz Conceitual &amp; Defensivo
                </h3>
                <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.88rem" }}>
                  Valide seu entendimento do cenário e acumule pontos bônus extras.
                </p>
              </div>
              <span className={`badge ${quizzesOkCount === quizDef.length ? "ok" : "reward"}`}>
                {quizzesOkCount}/{quizDef.length} concluída(s)
              </span>
            </div>

            <div className="quiz-list">
              {quizDef.map((q, qIdx) => {
                const jaOk = quizzesConcluidosSet.has(q.id);
                const fb = quizFeedbacks[q.id];
                return (
                  <div key={q.id} className={`quiz-card ${jaOk ? "is-correct" : ""}`}>
                    <div className="row" style={{ justifyContent: "space-between", marginBottom: 10 }}>
                      <strong className="quiz-question">
                        Q{qIdx + 1}. {q.pergunta}
                      </strong>
                      <span className={`badge ${jaOk ? "ok" : "reward"}`}>
                        {jaOk ? "Concluída" : `+${q.pontos || 0} pts`}
                      </span>
                    </div>

                    <div className="quiz-options">
                      {(q.opcoes || []).map((opt, optIdx) => {
                        const selecionada = fb && fb.opcaoIdx === optIdx;
                        const clsEstado = selecionada
                          ? fb.correta
                            ? "is-right"
                            : "is-wrong"
                          : "";
                        const busy = quizEnviandoId === `${q.id}:${optIdx}`;
                        return (
                          <button
                            key={optIdx}
                            type="button"
                            className={`quiz-option ${clsEstado}`}
                            disabled={Boolean(quizEnviandoId)}
                            onClick={() => handleResponderQuiz(q.id, optIdx)}
                          >
                            <span className="quiz-opt-letter">
                              {String.fromCharCode(65 + optIdx)}
                            </span>
                            <span>{busy ? "Validando..." : opt}</span>
                          </button>
                        );
                      })}
                    </div>

                    {fb && (
                      <div className={`alert ${fb.correta ? "success" : "error"}`} style={{ marginTop: 10, marginBottom: 0 }}>
                        <strong>
                          {fb.correta
                            ? fb.jaRespondido
                              ? "Correto! (Questão já pontuada anteriormente)"
                              : `Correto! +${fb.pontosGanhos} pts`
                            : "Ops, ainda não!"}
                        </strong>{" "}
                        {fb.explicacao}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Aba 6: Meu Write-up */}
        {subtab === "writeup" && (
          <div>
            <div className="row" style={{ justifyContent: "space-between", marginBottom: 10 }}>
              <div>
                <h3 style={{ margin: "0 0 4px", display: "flex", alignItems: "center", gap: 8 }}>
                  <RetroPixelIcon name="scroll" size={19} />
                  Meu Write-up Técnico (Markdown)
                </h3>
                <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.86rem" }}>
                  Documente sua metodologia, comandos usados e recomendações defensivas. Tudo que você
                  salvar aqui é exportado automaticamente no seu Portfólio Markdown!
                </p>
              </div>
              <div className="row">
                <button
                  type="button"
                  className="btn btn-sec btn-sm"
                  onClick={() => setWriteupPreview((v) => !v)}
                >
                  {writeupPreview ? "Editar Markdown" : "Pré-visualizar"}
                </button>
                <button
                  type="button"
                  className="btn btn-cyan btn-sm"
                  disabled={salvandoWriteup}
                  onClick={handleSalvarWriteup}
                >
                  <PxCheck size={14} />
                  {salvandoWriteup ? "Salvando..." : "Salvar Write-up"}
                </button>
              </div>
            </div>

            {writeupMsg.texto && (
              <div className={`alert ${writeupMsg.tipo}`} style={{ marginBottom: 12 }}>
                {writeupMsg.texto}
              </div>
            )}

            {writeupPreview ? (
              <div className="writeup-preview-box">
                {writeupTexto.trim() ? (
                  <div dangerouslySetInnerHTML={{ __html: renderMarkdown(writeupTexto) }} />
                ) : (
                  <p style={{ margin: 0, color: "var(--muted)" }}>
                    Nada escrito ainda. Alterne para "Editar Markdown" para registrar suas notas.
                  </p>
                )}
              </div>
            ) : (
              <>
                <textarea
                  className="writeup-editor"
                  rows={11}
                  placeholder={`## Resumo da investigação (${lab.codigo})\n- Ferramentas utilizadas:\n- Evidências coletadas:\n- Mitigação / Hardening recomendado:`}
                  value={writeupTexto}
                  onChange={(e) => setWriteupTexto(e.target.value)}
                />
                <div className="row" style={{ justifyContent: "space-between", marginTop: 8 }}>
                  <small style={{ color: "var(--muted)" }}>
                    {writeupTexto.length} caracteres · Suporta Markdown básico (`**negrito**`, `` `código` ``, listas).
                  </small>
                  <button
                    type="button"
                    className="btn btn-cyan btn-sm"
                    disabled={salvandoWriteup}
                    onClick={handleSalvarWriteup}
                  >
                    {salvandoWriteup ? "Salvando..." : "Salvar Write-up"}
                  </button>
                </div>
              </>
            )}
          </div>
        )}

        {/* Aba 7: Gabarito */}
        {subtab === "gabarito" && (
          <div>
            <div className="row" style={{ justifyContent: "space-between" }}>
              <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.9rem" }}>
                O gabarito fica oculto por padrão. Revelar antes de concluir aplica 70% dos pontos às
                flags ainda não capturadas.
              </p>
              <button
                type="button"
                className="btn btn-sec btn-sm"
                onClick={() => {
                  if (gabaritoVisivel) {
                    setGabaritoVisivel(false);
                  } else if (concluido || abriuGabarito) {
                    setGabaritoVisivel(true);
                  } else {
                    setConfirmarGabarito(true);
                  }
                }}
              >
                {gabaritoVisivel ? <PxEyeOff size={15} /> : <PxEye size={15} />}
                {gabaritoVisivel ? "Ocultar Gabarito" : "Revelar Gabarito"}
              </button>
            </div>
            {confirmarGabarito && !gabaritoVisivel && (
              <div className="alert error" style={{ marginTop: 12 }}>
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <span>
                    <strong>Atenção:</strong> revelar o gabarito antes de concluir remove o bônus Solo
                    (+20%) e reduz para 70% os pontos das flags restantes deste lab.
                  </span>
                  <div className="row">
                    <button
                      type="button"
                      className="btn btn-sec btn-sm"
                      onClick={() => setConfirmarGabarito(false)}
                    >
                      Cancelar
                    </button>
                    <button
                      type="button"
                      className="btn btn-danger btn-sm"
                      onClick={revelarGabaritoConfirmado}
                    >
                      Revelar mesmo assim
                    </button>
                  </div>
                </div>
              </div>
            )}
            {gabaritoVisivel && (
              <div className="spoiler-box">
                {lab.gabarito && lab.gabarito.trim() ? (
                  <div dangerouslySetInnerHTML={{ __html: renderMarkdown(lab.gabarito) }} />
                ) : (
                  <p style={{ margin: 0, color: "var(--muted)" }}>
                    Nenhum gabarito cadastrado para este cenário ainda em{" "}
                    <code>{lab.arquivo_fonte}</code>.
                  </p>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </section>
  );
}
