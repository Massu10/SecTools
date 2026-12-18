import React, { useState } from "react";
import {
  PxCompass,
  PxTrophy,
  PxAward,
  PxActivity,
  PxLogOut,
  PxPanelClose,
  PxChevronDown,
  PxChevronRight,
  PxSquare,
} from "../Common/PixelUiIcons";
import AmanhecerIcon from "../Common/AmanhecerIcon";
import { RetroLabStatusLed, RetroPixelIcon } from "../Common/RetroIcons";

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
  view,
  labAtivo,
  labAcaoId,
  totalUsuarios,
  medalhasResumo,
  onSelectView,
  onSelectLab,
  onStopActiveLab,
  onToggleSidebar,
  onLogout,
}) {
  const parandoAtivo = labAcaoId === "__parar__";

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
              {medalhasResumo ? `${medalhasResumo.desbloqueadas}/${medalhasResumo.total}` : "0/16"}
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
        </div>
      </div>
    </aside>
  );
}
