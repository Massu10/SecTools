import React, { useEffect, useState } from "react";
import { PanelLeftOpen } from "lucide-react";
import { api, getToken, setToken } from "./api";
import AmanhecerIcon from "./components/Common/AmanhecerIcon";
import LoginPage from "./components/Auth/LoginPage";
import RegisterPage from "./components/Auth/RegisterPage";
import ForgotPasswordPage from "./components/Auth/ForgotPasswordPage";
import Sidebar from "./components/Layout/Sidebar";
import TracksView from "./components/Home/TracksView";
import UsersView from "./components/Users/UsersView";
import LabDetailView from "./components/Labs/LabDetailView";
import HashAnalyzerView from "./components/Tools/HashAnalyzerView";
import StatusView from "./components/Tools/StatusView";
import CommandRefView from "./components/Tools/CommandRefView";

export default function App() {
  const [authScreen, setAuthScreen] = useState("login");
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [usuarioAtivo, setUsuarioAtivo] = useState(null);

  const [sidebarOpen, setSidebarOpen] = useState(
    () => localStorage.getItem("amanhecer_sidebar_open") !== "0"
  );
  const [view, setView] = useState("home");
  const [ctfAtualId, setCtfAtualId] = useState(null);
  const [trilhas, setTrilhas] = useState([]);
  const [labs, setLabs] = useState([]);
  const [usuarios, setUsuarios] = useState([]);
  const [statusData, setStatusData] = useState({ servicos: [], banco: {} });

  function toggleSidebar() {
    setSidebarOpen((prev) => {
      const next = !prev;
      localStorage.setItem("amanhecer_sidebar_open", next ? "1" : "0");
      return next;
    });
  }

  async function carregarDadosPlataforma() {
    const [cat, users, st] = await Promise.all([
      api.catalogo(),
      api.listarUsuarios(),
      api.status(),
    ]);
    setTrilhas(cat.trilhas || []);
    setLabs(cat.labs || []);
    setUsuarios(users.usuarios || []);
    setStatusData(st);
  }

  async function atualizarUsuarioELista() {
    const [meRes, usersRes] = await Promise.all([api.me(), api.listarUsuarios()]);
    setUsuarioAtivo(meRes.usuario);
    setUsuarios(usersRes.usuarios || []);
  }

  useEffect(() => {
    (async () => {
      if (getToken()) {
        try {
          const res = await api.me();
          setUsuarioAtivo(res.usuario);
          await carregarDadosPlataforma();
        } catch {
          setToken("");
          setUsuarioAtivo(null);
        }
      }
      setCheckingAuth(false);
    })();
  }, []);

  async function handleAuthSuccess(usuario) {
    setUsuarioAtivo(usuario);
    await carregarDadosPlataforma();
    setView("home");
  }

  function handleLogout() {
    setToken("");
    setUsuarioAtivo(null);
    setAuthScreen("login");
  }

  if (checkingAuth) {
    return (
      <div className="auth-wrapper">
        <div className="auth-card" style={{ textAlign: "center" }}>
          <p style={{ color: "var(--muted)" }}>Carregando Amanhecer Labs...</p>
        </div>
      </div>
    );
  }

  if (!usuarioAtivo) {
    if (authScreen === "register") {
      return (
        <RegisterPage
          onSuccess={handleAuthSuccess}
          onGoLogin={() => setAuthScreen("login")}
        />
      );
    }
    if (authScreen === "forgot") {
      return <ForgotPasswordPage onGoLogin={() => setAuthScreen("login")} />;
    }
    return (
      <LoginPage
        onSuccess={handleAuthSuccess}
        onGoRegister={() => setAuthScreen("register")}
        onGoForgot={() => setAuthScreen("forgot")}
      />
    );
  }

  const labAtual = labs.find((l) => l.id === ctfAtualId) || null;
  const ativos = (statusData.servicos || []).filter((s) => s.ativo).length;

  return (
    <div className={`app-shell ${sidebarOpen ? "" : "sidebar-collapsed"}`}>
      <Sidebar
        open={sidebarOpen}
        usuarioAtivo={usuarioAtivo}
        view={view}
        ctfAtualId={ctfAtualId}
        labs={labs}
        totalUsuarios={usuarios.length}
        statusResumo={{ ativos, total: (statusData.servicos || []).length }}
        onSelectView={(v) => {
          setCtfAtualId(null);
          setView(v);
          if (v === "status") api.status().then(setStatusData);
        }}
        onSelectLab={(id) => {
          setCtfAtualId(id);
          setView("ctf");
        }}
        onToggleSidebar={toggleSidebar}
        onLogout={handleLogout}
      />

      <div className="content-area">
        {!sidebarOpen && (
          <header className="floating-topbar">
            <button
              type="button"
              className="btn btn-sec btn-sm"
              onClick={toggleSidebar}
              aria-label="Mostrar menu lateral"
            >
              <PanelLeftOpen size={16} />
              Mostrar Menu
            </button>
            <div className="topbar-brand">
              <AmanhecerIcon size={28} />
              <span className="brand-title" style={{ fontSize: "0.7rem" }}>
                Amanhecer Labs
              </span>
            </div>
            <span className="badge accent">{usuarioAtivo.pontos || 0} pts</span>
          </header>
        )}

        <main className="main-content">
          {view === "home" && (
            <TracksView
              usuarioAtivo={usuarioAtivo}
              trilhas={trilhas}
              labs={labs}
              bancoStatus={statusData.banco}
              onSelectLab={(id) => {
                setCtfAtualId(id);
                setView("ctf");
              }}
              onGoUsers={() => setView("usuarios")}
            />
          )}

          {view === "usuarios" && (
            <UsersView
              usuarios={usuarios}
              usuarioAtivo={usuarioAtivo}
              totalLabs={labs.length}
              onRefresh={atualizarUsuarioELista}
            />
          )}

          {view === "ctf" && labAtual && (
            <LabDetailView
              lab={labAtual}
              usuarioAtivo={usuarioAtivo}
              onBack={() => {
                setCtfAtualId(null);
                setView("home");
              }}
              onRefreshUser={atualizarUsuarioELista}
            />
          )}

          {view === "hashes" && <HashAnalyzerView />}

          {view === "status" && (
            <StatusView
              statusData={statusData}
              onRefresh={() => api.status().then(setStatusData)}
            />
          )}

          {view === "referencia" && <CommandRefView />}
        </main>
      </div>
    </div>
  );
}
