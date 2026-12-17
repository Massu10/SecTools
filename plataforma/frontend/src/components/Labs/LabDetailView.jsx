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
} from "lucide-react";
import { renderMarkdown } from "../../utils/markdown";
import { api } from "../../api";

export default function LabDetailView({ lab, usuarioAtivo, onBack, onRefreshUser }) {
  const [subtab, setSubtab] = useState("roteiro");
  const [gabaritoVisivel, setGabaritoVisivel] = useState(false);

  // Estado das flags
  const [inputsFlag, setInputsFlag] = useState({});
  const [feedbacks, setFeedbacks] = useState({});
  const [enviandoId, setEnviandoId] = useState("");

  // Estado da aba Como Rodar
  const [labStatus, setLabStatus] = useState(null);
  const [loadingStatus, setLoadingStatus] = useState(false);
  const [copiadoIdx, setCopiadoIdx] = useState(-1);

  const flagsDef = lab.flags || [];
  const capturadasSet = new Set(usuarioAtivo?.flags_capturadas?.[lab.id] || []);
  const totalFlags = flagsDef.length;
  const totalCapturadas = flagsDef.filter((f) => capturadasSet.has(f.id)).length;
  const concluido = Boolean(usuarioAtivo?.labs_concluidos?.includes(lab.id));
  const pctFlags = totalFlags > 0 ? Math.round((totalCapturadas / totalFlags) * 100) : 0;

  useEffect(() => {
    setSubtab("roteiro");
    setGabaritoVisivel(false);
    setInputsFlag({});
    setFeedbacks({});
    setLabStatus(null);
  }, [lab.id]);

  async function carregarStatusLab() {
    setLoadingStatus(true);
    try {
      const data = await api.statusLab(lab.id);
      setLabStatus(data);
    } catch {
      setLabStatus(null);
    } finally {
      setLoadingStatus(false);
    }
  }

  useEffect(() => {
    if (subtab === "rodar" && !labStatus) {
      carregarStatusLab();
    }
  }, [subtab, lab.id]);

  async function enviarFlag(e, flagId) {
    e.preventDefault();
    if (!usuarioAtivo) return;
    const valor = (inputsFlag[flagId] || "").trim();
    if (!valor) return;

    setEnviandoId(flagId);
    try {
      const res = await api.submeterFlag(usuarioAtivo.id, lab.id, flagId, valor);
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

  function copiarComando(texto, idx) {
    navigator.clipboard?.writeText(texto);
    setCopiadoIdx(idx);
    setTimeout(() => setCopiadoIdx(-1), 1600);
  }

  const comoRodar = lab.como_rodar || { resumo: "", comandos: [], portas: [] };

  return (
    <section>
      <div className="card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
          <div className="row">
            <button className="btn btn-sec btn-sm" onClick={onBack}>
              <ArrowLeft size={14} /> Todos os Labs
            </button>
            <span className="badge neon">{lab.codigo || lab.modo}</span>
            <span className="badge">{lab.modo}</span>
            {lab.pontos > 0 && <span className="badge accent">+{lab.pontos} pts</span>}
          </div>

          <div className="row">
            {concluido ? (
              <span className="badge ok" style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                <CheckCircle2 size={13} /> Lab Concluído
              </span>
            ) : totalFlags > 0 ? (
              <span className="badge accent">
                {totalCapturadas}/{totalFlags} flags ({pctFlags}%)
              </span>
            ) : (
              <span className="badge warn">Sem flags cadastradas</span>
            )}
          </div>
        </div>

        <h1 style={{ marginBottom: 6 }}>{lab.titulo}</h1>
        <p style={{ marginTop: 0, color: "var(--muted)", marginBottom: 16 }}>{lab.resumo}</p>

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
            className={`subtab ${subtab === "rodar" ? "active" : ""}`}
            onClick={() => setSubtab("rodar")}
          >
            <Terminal size={14} /> Como Rodar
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
            <Lightbulb size={14} /> Dicas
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

        {/* Aba 2: Como Rodar */}
        {subtab === "rodar" && (
          <div>
            <p style={{ marginTop: 0, color: "var(--muted)" }}>{comoRodar.resumo}</p>

            {(comoRodar.comandos || []).map((cmd, idx) => (
              <div className="cmd-block" key={idx}>
                <div className="row" style={{ justifyContent: "space-between", marginBottom: 6 }}>
                  <strong style={{ fontSize: "0.86rem", color: "var(--neon-cyan)" }}>
                    {cmd.titulo}
                  </strong>
                  <button
                    type="button"
                    className="btn btn-sec btn-sm"
                    onClick={() => copiarComando(cmd.codigo, idx)}
                  >
                    {copiadoIdx === idx ? <Check size={13} /> : <Copy size={13} />}
                    {copiadoIdx === idx ? "Copiado" : "Copiar"}
                  </button>
                </div>
                <pre style={{ margin: 0 }}>
                  <code>{cmd.codigo}</code>
                </pre>
              </div>
            ))}

            <div className="row" style={{ justifyContent: "space-between", marginTop: 18 }}>
              <h3 style={{ margin: 0 }}>Portas deste laboratório</h3>
              <button
                type="button"
                className="btn btn-sec btn-sm"
                onClick={carregarStatusLab}
                disabled={loadingStatus}
              >
                <RefreshCw size={13} />
                {loadingStatus ? "Verificando..." : "Verificar portas"}
              </button>
            </div>

            <div className="status-grid">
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
          </div>
        )}

        {/* Aba 3: Submeter Flags */}
        {subtab === "flags" && (
          <div>
            {totalFlags === 0 ? (
              <div className="alert info">
                Este cenário ainda não possui flags configuradas para validação automática. Para ativar,
                crie o arquivo <code>labs/{lab.flags_caminho}</code> contendo os hashes SHA-256 das flags
                deste laboratório.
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

        {/* Aba 4: Dicas */}
        {subtab === "dicas" && (
          <div>
            <p style={{ color: "var(--muted)", fontSize: "0.9rem", marginTop: 0 }}>
              Abra uma dica por vez somente quando travar em alguma etapa.
            </p>
            {(lab.dicas || []).map((dica, idx) => (
              <details className="dica" key={idx}>
                <summary>Dica {idx + 1}</summary>
                <p>{dica}</p>
              </details>
            ))}
          </div>
        )}

        {/* Aba 5: Gabarito */}
        {subtab === "gabarito" && (
          <div>
            <div className="row" style={{ justifyContent: "space-between" }}>
              <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.9rem" }}>
                O gabarito fica oculto por padrão para evitar spoilers.
              </p>
              <button
                className="btn btn-sec btn-sm"
                onClick={() => setGabaritoVisivel((v) => !v)}
              >
                {gabaritoVisivel ? <EyeOff size={14} /> : <Eye size={14} />}
                {gabaritoVisivel ? "Ocultar Gabarito" : "Revelar Gabarito"}
              </button>
            </div>
            {gabaritoVisivel && (
              <div className="spoiler-box">
                {lab.gabarito && lab.gabarito.trim() ? (
                  <div dangerouslySetInnerHTML={{ __html: renderMarkdown(lab.gabarito) }} />
                ) : (
                  <p style={{ margin: 0, color: "var(--muted)" }}>
                    Nenhum arquivo <code>labs/{lab.gabarito_caminho}</code> encontrado para este cenário
                    ainda.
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
