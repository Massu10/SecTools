import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  PxAward,
  PxCheck,
  PxCheckCircle,
  PxClose,
  PxCopy,
  PxMedal,
  PxPlay,
  PxPrinter,
  PxRefresh,
  PxSearch,
  PxShield,
  PxSparkles,
  PxTimer,
} from "../Common/PixelUiIcons";
import AmanhecerIcon from "../Common/AmanhecerIcon";
import { RetroDivisionIcon, RetroPixelIcon } from "../Common/RetroIcons";
import { api } from "../../api";
import { getDivisionMeta } from "../../utils/divisions";
import { formatarTempo } from "../../utils/achievements";
import { playBossClearSound, playErrorSound, playFlagSound } from "../../utils/arcadeFx";
import { formatarDataCertificado, imprimirCertificado } from "../../utils/certificatePrint";

function formatarCronometro(segundos) {
  const s = Math.max(0, Math.floor(Number(segundos) || 0));
  const m = Math.floor(s / 60);
  const r = s % 60;
  return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
}

function OfficialCertificateCard({ cert, usuarioAtual, onCopyCode, codigoCopiado, onClose }) {
  if (!cert) return null;
  const operador = cert.apelido || usuarioAtual?.apelido || "operador";
  const copiado = codigoCopiado === cert.codigo_verificacao;

  return (
    <div className="certificate-card" style={{ "--cert-accent": cert.cor || "#05D9E8" }}>
      <div className="certificate-top-bar">
        <div className="row" style={{ gap: 10 }}>
          <AmanhecerIcon size={34} />
          <div>
            <div className="certificate-eyebrow">CERTIFICADO OFICIAL · AMANHECER LABS</div>
            <small style={{ color: "var(--muted)" }}>
              Proficiência Prática Validada por Exame Cronometrado Sem Dicas
            </small>
          </div>
        </div>
        {onClose && (
          <button
            type="button"
            className="icon-btn"
            onClick={onClose}
            title="Fechar pré-visualização"
            aria-label="Fechar pré-visualização"
          >
            <PxClose size={15} />
          </button>
        )}
      </div>

      <div className="certificate-body">
        <div className="certificate-seal-row">
          <span
            className="badge"
            style={{
              color: cert.cor || "var(--info)",
              borderColor: cert.cor || "var(--info)",
              background: "rgba(5, 217, 232, 0.1)",
            }}
          >
            <PxMedal size={13} /> {cert.badge || "CERTIFICADO"}
          </span>
          <span className="badge ok">
            <PxCheckCircle size={13} /> Aprovado · {cert.nota_percentual}%
          </span>
        </div>

        <p className="certificate-label">Concedido oficialmente ao operador</p>
        <h2 className="certificate-operator">@{operador}</h2>
        <p className="certificate-career">{cert.carreira_titulo}</p>

        <div className="certificate-meta-grid">
          <div className="certificate-meta-item">
            <small>Aproveitamento</small>
            <strong>
              {cert.nota_percentual}% ({cert.acertos}/{cert.total_questoes})
            </strong>
          </div>
          <div className="certificate-meta-item">
            <small>Data de Emissão</small>
            <strong>{formatarDataCertificado(cert.emitido_em)}</strong>
          </div>
          <div className="certificate-meta-item">
            <small>Código de Verificação</small>
            <strong className="certificate-code">{cert.codigo_verificacao}</strong>
          </div>
        </div>

        <div className="certificate-signature-box">
          <small>ASSINATURA CRIPTOGRÁFICA SHA-256</small>
          <code>{cert.sha256_assinatura || "—"}</code>
        </div>
      </div>

      <div className="certificate-actions">
        <button
          type="button"
          className="btn btn-cyan btn-sm"
          onClick={() => imprimirCertificado(cert, usuarioAtual)}
        >
          <PxPrinter size={15} /> Imprimir / Salvar PDF
        </button>
        <button
          type="button"
          className={`btn btn-sm ${copiado ? "btn-purple" : "btn-sec"}`}
          onClick={() => onCopyCode?.(cert.codigo_verificacao)}
        >
          {copiado ? <PxCheck size={14} /> : <PxCopy size={14} />}
          {copiado ? "Código Copiado!" : "Copiar Código de Verificação"}
        </button>
      </div>
    </div>
  );
}

export default function ExamView({
  usuarioAtual,
  catalogo,
  onUsuarioAtualizado,
  onToast,
}) {
  const carreiras = catalogo?.carreiras || [];
  const certificadosUsuario = usuarioAtual?.certificados || [];
  const historicoExames = usuarioAtual?.exames_historico || [];
  const somAtivo = usuarioAtual?.som_ativo !== false;

  const [fase, setFase] = useState("lobby"); // lobby | ativo | resultado
  const [exameAtual, setExameAtual] = useState(null);
  const [questaoIdx, setQuestaoIdx] = useState(0);
  const [respostas, setRespostas] = useState({});
  const [segundosRestantes, setSegundosRestantes] = useState(0);
  const [iniciandoCarreiraId, setIniciandoCarreiraId] = useState("");
  const [submetendo, setSubmetendo] = useState(false);
  const [confirmarEntrega, setConfirmarEntrega] = useState(false);
  const [confirmarAbandono, setConfirmarAbandono] = useState(false);
  const [erro, setErro] = useState("");
  const [resultado, setResultado] = useState(null);
  const [certPreview, setCertPreview] = useState(null);
  const [codigoCopiado, setCodigoCopiado] = useState("");

  // Verificação pública/ao vivo de autenticidade
  const [codigoBusca, setCodigoBusca] = useState("");
  const [verificando, setVerificando] = useState(false);
  const [verificacaoRes, setVerificacaoRes] = useState(null);
  const [verificacaoErro, setVerificacaoErro] = useState("");

  const respostasRef = useRef(respostas);
  const exameRef = useRef(exameAtual);
  const submetidoRef = useRef(false);

  useEffect(() => {
    respostasRef.current = respostas;
  }, [respostas]);

  useEffect(() => {
    exameRef.current = exameAtual;
  }, [exameAtual]);

  const certsPorCarreira = useMemo(() => {
    const mapa = new Map();
    certificadosUsuario.forEach((c) => {
      if (c?.carreira_id) mapa.set(c.carreira_id, c);
    });
    return mapa;
  }, [certificadosUsuario]);

  const copiarCodigo = useCallback(
    (codigo) => {
      if (!codigo) return;
      navigator.clipboard?.writeText(codigo);
      setCodigoCopiado(codigo);
      onToast?.({
        tipo: "flag",
        titulo: "CÓDIGO COPIADO!",
        detalhe: `Código ${codigo} copiado para a área de transferência.`,
      });
      setTimeout(() => {
        setCodigoCopiado((prev) => (prev === codigo ? "" : prev));
      }, 1800);
    },
    [onToast]
  );

  const entregarProva = useCallback(
    async (autoPorTempo = false) => {
      const ex = exameRef.current;
      if (!ex || !usuarioAtual?.id || submetidoRef.current) return;
      submetidoRef.current = true;
      setSubmetendo(true);
      setConfirmarEntrega(false);
      setConfirmarAbandono(false);
      setErro("");

      try {
        const res = await api.submeterExame(
          usuarioAtual.id,
          ex.exam_id,
          respostasRef.current
        );
        setResultado({ ...res, autoPorTempo, carreira_titulo: ex.carreira_titulo, carreira_id: ex.carreira_id });
        setFase("resultado");
        if (res.usuario) {
          onUsuarioAtualizado?.(res.usuario);
        }
        if (res.aprovado) {
          playBossClearSound(somAtivo);
          onToast?.({
            tipo: "boss",
            titulo: "CERTIFICAÇÃO CONQUISTADA!",
            detalhe:
              Number(res.pontos_ganhos || 0) > 0
                ? `${ex.carreira_titulo} aprovado com ${res.nota_percentual}% (+${res.pontos_ganhos} XP)!`
                : `${ex.carreira_titulo} aprovado com ${res.nota_percentual}%!`,
          });
        } else {
          playErrorSound(somAtivo);
          onToast?.({
            tipo: "daily",
            titulo: autoPorTempo ? "TEMPO ESGOTADO" : "EXAME ENCERRADO",
            detalhe: `Nota ${res.nota_percentual}% (mínimo ${res.nota_minima}%). Questões erradas foram enviadas aos Flashcards SRS.`,
          });
        }
      } catch (err) {
        submetidoRef.current = false;
        setErro(err.message || "Erro ao submeter exame.");
      } finally {
        setSubmetendo(false);
      }
    },
    [usuarioAtual?.id, onUsuarioAtualizado, onToast, somAtivo]
  );

  // Cronômetro regressivo ao vivo (auto-submete ao zerar)
  useEffect(() => {
    if (fase !== "ativo" || !exameAtual) return undefined;
    if (segundosRestantes <= 0) {
      entregarProva(true);
      return undefined;
    }
    const id = setInterval(() => {
      setSegundosRestantes((prev) => (prev <= 1 ? 0 : prev - 1));
    }, 1000);
    return () => clearInterval(id);
  }, [fase, exameAtual, segundosRestantes <= 0, entregarProva]);

  async function handleIniciarExame(carreiraId) {
    if (!usuarioAtual?.id || iniciandoCarreiraId) return;
    setIniciandoCarreiraId(carreiraId);
    setErro("");
    setCertPreview(null);
    setResultado(null);
    try {
      const ex = await api.iniciarExame(usuarioAtual.id, carreiraId, 12);
      submetidoRef.current = false;
      setExameAtual(ex);
      setRespostas({});
      setQuestaoIdx(0);
      setSegundosRestantes(Number(ex.duracao_segundos || 900));
      setConfirmarEntrega(false);
      setConfirmarAbandono(false);
      setFase("ativo");
      playFlagSound(somAtivo);
    } catch (err) {
      setErro(err.message || "Não foi possível iniciar o exame desta carreira.");
    } finally {
      setIniciandoCarreiraId("");
    }
  }

  function selecionarOpcao(cardId, optIdx) {
    if (submetendo) return;
    setRespostas((prev) => ({ ...prev, [cardId]: optIdx }));
    setConfirmarEntrega(false);
  }

  function solicitarEntrega() {
    if (!exameAtual || submetendo) return;
    const total = (exameAtual.questoes || []).length;
    const respondidas = Object.keys(respostas).length;
    if (respondidas < total && !confirmarEntrega) {
      setConfirmarEntrega(true);
      return;
    }
    entregarProva(false);
  }

  function voltarLobby() {
    submetidoRef.current = false;
    setFase("lobby");
    setExameAtual(null);
    setRespostas({});
    setConfirmarEntrega(false);
    setConfirmarAbandono(false);
    setErro("");
  }

  async function handleVerificarCertificado(e) {
    e.preventDefault();
    const limpo = codigoBusca.trim().toUpperCase();
    if (!limpo || verificando) return;
    setVerificando(true);
    setVerificacaoRes(null);
    setVerificacaoErro("");
    try {
      const res = await api.verificarCertificado(limpo);
      setVerificacaoRes(res);
    } catch (err) {
      setVerificacaoErro(err.message || "Certificado não encontrado para o código informado.");
    } finally {
      setVerificando(false);
    }
  }

  // ==================== FASE 2: EXAME EM ANDAMENTO ====================
  if (fase === "ativo" && exameAtual) {
    const questoes = exameAtual.questoes || [];
    const total = questoes.length;
    const atual = questoes[questaoIdx] || questoes[0];
    const respondidas = Object.keys(respostas).length;
    const pctRespondidas = total > 0 ? Math.round((respondidas / total) * 100) : 0;
    const faltam = Math.max(0, total - respondidas);
    const timerClass =
      segundosRestantes <= 60 ? "is-critical" : segundosRestantes <= 180 ? "is-warn" : "";

    return (
      <section className="exam-view">
        <div className="card exam-hud-bar" style={{ borderTop: `4px solid ${exameAtual.cor || "var(--info)"}` }}>
          <div className="row" style={{ justifyContent: "space-between", alignItems: "center", gap: 14 }}>
            <div>
              <div className="row" style={{ gap: 8, marginBottom: 4 }}>
                <span
                  className="badge"
                  style={{
                    color: exameAtual.cor || "var(--info)",
                    borderColor: exameAtual.cor || "var(--info)",
                  }}
                >
                  {exameAtual.badge || "EXAME OFICIAL"}
                </span>
                <span className="badge warn">Sem Dicas · Nota mín. {exameAtual.nota_minima}%</span>
              </div>
              <h2 style={{ margin: 0 }}>{exameAtual.carreira_titulo}</h2>
            </div>

            <div className="row" style={{ gap: 10 }}>
              <div className={`exam-timer ${timerClass}`} role="timer" aria-live="polite">
                <PxTimer size={18} />
                <span>{formatarCronometro(segundosRestantes)}</span>
              </div>
              <button
                type="button"
                className="btn btn-cyan btn-sm"
                disabled={submetendo}
                onClick={solicitarEntrega}
              >
                <PxCheckCircle size={15} />
                {submetendo ? "Corrigindo..." : "Entregar Prova"}
              </button>
            </div>
          </div>

          <div className="exam-progress-row">
            <small style={{ color: "var(--muted)" }}>
              Respondidas: <strong>{respondidas}/{total}</strong> ({pctRespondidas}%)
            </small>
            <small style={{ color: "var(--muted)" }}>
              Questão <strong>{questaoIdx + 1}</strong> de <strong>{total}</strong>
            </small>
          </div>
          <div className="progress-bar" style={{ margin: "6px 0 12px" }}>
            <div className="progress-fill" style={{ width: `${pctRespondidas}%` }} />
          </div>

          <div className="exam-nav-pills" role="navigation" aria-label="Navegação entre questões">
            {questoes.map((q, idx) => {
              const marcada = respostas[q.card_id] !== undefined;
              const isAtual = idx === questaoIdx;
              return (
                <button
                  key={q.card_id}
                  type="button"
                  className={`exam-nav-pill ${marcada ? "is-answered" : ""} ${isAtual ? "is-current" : ""}`}
                  onClick={() => setQuestaoIdx(idx)}
                  title={`Questão ${idx + 1}${marcada ? " (respondida)" : " (em branco)"}`}
                >
                  {idx + 1}
                </button>
              );
            })}
          </div>
        </div>

        {erro && <div className="alert error">{erro}</div>}

        {confirmarEntrega && (
          <div className="alert warn" style={{ marginBottom: 16 }}>
            <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
              <span>
                <strong>Atenção:</strong> você ainda tem <strong>{faltam} questão(ões)</strong> sem
                resposta. Deseja entregar a prova agora?
              </span>
              <div className="row">
                <button
                  type="button"
                  className="btn btn-sec btn-sm"
                  onClick={() => setConfirmarEntrega(false)}
                >
                  Continuar Respondendo
                </button>
                <button
                  type="button"
                  className="btn btn-cyan btn-sm"
                  disabled={submetendo}
                  onClick={() => entregarProva(false)}
                >
                  Confirmar Entrega
                </button>
              </div>
            </div>
          </div>
        )}

        {confirmarAbandono && (
          <div className="alert error" style={{ marginBottom: 16 }}>
            <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
              <span>
                Abandonar este exame descarta a tentativa atual sem gerar nota. Confirmar?
              </span>
              <div className="row">
                <button
                  type="button"
                  className="btn btn-sec btn-sm"
                  onClick={() => setConfirmarAbandono(false)}
                >
                  Voltar à Prova
                </button>
                <button type="button" className="btn btn-danger btn-sm" onClick={voltarLobby}>
                  Abandonar Exame
                </button>
              </div>
            </div>
          </div>
        )}

        {atual && (
          <div className="card exam-question-card">
            <div className="row" style={{ justifyContent: "space-between", marginBottom: 12 }}>
              <div className="row" style={{ gap: 8 }}>
                <span className="badge neon">Questão {questaoIdx + 1}/{total}</span>
                <span className={`badge team-${atual.equipe || "red"}`}>
                  <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                    <RetroDivisionIcon id={atual.equipe || "red"} size={13} />
                    {getDivisionMeta(atual.equipe).short}
                  </span>
                </span>
              </div>
              <small style={{ color: "var(--muted)" }}>Cenário: {atual.lab_titulo}</small>
            </div>

            <h3 className="exam-question-stem">{atual.pergunta}</h3>

            <div className="quiz-options">
              {(atual.opcoes || []).map((opt, optIdx) => {
                const selecionada = respostas[atual.card_id] === optIdx;
                return (
                  <button
                    key={optIdx}
                    type="button"
                    className={`quiz-option exam-option ${selecionada ? "is-selected" : ""}`}
                    onClick={() => selecionarOpcao(atual.card_id, optIdx)}
                  >
                    <span className="quiz-opt-letter">{String.fromCharCode(65 + optIdx)}</span>
                    <span>{opt}</span>
                  </button>
                );
              })}
            </div>

            <div className="exam-question-footer">
              <button
                type="button"
                className="btn btn-sec btn-sm"
                onClick={() => setConfirmarAbandono(true)}
              >
                Abandonar
              </button>

              <div className="row" style={{ gap: 8 }}>
                <button
                  type="button"
                  className="btn btn-sec btn-sm"
                  disabled={questaoIdx <= 0}
                  onClick={() => setQuestaoIdx((i) => Math.max(0, i - 1))}
                >
                  ← Anterior
                </button>
                {questaoIdx < total - 1 ? (
                  <button
                    type="button"
                    className="btn btn-cyan btn-sm"
                    onClick={() => setQuestaoIdx((i) => Math.min(total - 1, i + 1))}
                  >
                    Próxima →
                  </button>
                ) : (
                  <button
                    type="button"
                    className="btn btn-cyan btn-sm"
                    disabled={submetendo}
                    onClick={solicitarEntrega}
                  >
                    <PxCheckCircle size={15} />
                    {submetendo ? "Corrigindo..." : "Entregar Prova"}
                  </button>
                )}
              </div>
            </div>
          </div>
        )}
      </section>
    );
  }

  // ==================== FASE 3: RESULTADO PÓS-PROVA ====================
  if (fase === "resultado" && resultado) {
    const aprovado = Boolean(resultado.aprovado);
    const revisao = resultado.revisao || [];

    return (
      <section className="exam-view">
        <div className={`card exam-result-banner ${aprovado ? "is-pass" : "is-fail"}`}>
          <div className="row" style={{ justifyContent: "space-between", alignItems: "center", gap: 16 }}>
            <div>
              <div className="row" style={{ gap: 8, marginBottom: 8 }}>
                <span className={`badge ${aprovado ? "ok" : "boss"}`} style={{ fontSize: "0.84rem" }}>
                  {aprovado ? "✓ APROVADO NO EXAME" : "✕ REPROVADO — TENTE NOVAMENTE"}
                </span>
                {resultado.tempo_estourado && (
                  <span className="badge warn">Tempo Limite Excedido</span>
                )}
                {Number(resultado.pontos_ganhos || 0) > 0 && (
                  <span className="badge reward">
                    <PxSparkles size={13} /> +{resultado.pontos_ganhos} XP Bônus
                  </span>
                )}
              </div>
              <h1 style={{ margin: "0 0 6px" }}>{resultado.carreira_titulo}</h1>
              <p style={{ margin: 0, color: "var(--muted)" }}>
                Você acertou <strong>{resultado.acertos}/{resultado.total_questoes}</strong> questões
                em <strong>{formatarTempo(resultado.tempo_segundos || 0)}</strong> (nota mínima:{" "}
                <strong>{resultado.nota_minima}%</strong>).
                {!aprovado &&
                  " As questões incorretas foram priorizadas automaticamente na sua fila de Flashcards SRS."}
              </p>
            </div>

            <div className={`exam-score-dial ${aprovado ? "is-pass" : "is-fail"}`}>
              <b>{resultado.nota_percentual}%</b>
              <small>Nota Final</small>
            </div>
          </div>

          <div className="row" style={{ marginTop: 16 }}>
            <button type="button" className="btn btn-sec btn-sm" onClick={voltarLobby}>
              ← Voltar às Certificações
            </button>
            <button
              type="button"
              className="btn btn-cyan btn-sm"
              disabled={Boolean(iniciandoCarreiraId)}
              onClick={() => handleIniciarExame(resultado.carreira_id)}
            >
              <PxRefresh size={14} /> Refazer este Simulado
            </button>
          </div>
        </div>

        {aprovado && resultado.certificado && (
          <OfficialCertificateCard
            cert={resultado.certificado}
            usuarioAtual={usuarioAtual}
            onCopyCode={copiarCodigo}
            codigoCopiado={codigoCopiado}
          />
        )}

        <div className="card">
          <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
            <h2 style={{ margin: 0, display: "flex", alignItems: "center", gap: 8 }}>
              <PxShield size={18} />
              Revisão Questão a Questão ({resultado.acertos}/{resultado.total_questoes})
            </h2>
            <span className="badge accent">Gabarito Defensivo Comentado</span>
          </div>

          <div className="exam-review-list">
            {revisao.map((item, idx) => (
              <div
                key={item.card_id || idx}
                className={`exam-review-item ${item.acertou ? "is-right" : "is-wrong"}`}
              >
                <div className="row" style={{ justifyContent: "space-between", marginBottom: 6 }}>
                  <span className={`badge ${item.acertou ? "ok" : "boss"}`}>
                    Q{idx + 1} · {item.acertou ? "Correta" : "Incorreta"}
                  </span>
                  <small style={{ color: "var(--muted)" }}>{item.lab_titulo}</small>
                </div>
                <strong style={{ display: "block", marginBottom: 8 }}>{item.pergunta}</strong>
                <div className="exam-review-answer">
                  <span style={{ color: "var(--primary)" }}>Resposta correta:</span>{" "}
                  <strong>{item.resposta_texto}</strong>
                  {item.escolhida === null || item.escolhida === undefined ? (
                    <span className="badge warn" style={{ marginLeft: 8 }}>
                      Em branco
                    </span>
                  ) : null}
                </div>
                {item.explicacao && (
                  <p className="exam-review-expl">
                    <strong>Explicação defensiva:</strong> {item.explicacao}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>
    );
  }

  // ==================== FASE 1: LOBBY DE CERTIFICAÇÕES ====================
  return (
    <section className="exam-view">
      <div className="hero">
        <div style={{ flex: 1, minWidth: 260 }}>
          <h1 style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <RetroPixelIcon name="trophy" size={26} />
            Simulados &amp; Certificações Oficiais
          </h1>
          <p>
            Prove seu domínio em exames cronometrados sem dicas (<strong>15 minutos · 12 questões</strong>).
            Aprovação (≥ 75%) emite Certificado Oficial com código verificável{" "}
            <code>AMNH-XXXX-XXXX-XXXX</code> e assinatura SHA-256.
          </p>
          <div className="row" style={{ marginTop: 12 }}>
            <span className="badge neon">4 Trilhas de Carreira</span>
            <span className="badge reward">+300 XP na 1ª aprovação por carreira</span>
            <span className="badge ok">Impressão / PDF pronto</span>
          </div>
        </div>

        <div className="stats-row">
          <div className="stat-pill">
            <b>
              {certificadosUsuario.length}/{carreiras.length || 4}
            </b>
            <small>Certificados</small>
          </div>
          <div className="stat-pill">
            <b>{historicoExames.length}</b>
            <small>Tentativas</small>
          </div>
          <div className="stat-pill">
            <b>75%</b>
            <small>Nota Mín.</small>
          </div>
        </div>
      </div>

      {erro && <div className="alert error">{erro}</div>}

      {certPreview && (
        <OfficialCertificateCard
          cert={certPreview}
          usuarioAtual={usuarioAtual}
          onCopyCode={copiarCodigo}
          codigoCopiado={codigoCopiado}
          onClose={() => setCertPreview(null)}
        />
      )}

      <div className="exam-careers-grid">
        {carreiras.map((carreira) => {
          const cert = certsPorCarreira.get(carreira.id);
          const iniciando = iniciandoCarreiraId === carreira.id;
          return (
            <div
              key={carreira.id}
              className={`card exam-career-card ${cert ? "is-certified" : ""}`}
              style={{ borderTop: `4px solid ${carreira.cor || "var(--info)"}`, marginBottom: 0 }}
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
                    <PxMedal size={12} /> {carreira.badge || "Carreira"}
                  </span>
                  <h3 style={{ margin: "6px 0 6px" }}>{carreira.titulo}</h3>
                </div>
                {cert ? (
                  <span className="badge ok">
                    <PxCheckCircle size={12} /> Certificado ({cert.nota_percentual}%)
                  </span>
                ) : (
                  <span className="badge accent">Não certificado</span>
                )}
              </div>

              <p className="career-desc" style={{ marginBottom: 14 }}>
                {carreira.descricao}
              </p>

              <div className="row" style={{ gap: 8, marginBottom: 14 }}>
                <span className="fw-chip fw-cert">15 min · 12 questões</span>
                <span className="fw-chip fw-mitre">
                  {(carreira.trilhas || []).length} trilhas avaliadas
                </span>
                <span className="fw-chip fw-owasp">Sem Dicas</span>
              </div>

              {cert && (
                <div className="exam-owned-cert-strip">
                  <div>
                    <small style={{ color: "var(--muted)", display: "block" }}>
                      Código de Verificação
                    </small>
                    <code className="certificate-code">{cert.codigo_verificacao}</code>
                  </div>
                  <button
                    type="button"
                    className="btn btn-purple btn-sm"
                    onClick={() => setCertPreview(cert)}
                  >
                    <PxPrinter size={14} /> Ver / Imprimir Certificado
                  </button>
                </div>
              )}

              <div className="row" style={{ marginTop: "auto", paddingTop: 10 }}>
                <button
                  type="button"
                  className={`btn ${cert ? "btn-sec" : "btn-cyan"} btn-sm`}
                  style={{ width: "100%", justifyContent: "center" }}
                  disabled={Boolean(iniciandoCarreiraId)}
                  onClick={() => handleIniciarExame(carreira.id)}
                >
                  <PxPlay size={14} />
                  {iniciando
                    ? "Gerando Prova Cronometrada..."
                    : cert
                      ? "Refazer Exame Cronometrado (15 min · 12 questões)"
                      : "Iniciar Exame Cronometrado (15 min · 12 questões · Sem Dicas)"}
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {historicoExames.length > 0 && (
        <div className="card" style={{ marginTop: 20 }}>
          <h2 style={{ marginTop: 0, display: "flex", alignItems: "center", gap: 8 }}>
            <PxAward size={18} />
            Histórico Recente de Simulados
          </h2>
          <table>
            <thead>
              <tr>
                <th>Carreira</th>
                <th>Resultado</th>
                <th>Nota</th>
                <th>Tempo</th>
                <th>Data</th>
              </tr>
            </thead>
            <tbody>
              {historicoExames.slice(0, 6).map((h, i) => (
                <tr key={`${h.carreira_id}-${h.realizado_em}-${i}`}>
                  <td>{h.carreira_titulo}</td>
                  <td>
                    <span className={`badge ${h.aprovado ? "ok" : "boss"}`}>
                      {h.aprovado ? "Aprovado" : "Reprovado"}
                    </span>
                  </td>
                  <td>
                    <strong>{h.nota_percentual}%</strong> ({h.acertos}/{h.total_questoes})
                  </td>
                  <td>{formatarTempo(h.tempo_segundos || 0)}</td>
                  <td>{formatarDataCertificado(h.realizado_em)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Seção Inferior: Verificar Autenticidade de Certificado */}
      <div className="card exam-verify-card" style={{ marginTop: 20 }}>
        <h2 style={{ marginTop: 0, display: "flex", alignItems: "center", gap: 8 }}>
          <PxShield size={18} />
          Verificar Autenticidade de Certificado
        </h2>
        <p style={{ marginTop: 0, color: "var(--muted)", fontSize: "0.88rem" }}>
          Informe qualquer código <code>AMNH-XXXX-XXXX-XXXX</code> emitido nesta plataforma para
          validar autenticidade, operador e assinatura criptográfica SHA-256 ao vivo.
        </p>

        <form className="exam-verify-form" onSubmit={handleVerificarCertificado}>
          <div className="kali-search-input-wrap" style={{ flex: 1 }}>
            <PxSearch size={16} color="var(--info)" />
            <input
              type="text"
              value={codigoBusca}
              onChange={(e) => setCodigoBusca(e.target.value)}
              placeholder="Digite o código (ex: AMNH-A1B2-C3D4-E5F6)..."
              aria-label="Código do certificado para verificação"
            />
          </div>
          <button
            type="submit"
            className="btn btn-cyan btn-sm"
            disabled={verificando || !codigoBusca.trim()}
          >
            <PxCheckCircle size={15} />
            {verificando ? "Verificando..." : "Verificar Autenticidade"}
          </button>
        </form>

        {verificacaoErro && (
          <div className="alert error" style={{ marginTop: 12, marginBottom: 0 }}>
            {verificacaoErro}
          </div>
        )}

        {verificacaoRes?.valido && verificacaoRes.certificado && (
          <div className="exam-verify-result">
            <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}>
              <span className="badge ok">
                <PxCheckCircle size={13} /> Certificado Autêntico &amp; Válido
              </span>
              <code className="certificate-code">
                {verificacaoRes.certificado.codigo_verificacao}
              </code>
            </div>
            <div className="exam-verify-grid">
              <div>
                <small>Operador</small>
                <strong>
                  @{verificacaoRes.operador} ({verificacaoRes.nivel || "Operador"})
                </strong>
              </div>
              <div>
                <small>Certificação</small>
                <strong>{verificacaoRes.certificado.carreira_titulo}</strong>
              </div>
              <div>
                <small>Nota &amp; Emissão</small>
                <strong>
                  {verificacaoRes.certificado.nota_percentual}% ·{" "}
                  {formatarDataCertificado(verificacaoRes.certificado.emitido_em)}
                </strong>
              </div>
            </div>
            <div style={{ marginTop: 8, fontSize: "0.76rem", color: "var(--muted)" }}>
              SHA-256: <code style={{ color: "var(--info)" }}>{verificacaoRes.certificado.sha256_assinatura}</code>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
