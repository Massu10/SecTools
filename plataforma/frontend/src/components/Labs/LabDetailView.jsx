import React, { useEffect, useState } from "react";
import {
  ArrowLeft,
  Eye,
  EyeOff,
  Flag,
  CheckCircle2,
  Terminal,
  RefreshCw,
  Copy,
  Check,
  BookOpen,
  Lightbulb,
  ShieldCheck,
  Play,
  Square,
  RotateCw,
  Container,
  ExternalLink,
  Sparkles,
  Timer,
} from "lucide-react";
import { renderMarkdown } from "../../utils/markdown";
import { api } from "../../api";
import DifficultySkulls from "../Common/DifficultySkulls";
import {
  RetroDivisionIcon,
  RetroTrackIcon,
  RetroCrownIcon,
} from "../Common/RetroIcons";
import { getDivisionMeta } from "../../utils/divisions";
import { formatarTempo } from "../../utils/achievements";
import WebTerminal from "./WebTerminal";

export default function LabDetailView({
  lab,
  usuarioAtivo,
  onBack,
  onGoLab,
  onLabAtivoChange,
  onRefreshUser,
}) {
  const [subtab, setSubtab] = useState("roteiro");
  const [gabaritoVisivel, setGabaritoVisivel] = useState(false);
  const [confirmarGabarito, setConfirmarGabarito] = useState(false);
  const [segundosMissao, setSegundosMissao] = useState(0);

  // Estado das flags
  const [inputsFlag, setInputsFlag] = useState({});
  const [feedbacks, setFeedbacks] = useState({});
  const [enviandoId, setEnviandoId] = useState("");

  // Estado do ambiente Docker do lab (1 clique)
  const [labStatus, setLabStatus] = useState(null);
  const [loadingStatus, setLoadingStatus] = useState(false);
  const [acaoEmCurso, setAcaoEmCurso] = useState("");
  const [msgAmbiente, setMsgAmbiente] = useState({ tipo: "", texto: "" });
  const [copiadoTerminal, setCopiadoTerminal] = useState(false);

  const flagsDef = lab.flags || [];
  const capturadasSet = new Set(usuarioAtivo?.flags_capturadas?.[lab.id] || []);
  const totalFlags = flagsDef.length;
  const totalCapturadas = flagsDef.filter((f) => capturadasSet.has(f.id)).length;
  const concluido = Boolean(usuarioAtivo?.labs_concluidos?.includes(lab.id));
  const pctFlags = totalFlags > 0 ? Math.round((totalCapturadas / totalFlags) * 100) : 0;
  const usouDica = Boolean((usuarioAtivo?.dicas_usadas?.[lab.id] || []).length > 0);
  const abriuGabarito = Boolean((usuarioAtivo?.gabaritos_abertos || []).includes(lab.id));
  const concluiuSemSpoiler = Boolean((usuarioAtivo?.labs_sem_spoiler || []).includes(lab.id));
  const melhorTempo = usuarioAtivo?.tempos_labs?.[lab.id] || 0;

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
    setSubtab("roteiro");
    setGabaritoVisivel(false);
    setConfirmarGabarito(false);
    setSegundosMissao(0);
    setInputsFlag({});
    setFeedbacks({});
    setMsgAmbiente({ tipo: "", texto: "" });
    carregarStatusLab();
  }, [lab.id]);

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
      const res = await api.controlarLab(lab.id, acao, forcarTroca);
      setLabStatus(res);
      onLabAtivoChange?.(res.docker);
      if ((acao === "iniciar" || acao === "reiniciar") && !res.docker?.este_lab_ativo) {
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
        await onRefreshUser();
      }
    } catch (err) {
      setFeedbacks((prev) => ({
        ...prev,
        [flagId]: { ok: false, texto: err.message },
      }));
    } finally {
      setEnviandoId("");
    }
  }

  function copiarTerminal(texto) {
    navigator.clipboard?.writeText(texto);
    setCopiadoTerminal(true);
    setTimeout(() => setCopiadoTerminal(false), 1600);
  }

  const comoRodar = lab.como_rodar || { resumo: "", portas: [], containers: [] };
  const dockerInfo = labStatus?.docker || {};
  const labOnline = Boolean(dockerInfo.este_lab_ativo);
  const outroAtivo = Boolean(dockerInfo.outro_lab_ativo);
  const dockerDisponivel = Boolean(dockerInfo.disponivel);

  return (
    <section>
      <div className="card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
          <div className="row">
            <button className="btn btn-sec btn-sm" onClick={onBack}>
              <ArrowLeft size={14} /> Todos os Labs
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
            {lab.pontos > 0 && <span className="badge accent">+{lab.pontos} pts</span>}
          </div>

          <div className="row">
            {(labOnline || melhorTempo > 0) && (
              <span className="badge timer-pill" title="Cronômetro de missão">
                <Timer size={12} />
                {concluido && melhorTempo > 0
                  ? `Recorde ${formatarTempo(melhorTempo)}`
                  : formatarTempo(segundosMissao)}
              </span>
            )}
            {concluido ? (
              <span className="badge ok" style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                <CheckCircle2 size={13} /> {concluiuSemSpoiler ? "Concluído (+20% Solo)" : "Lab Concluído"}
              </span>
            ) : (
              <>
                {!usouDica && !abriuGabarito ? (
                  <span className="badge bonus-pill" title="Conclua sem abrir dicas nem gabarito para ganhar +20% de bônus">
                    <Sparkles size={11} /> Bônus Solo +20%
                  </span>
                ) : abriuGabarito ? (
                  <span className="badge warn">Gabarito aberto (70% pts restantes)</span>
                ) : (
                  <span className="badge">Dica aberta (100% pts base)</span>
                )}
                {totalFlags > 0 && (
                  <span className="badge accent">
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
        <p style={{ marginTop: 0, color: "var(--muted)", marginBottom: 14 }}>{lab.resumo}</p>

        {/* Barra de controle 1-clique (apenas 1 lab ativo por vez) */}
        <div className={`lab-control-bar ${labOnline ? "online" : ""}`}>
          <div className="lab-control-info">
            <div className="row" style={{ gap: 8 }}>
              <span className={`status-dot ${labOnline ? "online" : "offline"}`} />
              <strong>
                {labOnline
                  ? "Este Lab está Online"
                  : outroAtivo
                    ? `Outro lab ativo: ${dockerInfo.lab_ativo_titulo}`
                    : "Ambiente em Standby"}
              </strong>
              <span className="badge">
                Alvo: {comoRodar.alvo_ip || labStatus?.host || "alvo-rede"}
              </span>
            </div>
            <small style={{ color: "var(--muted)", display: "block", marginTop: 4 }}>
              {outroAtivo
                ? "Apenas 1 laboratório pode rodar por vez. Pare o lab ativo ou clique em Trocar para iniciar este."
                : "Apenas 1 laboratório roda por vez — clique no botão para iniciar ou encerrar este ambiente."}
            </small>
          </div>

          <div className="row">
            {labOnline ? (
              <>
                {comoRodar.url_local && (
                  <a
                    href={comoRodar.url_local}
                    target="_blank"
                    rel="noreferrer"
                    className="btn btn-cyan btn-sm"
                    style={{ textDecoration: "none" }}
                  >
                    <ExternalLink size={14} />
                    Abrir Página do Lab
                  </a>
                )}
                <button
                  type="button"
                  className="btn btn-sec btn-sm"
                  onClick={() => setSubtab("terminal")}
                >
                  <Terminal size={14} />
                  Terminal Web
                </button>
                <button
                  type="button"
                  className="btn btn-sec btn-sm"
                  disabled={Boolean(acaoEmCurso)}
                  onClick={() => executarAcaoLab("reiniciar")}
                >
                  <RotateCw size={14} />
                  {acaoEmCurso === "reiniciar" ? "Reiniciando..." : "Reiniciar"}
                </button>
                <button
                  type="button"
                  className="btn btn-danger btn-sm"
                  disabled={Boolean(acaoEmCurso)}
                  onClick={() => executarAcaoLab("parar")}
                >
                  <Square size={14} />
                  {acaoEmCurso === "parar" ? "Parando..." : "Parar Lab"}
                </button>
              </>
            ) : outroAtivo ? (
              <>
                <button
                  type="button"
                  className="btn btn-sec btn-sm"
                  onClick={() => onGoLab?.(dockerInfo.lab_ativo_id)}
                >
                  Ir para lab ativo
                </button>
                <button
                  type="button"
                  className="btn btn-cyan btn-sm"
                  disabled={Boolean(acaoEmCurso) || !dockerDisponivel}
                  onClick={() => executarAcaoLab("iniciar", true)}
                >
                  <Play size={14} />
                  {acaoEmCurso === "trocar" ? "Trocando..." : "Parar outro e Iniciar este"}
                </button>
              </>
            ) : (
              <button
                type="button"
                className="btn btn-cyan"
                disabled={Boolean(acaoEmCurso) || (labStatus && !dockerDisponivel)}
                onClick={() => executarAcaoLab("iniciar")}
              >
                <Play size={15} />
                {acaoEmCurso === "iniciar" ? "Iniciando..." : "Iniciar Lab"}
              </button>
            )}
          </div>
        </div>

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
            className={`subtab ${subtab === "roteiro" ? "active" : ""}`}
            onClick={() => setSubtab("roteiro")}
          >
            <BookOpen size={14} /> Roteiro
          </button>
          <button
            className={`subtab ${subtab === "terminal" ? "active" : ""}`}
            onClick={() => setSubtab("terminal")}
          >
            <Terminal size={14} /> Terminal Web
            {labOnline && <span className="status-dot online" style={{ width: 7, height: 7 }} />}
          </button>
          <button
            className={`subtab ${subtab === "rodar" ? "active" : ""}`}
            onClick={() => setSubtab("rodar")}
          >
            <Container size={14} /> Ambiente & Portas
          </button>
          <button
            className={`subtab ${subtab === "flags" ? "active" : ""}`}
            onClick={() => setSubtab("flags")}
          >
            <Flag size={14} /> Submeter Flags
            {totalFlags > 0 && (
              <span className={`badge ${concluido ? "ok" : "accent"}`} style={{ marginLeft: 4 }}>
                {totalCapturadas}/{totalFlags}
              </span>
            )}
          </button>
          <button
            className={`subtab ${subtab === "dicas" ? "active" : ""}`}
            onClick={() => setSubtab("dicas")}
          >
            <Lightbulb size={14} /> Dicas & Comandos
          </button>
          <button
            className={`subtab ${subtab === "gabarito" ? "active" : ""}`}
            onClick={() => setSubtab("gabarito")}
          >
            <ShieldCheck size={14} /> Gabarito
          </button>
        </div>

        {/* Aba 1: Roteiro */}
        {subtab === "roteiro" && (
          <div dangerouslySetInnerHTML={{ __html: renderMarkdown(lab.conteudo) }} />
        )}

        {/* Aba Terminal Web Integrado */}
        {subtab === "terminal" && (
          <WebTerminal
            lab={lab}
            labOnline={labOnline}
            acaoEmCurso={acaoEmCurso}
            onStartLab={() => executarAcaoLab("iniciar", outroAtivo)}
          />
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
                <RefreshCw size={13} />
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
                  <div>
                    <strong>{c.nome}</strong>
                    <div style={{ fontSize: "0.78rem", color: "var(--muted)" }}>
                      {c.ativo ? "Em execução" : "Em standby (inicie pelo botão Iniciar Lab acima)"}
                    </div>
                  </div>
                  <span className={`badge ${c.ativo ? "ok" : "neon"}`}>
                    {c.ativo ? "Online" : "Standby"}
                  </span>
                </div>
              ))}
            </div>

            <h3>Portas ativas do alvo</h3>
            <div className="status-grid" style={{ marginBottom: 18 }}>
              {(labStatus?.servicos || comoRodar.portas || []).map((s) => (
                <div className="status-item" key={s.porta}>
                  <div>
                    <strong>
                      {(labStatus?.host || "alvo-rede")}:{s.porta}
                    </strong>
                    <div style={{ fontSize: "0.8rem", color: "var(--muted)" }}>{s.nome}</div>
                  </div>
                  {labStatus ? (
                    <span className={`badge ${s.ativo ? "ok" : "danger"}`}>
                      {s.ativo ? "Ativo" : "Parado"}
                    </span>
                  ) : (
                    <span className="badge">...</span>
                  )}
                </div>
              ))}
            </div>

            {comoRodar.terminal_atacante && (
              <div className="cmd-block">
                <div className="row" style={{ justifyContent: "space-between", marginBottom: 6 }}>
                  <strong style={{ fontSize: "0.85rem", color: "var(--neon-cyan)", display: "flex", alignItems: "center", gap: 6 }}>
                    <Terminal size={14} /> Abrir shell do terminal atacante (opcional)
                  </strong>
                  <button
                    type="button"
                    className="btn btn-sec btn-sm"
                    onClick={() => copiarTerminal(comoRodar.terminal_atacante)}
                  >
                    {copiadoTerminal ? <Check size={13} /> : <Copy size={13} />}
                    {copiadoTerminal ? "Copiado" : "Copiar"}
                  </button>
                </div>
                <pre style={{ margin: 0 }}>
                  <code>{comoRodar.terminal_atacante}</code>
                </pre>
              </div>
            )}
          </div>
        )}

        {/* Aba 3: Submeter Flags */}
        {subtab === "flags" && (
          <div>
            {totalFlags === 0 ? (
              <div className="alert info">
                Este cenário ainda não possui flags configuradas para validação automática. Para ativar,
                adicione os hashes SHA-256 das flags em <code>{lab.arquivo_fonte}</code>.
              </div>
            ) : (
              <>
                <p style={{ marginTop: 0, color: "var(--muted)", fontSize: "0.9rem" }}>
                  Submeta cada flag encontrada durante o laboratório. A validação é feita no servidor e, ao
                  capturar todas as flags, o lab é marcado automaticamente como <strong>Concluído</strong>.
                </p>

                <div className="flags-list">
                  {flagsDef.map((flag) => {
                    const capturada = capturadasSet.has(flag.id);
                    const fb = feedbacks[flag.id];
                    return (
                      <div className={`flag-card ${capturada ? "captured" : ""}`} key={flag.id}>
                        <div className="row" style={{ justifyContent: "space-between", marginBottom: 6 }}>
                          <strong style={{ color: capturada ? "var(--ok)" : "#fff" }}>
                            {capturada && (
                              <CheckCircle2
                                size={15}
                                style={{ verticalAlign: "middle", marginRight: 6 }}
                              />
                            )}
                            {flag.titulo}
                          </strong>
                          <span className={`badge ${capturada ? "ok" : "accent"}`}>
                            {capturada ? `Capturada (+${flag.pontos} pts)` : `+${flag.pontos} pts`}
                          </span>
                        </div>
                        <p style={{ margin: "0 0 10px", fontSize: "0.85rem", color: "var(--muted)" }}>
                          {flag.descricao}
                        </p>

                        {!capturada && (
                          <form className="flag-input-row" onSubmit={(e) => enviarFlag(e, flag.id)}>
                            <input
                              type="text"
                              placeholder="FLAG{...}"
                              value={inputsFlag[flag.id] || ""}
                              onChange={(e) =>
                                setInputsFlag((prev) => ({ ...prev, [flag.id]: e.target.value }))
                              }
                              required
                            />
                            <button
                              type="submit"
                              className="btn btn-sm"
                              disabled={enviandoId === flag.id}
                            >
                              <Flag size={14} />
                              {enviandoId === flag.id ? "Validando..." : "Verificar"}
                            </button>
                          </form>
                        )}

                        {fb && (
                          <div
                            className={`alert ${fb.ok ? "success" : "error"}`}
                            style={{ marginTop: 10, marginBottom: 0 }}
                          >
                            {fb.texto}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </>
            )}
          </div>
        )}

        {/* Aba 4: Dicas & Comandos */}
        {subtab === "dicas" && (
          <div>
            <h3 style={{ marginTop: 0 }}>Dicas Progressivas</h3>
            <p style={{ color: "var(--muted)", fontSize: "0.9rem", marginTop: 0 }}>
              Abra uma dica por vez somente quando travar. Concluir sem abrir dicas nem gabarito garante{" "}
              <strong style={{ color: "var(--ok)" }}>+20% de Bônus Sem Spoiler</strong>.
            </p>
            {(lab.dicas || []).map((dica, idx) => (
              <details
                className="dica"
                key={idx}
                onToggle={(e) => {
                  if (e.currentTarget.open) registrarUsoDica(idx);
                }}
              >
                <summary>Dica {idx + 1}</summary>
                <p>{dica}</p>
              </details>
            ))}

            {(lab.comandos_dicas || []).length > 0 && (
              <div style={{ marginTop: 22 }}>
                <h3>Instruções de Comandos deste Lab</h3>
                <p style={{ color: "var(--muted)", fontSize: "0.88rem", marginTop: 0 }}>
                  Ferramentas recomendadas para este cenário e o papel de cada parâmetro.
                </p>
                <table>
                  <thead>
                    <tr>
                      <th>Ferramenta</th>
                      <th>O que faz</th>
                      <th>Parâmetros úteis</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(lab.comandos_dicas || []).map((cmd, idx) => (
                      <tr key={idx}>
                        <td>
                          <code>{cmd.ferramenta}</code>
                        </td>
                        <td>{cmd.uso}</td>
                        <td>
                          <code>{cmd.parametros}</code>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* Aba 5: Gabarito */}
        {subtab === "gabarito" && (
          <div>
            <div className="row" style={{ justifyContent: "space-between" }}>
              <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.9rem" }}>
                O gabarito fica oculto por padrão. Revelar antes de concluir aplica 70% dos pontos às
                flags ainda não capturadas.
              </p>
              <button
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
                {gabaritoVisivel ? <EyeOff size={14} /> : <Eye size={14} />}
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
