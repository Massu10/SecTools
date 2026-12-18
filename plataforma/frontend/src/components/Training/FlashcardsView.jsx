import React, { useCallback, useEffect, useState } from "react";
import {
  PxCheckCircle,
  PxEye,
  PxRefresh,
  PxSparkles,
} from "../Common/PixelUiIcons";
import { RetroDivisionIcon, RetroPixelIcon } from "../Common/RetroIcons";
import { api } from "../../api";
import { DIVISIONS, getDivisionMeta } from "../../utils/divisions";
import { playErrorSound, playFlagSound } from "../../utils/arcadeFx";

const PRIORIDADE_BADGE = {
  revisao_urgente: { cls: "boss", label: "⚠ Revisão Urgente (Erro Recente)" },
  revisao_devida: { cls: "warn", label: "⏰ Revisão Devida Hoje" },
  novo: { cls: "neon", label: "✦ Novo Card" },
};

const SRS_BUTTONS = [
  { qualidade: 0, label: "Errei (0)", sub: "Reinicia · 0 XP", cls: "srs-btn-again" },
  { qualidade: 3, label: "Difícil (3)", sub: "+5 XP", cls: "srs-btn-hard" },
  { qualidade: 4, label: "Bom (4)", sub: "+5 XP", cls: "srs-btn-good" },
  { qualidade: 5, label: "Fácil (5)", sub: "+5 XP", cls: "srs-btn-easy" },
];

export default function FlashcardsView({
  usuarioAtual,
  onUsuarioAtualizado,
  onToast,
}) {
  const somAtivo = usuarioAtual?.som_ativo !== false;

  const [equipeFiltro, setEquipeFiltro] = useState("todas");
  const [deck, setDeck] = useState([]);
  const [stats, setStats] = useState({ total_banco: 0, devidos_hoje: 0, dominados: 0 });
  const [cardIdx, setCardIdx] = useState(0);
  const [revelado, setRevelado] = useState(false);
  const [carregando, setCarregando] = useState(true);
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState("");
  const [sessaoStats, setSessaoStats] = useState({ revisados: 0, xpGanho: 0 });

  const carregarDeck = useCallback(
    async (equipeAlvo = equipeFiltro) => {
      if (!usuarioAtual?.id) return;
      setCarregando(true);
      setErro("");
      setRevelado(false);
      setCardIdx(0);
      try {
        const res = await api.obterFlashcards(usuarioAtual.id, equipeAlvo, 20);
        setDeck(res.cards || []);
        setStats({
          total_banco: Number(res.total_banco || 0),
          devidos_hoje: Number(res.devidos_hoje || 0),
          dominados: Number(res.dominados || 0),
        });
      } catch (err) {
        setErro(err.message || "Não foi possível carregar os flashcards SRS.");
      } finally {
        setCarregando(false);
      }
    },
    [usuarioAtual?.id, equipeFiltro]
  );

  useEffect(() => {
    carregarDeck(equipeFiltro);
  }, [equipeFiltro, carregarDeck]);

  const cardAtual = deck[cardIdx] || null;
  const sessaoConcluida = !carregando && deck.length > 0 && cardIdx >= deck.length;

  useEffect(() => {
    function onKeyDown(e) {
      if (!cardAtual || carregando || enviando) return;
      const tag = (e.target?.tagName || "").toUpperCase();
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (e.code === "Space" && !revelado) {
        e.preventDefault();
        setRevelado(true);
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [cardAtual, carregando, enviando, revelado]);

  async function handleClassificar(qualidade) {
    if (!usuarioAtual?.id || !cardAtual || enviando) return;
    setEnviando(true);
    setErro("");
    try {
      const res = await api.revisarFlashcard(usuarioAtual.id, cardAtual.card_id, qualidade);
      const ganho = Number(res.pontos_ganhos || 0);
      if (res.usuario) {
        onUsuarioAtualizado?.(res.usuario);
      }

      if (ganho > 0) {
        playFlagSound(somAtivo);
        onToast?.({
          tipo: "flag",
          titulo: `+${ganho} XP · REVISÃO SRS`,
          detalhe: `Próxima revisão em ${res.card?.intervalo_dias || 1} dia(s) (${res.card?.proxima_revisao || ""}).`,
        });
      } else {
        playErrorSound(somAtivo);
        onToast?.({
          tipo: "daily",
          titulo: "CARD REAGENDADO",
          detalhe: "Marcado com prioridade máxima para reforço na próxima revisão.",
        });
      }

      setSessaoStats((prev) => ({
        revisados: prev.revisados + 1,
        xpGanho: prev.xpGanho + ganho,
      }));
      setStats((prev) => ({
        ...prev,
        devidos_hoje:
          cardAtual.prioridade === "revisao_urgente" || cardAtual.prioridade === "revisao_devida"
            ? Math.max(0, prev.devidos_hoje - 1)
            : prev.devidos_hoje,
        dominados:
          Number(res.card?.repeticoes || 0) >= 2 && qualidade >= 3
            ? prev.dominados + (Number(cardAtual.estado_srs?.repeticoes || 0) < 2 ? 1 : 0)
            : prev.dominados,
      }));
      setRevelado(false);
      setCardIdx((i) => i + 1);
    } catch (err) {
      setErro(err.message || "Erro ao registrar revisão do flashcard.");
    } finally {
      setEnviando(false);
    }
  }

  const prioridadeInfo = cardAtual
    ? PRIORIDADE_BADGE[cardAtual.prioridade] || PRIORIDADE_BADGE.novo
    : null;
  const fw = cardAtual?.frameworks || {};
  const divMeta = cardAtual ? getDivisionMeta(cardAtual.equipe) : null;

  return (
    <section className="flashcards-view">
      <div className="hero">
        <div style={{ flex: 1, minWidth: 260 }}>
          <h1 style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <RetroPixelIcon name="scroll" size={26} />
            Revisão SRS — Flashcards SM-2
          </h1>
          <p>
            Memorização espaçada (algoritmo <strong>SuperMemo SM-2</strong>) com questões defensivas
            de todas as {DIVISIONS.length} divisões. Questões erradas em quizzes e exames entram
            automaticamente como <strong>Revisão Urgente</strong>.
          </p>
          <div className="row" style={{ marginTop: 12 }}>
            <span className="badge reward">
              <PxSparkles size={13} /> +5 XP por revisão concluída
            </span>
            {sessaoStats.revisados > 0 && (
              <span className="badge ok">
                Sessão atual: {sessaoStats.revisados} card(s) · +{sessaoStats.xpGanho} XP
              </span>
            )}
          </div>
        </div>

        <div className="stats-row">
          <div className="stat-pill">
            <b>{stats.devidos_hoje}</b>
            <small>Devidos Hoje</small>
          </div>
          <div className="stat-pill">
            <b>{stats.dominados}</b>
            <small>Dominados</small>
          </div>
          <div className="stat-pill">
            <b>{stats.total_banco}</b>
            <small>Total Banco</small>
          </div>
        </div>
      </div>

      {/* Filtro por Divisão (Todas + 19 Divisões) */}
      <div className="card flashcard-filter-card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 10 }}>
          <strong style={{ fontSize: "0.86rem", color: "var(--muted)" }}>
            Filtrar Deck por Divisão ({DIVISIONS.length} áreas):
          </strong>
          <button
            type="button"
            className="btn btn-sec btn-sm"
            disabled={carregando}
            onClick={() => carregarDeck(equipeFiltro)}
          >
            <PxRefresh size={14} /> Recarregar Deck
          </button>
        </div>

        <div className="flashcard-div-chips" role="tablist" aria-label="Filtrar flashcards por divisão">
          <button
            type="button"
            role="tab"
            aria-selected={equipeFiltro === "todas"}
            className={`kali-chip ${equipeFiltro === "todas" ? "active" : ""}`}
            onClick={() => setEquipeFiltro("todas")}
          >
            Todas ({DIVISIONS.length})
          </button>
          {DIVISIONS.map((div) => (
            <button
              key={div.id}
              type="button"
              role="tab"
              aria-selected={equipeFiltro === div.id}
              className={`kali-chip flashcard-div-chip ${equipeFiltro === div.id ? "active" : ""}`}
              onClick={() => setEquipeFiltro(div.id)}
            >
              <RetroDivisionIcon id={div.id} size={13} />
              <span>{div.short}</span>
            </button>
          ))}
        </div>
      </div>

      {erro && <div className="alert error">{erro}</div>}

      <div className="flashcard-stage">
        {carregando ? (
          <div className="flashcard-box flashcard-empty">
            <RetroPixelIcon name="hourglass" size={30} className="pixel-hourglass-anim" />
            <p style={{ margin: "10px 0 0", color: "var(--muted)" }}>
              Montando fila inteligente SM-2...
            </p>
          </div>
        ) : deck.length === 0 ? (
          <div className="flashcard-box flashcard-empty">
            <RetroPixelIcon name="trophy" size={34} />
            <h3 style={{ margin: "10px 0 6px" }}>Nenhum flashcard disponível neste filtro</h3>
            <p style={{ margin: "0 0 14px", color: "var(--muted)" }}>
              Selecione outra divisão ou clique em <strong>Todas</strong> para revisar questões do catálogo.
            </p>
            <button
              type="button"
              className="btn btn-cyan btn-sm"
              onClick={() => setEquipeFiltro("todas")}
            >
              Ver Todas as Divisões
            </button>
          </div>
        ) : sessaoConcluida ? (
          <div className="flashcard-box flashcard-empty">
            <RetroPixelIcon name="trophy" size={38} />
            <h2 style={{ margin: "12px 0 6px", color: "var(--primary)" }}>
              Lote de Revisão Concluído!
            </h2>
            <p style={{ margin: "0 0 16px", color: "var(--muted)" }}>
              Você revisou <strong>{sessaoStats.revisados} card(s)</strong> nesta sessão e acumulou{" "}
              <strong>+{sessaoStats.xpGanho} XP</strong>.
            </p>
            <div className="row" style={{ justifyContent: "center" }}>
              <button
                type="button"
                className="btn btn-cyan btn-sm"
                onClick={() => carregarDeck(equipeFiltro)}
              >
                <PxRefresh size={14} /> Carregar Novo Lote (20 cards)
              </button>
            </div>
          </div>
        ) : (
          <div className={`flashcard-box ${revelado ? "is-revealed" : ""}`}>
            <div className="flashcard-meta-top">
              <div className="row" style={{ gap: 8 }}>
                <span className={`badge team-${cardAtual.equipe || "red"}`}>
                  <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                    <RetroDivisionIcon id={cardAtual.equipe || "red"} size={13} />
                    {divMeta?.short || cardAtual.equipe}
                  </span>
                </span>
                {prioridadeInfo && (
                  <span className={`badge ${prioridadeInfo.cls}`}>{prioridadeInfo.label}</span>
                )}
              </div>

              <span className="badge accent">
                Card {cardIdx + 1} / {deck.length}
              </span>
            </div>

            {/* Tags de Frameworks do card */}
            {((fw.mitre || []).length > 0 ||
              (fw.owasp || []).length > 0 ||
              (fw.certificacoes || []).length > 0) && (
              <div className="flashcard-fw-row">
                {(fw.mitre || []).slice(0, 2).map((tag) => (
                  <span key={`m-${tag}`} className="fw-chip fw-mitre">
                    MITRE · {tag}
                  </span>
                ))}
                {(fw.owasp || []).slice(0, 2).map((tag) => (
                  <span key={`o-${tag}`} className="fw-chip fw-owasp">
                    OWASP · {tag}
                  </span>
                ))}
                {(fw.certificacoes || []).slice(0, 3).map((tag) => (
                  <span key={`c-${tag}`} className="fw-chip fw-cert">
                    {tag}
                  </span>
                ))}
              </div>
            )}

            <div className="flashcard-source">
              <span>Cenário: {cardAtual.lab_titulo}</span>
              {cardAtual.estado_srs && (
                <small style={{ color: "var(--muted)" }}>
                  Repetições: {cardAtual.estado_srs.repeticoes || 0} · Intervalo:{" "}
                  {cardAtual.estado_srs.intervalo_dias || 0}d · EF:{" "}
                  {Number(cardAtual.estado_srs.facilidade || 2.5).toFixed(2)}
                </small>
              )}
            </div>

            <div className="flashcard-question">
              <small className="flashcard-side-label">PERGUNTA</small>
              <h2>{cardAtual.pergunta}</h2>
            </div>

            {!revelado ? (
              <div className="flashcard-reveal-wrap">
                <button
                  type="button"
                  className="btn btn-cyan"
                  onClick={() => setRevelado(true)}
                >
                  <PxEye size={16} /> Revelar Resposta
                </button>
                <small style={{ color: "var(--muted)", marginTop: 8 }}>
                  Dica: tente formular a resposta mentalmente antes de revelar (atalho <kbd>Espaço</kbd>).
                </small>
              </div>
            ) : (
              <div className="flashcard-answer-panel">
                <div className="flashcard-answer-box">
                  <small className="flashcard-side-label" style={{ color: "var(--primary)" }}>
                    <PxCheckCircle size={12} /> RESPOSTA CORRETA
                  </small>
                  <p className="flashcard-answer-text">{cardAtual.resposta_texto}</p>
                  {cardAtual.explicacao && (
                    <p className="flashcard-expl-text">
                      <strong>Explicação técnica:</strong> {cardAtual.explicacao}
                    </p>
                  )}
                </div>

                <div className="srs-prompt-label">
                  Como foi sua lembrança? O algoritmo SM-2 agenda a próxima revisão automaticamente:
                </div>

                <div className="srs-actions">
                  {SRS_BUTTONS.map((b) => (
                    <button
                      key={b.qualidade}
                      type="button"
                      disabled={enviando}
                      className={`srs-btn ${b.cls}`}
                      onClick={() => handleClassificar(b.qualidade)}
                    >
                      <strong>{b.label}</strong>
                      <small>{b.sub}</small>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </section>
  );
}
