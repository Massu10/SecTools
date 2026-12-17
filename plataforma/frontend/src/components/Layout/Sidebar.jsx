import React, { useState } from "react";
import {
  Compass,
  Trophy,
  Activity,
  LogOut,
  PanelLeftClose,
  ChevronDown,
  ChevronRight,
} from "lucide-react";
import AmanhecerIcon from "../Common/AmanhecerIcon";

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
          {open ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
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
  totalUsuarios,
  statusResumo,
  onSelectView,
  onSelectLab,
  onToggleSidebar,
  onLogout,
}) {
  return (
    <aside className={`sidebar ${open ? "is-open" : "is-hidden"}`} aria-hidden={!open}>
      <div className="sidebar-header">
        <div className="brand" style={{ marginBottom: 0 }}>
          <div className="brand-icon">
            <AmanhecerIcon size={40} />
          </div>
          <div>
            <div className="brand-title">Amanhecer</div>
            <span className="brand-sub">Labs & CTF</span>
          </div>
        </div>
        <button
          type="button"
          className="icon-btn"
          title="Ocultar menu lateral"
          aria-label="Ocultar menu lateral"
          onClick={onToggleSidebar}
        >
          <PanelLeftClose size={18} />
        </button>
      </div>

      <div className="sidebar-scroll">
        {labAtivo?.lab_id && (
          <button
            type="button"
            className="nav-btn active"
            style={{ borderColor: "rgba(52, 211, 153, 0.65)", marginBottom: 4 }}
            onClick={() => onSelectLab(labAtivo.lab_id)}
          >
            <span className="nav-btn-left">
              <span className="status-dot online" />
              <span>{labAtivo.titulo || labAtivo.lab_id}</span>
            </span>
            <span className="badge ok">Ativo</span>
          </button>
        )}

        <SidebarGroup title="Navegação" defaultOpen={true}>
          <button
            className={`nav-btn ${view === "home" || view === "ctf" ? "active" : ""}`}
            onClick={() => onSelectView("home")}
          >
            <span className="nav-btn-left">
              <Compass size={16} />
              <span>Trilhas dos Labs</span>
            </span>
            <span className="badge neon">Início</span>
          </button>

          <button
            className={`nav-btn ${view === "usuarios" ? "active" : ""}`}
            onClick={() => onSelectView("usuarios")}
          >
            <span className="nav-btn-left">
              <Trophy size={16} />
              <span>Ranking</span>
            </span>
            <span className="badge">{totalUsuarios}</span>
          </button>
        </SidebarGroup>

        <SidebarGroup title="Ambiente" defaultOpen={true}>
          <button
            className={`nav-btn ${view === "status" ? "active" : ""}`}
            onClick={() => onSelectView("status")}
          >
            <span className="nav-btn-left">
              <Activity size={16} />
              <span>Status Docker & DB</span>
            </span>
            <span className={`badge ${statusResumo.ativos > 0 ? "ok" : "warn"}`}>
              {statusResumo.ativos}/{statusResumo.total}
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
                  ? `${usuarioAtivo.nivel || "Iniciante"} • ${usuarioAtivo.pontos || 0} pts`
                  : "Sessão local"}
              </small>
            </div>
            <button
              className="icon-btn"
              title="Sair da conta"
              aria-label="Sair da conta"
              onClick={onLogout}
            >
              <LogOut size={15} />
            </button>
          </div>
        </div>
      </div>
    </aside>
  );
}
