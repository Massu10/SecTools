import React, { useState } from "react";
import {
  PxCompass,
  PxTrophy,
  PxAward,
  PxMedal,
  PxSparkles,
  PxActivity,
  PxLogOut,
  PxPanelClose,
  PxChevronDown,
  PxChevronRight,
  PxSquare,
} from "../Common/PixelUiIcons";
import AmanhecerIcon from "../Common/AmanhecerIcon";
import { RetroLabStatusLed, RetroPixelIcon } from "../Common/RetroIcons";
import { calcularProximaPatente } from "../../utils/achievements";

function SidebarGroup({ title, count, defaultOpen = true, children }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="sidebar-group">
      <button
        type="button"
        className="sidebar-group-toggle"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
      >
        <span className="sidebar-group-left">
          {open ? <PxChevronDown size={14} /> : <PxChevronRight size={14} />}
          <span>{title}</span>
        </span>
        {count !== undefined && <span className="group-count">{count}</span>}
      </button>
      {open && <div className="sidebar-group-items">{children}</div>}
    </div>
  );
}

export default function Sidebar({
  open,
  usuarioAtivo,
  trilhas = [],
  view,
  labAtivo,
  labAcaoId,
  totalUsuarios,
  medalhasResumo,
  onSelectView,
  onSelectLab,
  onStopActiveLab,
  onToggleSidebar,
  onToggleSom,
  onToggleLeituraLimpa,
  onOpenCheatsheet,
  onLogout,
}) {
  const parandoAtivo = labAcaoId === "__parar__";
  const somAtivo = usuarioAtivo?.som_ativo !== false;
  const leituraLimpa = Boolean(usuarioAtivo?.modo_leitura_limpa);
  const streakAtual = Number(usuarioAtivo?.streak_atual || 0);
  const comboAtual = Number(usuarioAtivo?.combo_atual || 0);
  const totalCertificados = (usuarioAtivo?.certificados || []).length;
  const patente = calcularProximaPatente(
    (usuarioAtivo?.trilhas_concluidas || []).length,
    trilhas.length
  );

  return (
    <aside className={`sidebar ${open ? "is-open" : "is-hidden"}`} aria-hidden={!open}>
      <div className="sidebar-header">
        <div className="brand" style={{ marginBottom: 0 }}>
          <div className="brand-icon">
            <AmanhecerIcon size={40} />
          </div>
          <div>
            <div className="brand-title">Amanhecer</div>
            <span className="brand-sub">Labs &amp; CTF</span>
          </div>
        </div>
        <button
          type="button"
          className="icon-btn"
          title="Ocultar menu lateral"
          aria-label="Ocultar menu lateral"
          onClick={onToggleSidebar}
        >
          <PxPanelClose size={18} />
        </button>
      </div>

      <div className="sidebar-scroll">
        {labAtivo?.lab_id && (
          <div className="sidebar-active-lab">
            <button
              type="button"
              className="nav-btn is-online-lab"
              style={{ flex: 1, minWidth: 0 }}
              onClick={() => onSelectLab(labAtivo.lab_id)}
              title={`Abrir lab ativo: ${labAtivo.titulo || labAtivo.lab_id}`}
            >
              <span className="nav-btn-left">
                <RetroLabStatusLed online={true} loading={parandoAtivo} size={14} />
                <span>{labAtivo.titulo || labAtivo.lab_id}</span>
              </span>
              <span className="badge ok">{parandoAtivo ? "..." : "Online"}</span>
            </button>
            <button
              type="button"
              className="icon-btn sidebar-stop-btn"
              title="Parar lab ativo"
              aria-label="Parar lab ativo"
              disabled={Boolean(labAcaoId)}
              onClick={() => onStopActiveLab?.()}
            >
              {parandoAtivo ? (
                <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
              ) : (
                <PxSquare size={14} />
              )}
            </button>
          </div>
        )}

        <SidebarGroup title="Navegação" defaultOpen={true}>
          <button
            className={`nav-btn ${view === "home" || view === "ctf" ? "active" : ""}`}
            onClick={() => onSelectView("home")}
          >
            <span className="nav-btn-left">
              <PxCompass size={16} />
              <span>Trilhas dos Labs</span>
            </span>
            <span className="badge neon">Início</span>
          </button>

          <button
            className={`nav-btn ${view === "exames" ? "active" : ""}`}
            onClick={() => onSelectView("exames")}
          >
            <span className="nav-btn-left">
              <PxMedal size={16} />
              <span>Exames &amp; Certificados</span>
            </span>
            <span className={`badge ${totalCertificados > 0 ? "ok" : "reward"}`}>
              {totalCertificados > 0 ? `${totalCertificados} Cert` : "15 min"}
            </span>
          </button>

          <button
            className={`nav-btn ${view === "flashcards" ? "active" : ""}`}
            onClick={() => onSelectView("flashcards")}
          >
            <span className="nav-btn-left">
              <PxSparkles size={16} />
              <span>Flashcards SRS</span>
            </span>
            <span className="badge accent">SM-2</span>
          </button>

          <button
            className={`nav-btn ${view === "usuarios" ? "active" : ""}`}
            onClick={() => onSelectView("usuarios")}
          >
            <span className="nav-btn-left">
              <PxTrophy size={16} />
              <span>Ranking</span>
            </span>
            <span className="badge reward">{totalUsuarios}</span>
          </button>

          <button
            className={`nav-btn ${view === "perfil" ? "active" : ""}`}
            onClick={() => onSelectView("perfil")}
          >
            <span className="nav-btn-left">
              <PxAward size={16} />
              <span>Conquistas &amp; Portfólio</span>
            </span>
            <span className="badge neon">
              {medalhasResumo ? `${medalhasResumo.desbloqueadas}/${medalhasResumo.total}` : "0/0"}
            </span>
          </button>
        </SidebarGroup>

        <SidebarGroup title="Ambiente" defaultOpen={true}>
          <button
            className={`nav-btn ${view === "status" ? "active" : ""}`}
            onClick={() => onSelectView("status")}
          >
            <span className="nav-btn-left">
              <PxActivity size={16} />
              <span>Status Docker &amp; DB</span>
            </span>
            <span className={`badge ${labAtivo?.lab_id ? "ok" : "accent"}`}>
              {labAtivo?.lab_id ? "1 Online" : "Standby"}
            </span>
          </button>
        </SidebarGroup>
      </div>

      <div className="sidebar-footer">
        <div className="user-pill" style={{ margin: 0 }}>
          <div className="user-pill-top">
            <div style={{ minWidth: 0 }}>
              <strong
                style={{
                  display: "block",
                  overflow: "hidden",
                  textOverflow: "ellipsis",
                  whiteSpace: "nowrap",
                }}
              >
                {usuarioAtivo ? `@${usuarioAtivo.apelido}` : "Visitante"}
              </strong>
              {usuarioAtivo?.titulo_equipado && (
                <div className="sidebar-user-title" title={usuarioAtivo.titulo_equipado}>
                  « {usuarioAtivo.titulo_equipado} »
                </div>
              )}
              <small>
                {usuarioAtivo
                  ? `${usuarioAtivo.nivel || "Iniciante"} • ${usuarioAtivo.pontos || 0} PTS`
                  : "Sessão local"}
              </small>
            </div>
            <button
              className="icon-btn"
              title="Sair da conta"
              aria-label="Sair da conta"
              onClick={onLogout}
            >
              <PxLogOut size={15} />
            </button>
          </div>

          {usuarioAtivo && (
            <>
              <div className="sidebar-meta-row">
                <div className="row" style={{ gap: 5 }}>
                  <span className={`streak-badge ${streakAtual > 0 ? "is-hot" : ""}`} title="Ofensiva diária">
                    🔥 {streakAtual}d
                  </span>
                  {comboAtual >= 2 && (
                    <span className="combo-badge" title="Combo atual de flags corretas consecutivas">
                      🔥 COMBO {comboAtual}x
                    </span>
                  )}
                </div>
                <button
                  type="button"
                  className={`sidebar-sound-btn ${somAtivo ? "on" : "off"}`}
                  onClick={() => onToggleSom?.(!somAtivo)}
                  title="Ativar ou desativar efeitos sonoros 8-bit"
                >
                  {somAtivo ? "🔊 Som: ON" : "🔇 Som: OFF"}
                </button>
              </div>

              <div className="sidebar-quick-controls">
                <button
                  type="button"
                  className={`sidebar-sound-btn ${leituraLimpa ? "on" : "off"}`}
                  onClick={() => onToggleLeituraLimpa?.(!leituraLimpa)}
                  title="Desativa scanlines CRT e excesso de neon para leitura longa"
                >
                  {leituraLimpa ? "📖 Leitura Limpa: ON" : "📺 CRT Off"}
                </button>
                <button
                  type="button"
                  className="sidebar-sound-btn is-cheatsheet"
                  onClick={() => onOpenCheatsheet?.()}
                  title="Abrir Cheatsheet de comandos (atalho ?)"
                >
                  ⌨ Cheatsheet (?)
                </button>
              </div>

              <div className="sidebar-patent-box">
                <div className="sidebar-patent-head">
                  <span>
                    {patente.proxima ? `Próx.: ${patente.proxima}` : "Patente Máxima!"}
                  </span>
                  <strong>{patente.proxima ? `-${patente.faltam} trilha(s)` : "100%"}</strong>
                </div>
                <div className="sidebar-patent-bar">
                  <div className="sidebar-patent-fill" style={{ width: `${patente.pct}%` }} />
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </aside>
  );
}
