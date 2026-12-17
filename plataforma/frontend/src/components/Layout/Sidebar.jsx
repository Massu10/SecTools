import React, { useState } from "react";
import {
  Compass,
  Users,
  Shield,
  Activity,
  Terminal,
  LogOut,
  CheckCircle2,
  BookOpen,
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
  ctfAtualId,
  labs,
  totalUsuarios,
  statusResumo,
  onSelectView,
  onSelectLab,
  onToggleSidebar,
  onLogout,
}) {
  const concluidos = new Set(usuarioAtivo?.labs_concluidos || []);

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
        <SidebarGroup title="Principal" defaultOpen={true}>
          <button
            className={`nav-btn ${view === "home" ? "active" : ""}`}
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
              <Users size={16} />
              <span>Usuários & Ranking</span>
            </span>
            <span className="badge">{totalUsuarios}</span>
          </button>
        </SidebarGroup>

        <SidebarGroup title="Ferramentas" defaultOpen={true}>
          <button
            className={`nav-btn ${view === "hashes" ? "active" : ""}`}
            onClick={() => onSelectView("hashes")}
          >
            <span className="nav-btn-left">
              <Shield size={16} />
              <span>Analisador de Hashes</span>
            </span>
            <span className="badge accent">Local</span>
          </button>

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

          <button
            className={`nav-btn ${view === "referencia" ? "active" : ""}`}
            onClick={() => onSelectView("referencia")}
          >
            <span className="nav-btn-left">
              <Terminal size={16} />
              <span>Comandos</span>
            </span>
            <span className="badge">Guia</span>
          </button>
        </SidebarGroup>

        <SidebarGroup
          title="Labs & CTFs"
          count={`${concluidos.size}/${labs.length}`}
          defaultOpen={true}
        >
          {labs.map((lab) => {
            const done = concluidos.has(lab.id);
            const totalF = (lab.flags || []).length;
            const capSet = new Set(usuarioAtivo?.flags_capturadas?.[lab.id] || []);
            const capF = (lab.flags || []).filter((f) => capSet.has(f.id)).length;
            const label = lab.titulo
              .replace(/^CTF \d+ — /, "")
              .replace(" (Netcat + Hashes)", "");
            return (
              <button
                key={lab.id}
                className={`nav-btn ${view === "ctf" && ctfAtualId === lab.id ? "active" : ""}`}
                onClick={() => onSelectLab(lab.id)}
              >
                <span className="nav-btn-left">
                  {done ? <CheckCircle2 size={15} color="#34d399" /> : <BookOpen size={15} />}
                  <span>{label}</span>
                </span>
                <span className={`badge ${done ? "ok" : totalF > 0 ? "accent" : ""}`}>
                  {done ? "OK" : totalF > 0 ? `${capF}/${totalF}` : lab.modo}
                </span>
              </button>
            );
          })}
        </SidebarGroup>
      </div>

      <div className="sidebar-footer">
        <div className="user-pill" style={{ margin: 0 }}>
          <div className="user-pill-top">
            <div style={{ minWidth: 0 }}>
              <strong style={{ display: "block", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                {usuarioAtivo ? usuarioAtivo.nome : "Visitante"}
              </strong>
              <small>
                {usuarioAtivo
                  ? `@${usuarioAtivo.apelido} • ${usuarioAtivo.pontos || 0} pts`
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
