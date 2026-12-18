import React, { useEffect, useMemo, useState } from "react";
import { PxPanelOpen } from "./components/Common/PixelUiIcons";
import { api, getToken, setToken } from "./api";
import AmanhecerIcon from "./components/Common/AmanhecerIcon";
import LoginPage from "./components/Auth/LoginPage";
import RegisterPage from "./components/Auth/RegisterPage";
import ForgotPasswordPage from "./components/Auth/ForgotPasswordPage";
import Sidebar from "./components/Layout/Sidebar";
import TracksView from "./components/Home/TracksView";
import RankingView from "./components/Users/RankingView";
import ProfileView from "./components/Users/ProfileView";
import LabDetailView from "./components/Labs/LabDetailView";
import StatusView from "./components/Tools/StatusView";
import { verificarAcessoLabUI } from "./utils/progression";
import { calcularMedalhas } from "./utils/achievements";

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
  const [rankingMeta, setRankingMeta] = useState({ fonte: "local", ranking_online: {} });
  const [statusData, setStatusData] = useState({ servicos: [], containers_labs: [], banco: {} });
  const [labAcaoId, setLabAcaoId] = useState("");
  const [labErroGlobal, setLabErroGlobal] = useState("");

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
    setRankingMeta({ fonte: users.fonte || "local", ranking_online: users.ranking_online || {} });
    setStatusData(st);
  }

  async function atualizarUsuarioELista() {
    const [meRes, usersRes] = await Promise.all([api.me(), api.listarUsuarios()]);
    setUsuarioAtivo(meRes.usuario);
    setUsuarios(usersRes.usuarios || []);
    setRankingMeta({ fonte: usersRes.fonte || "local", ranking_online: usersRes.ranking_online || {} });
  }

  async function buscarRankingOnlineAgora() {
    const res = await api.listarUsuarios(true);
    setUsuarios(res.usuarios || []);
    setRankingMeta({ fonte: res.fonte || "local", ranking_online: res.ranking_online || {} });
    return res;
  }

  function abrirRanking() {
    setCtfAtualId(null);
    setView("usuarios");
    buscarRankingOnlineAgora();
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

  const medalhasResumo = useMemo(
    () =>
      usuarioAtivo
        ? calcularMedalhas(usuarioAtivo, trilhas, labs)
        : { total: 0, desbloqueadas: 0, lista: [] },
    [usuarioAtivo, trilhas, labs]
  );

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
  const labAtivo = statusData.lab_ativo || { lab_id: null, titulo: null };

  function atualizarLabAtivo(dockerInfo) {
    setStatusData((prev) => ({
      ...prev,
      lab_ativo: {
        lab_id: dockerInfo?.lab_ativo_id || null,
        titulo: dockerInfo?.lab_ativo_titulo || null,
      },
    }));
  }

  function abrirLabSeguro(labId) {
    const acesso = verificarAcessoLabUI(labId, trilhas, labs, usuarioAtivo?.labs_concluidos || []);
    if (!acesso.permitido) {
      setLabErroGlobal(acesso.motivo);
      setCtfAtualId(null);
      setView("home");
      return;
    }
    setLabErroGlobal("");
    setCtfAtualId(labId);
    setView("ctf");
  }

  async function handleIniciarLabDireto(labId, forcarTroca = false) {
    const acesso = verificarAcessoLabUI(labId, trilhas, labs, usuarioAtivo?.labs_concluidos || []);
    if (!acesso.permitido) {
      setLabErroGlobal(acesso.motivo);
      return;
    }
    setLabAcaoId(labId);
    setLabErroGlobal("");
    try {
      await api.controlarLab(labId, "iniciar", forcarTroca);
      const st = await api.status();
      setStatusData(st);
      setCtfAtualId(labId);
      setView("ctf");
    } catch (err) {
      setLabErroGlobal(err.message || "Não foi possível iniciar o laboratório.");
      api.status().then(setStatusData).catch(() => {});
    } finally {
      setLabAcaoId("");
    }
  }

  async function handlePararLabAtivo() {
    setLabAcaoId("__parar__");
    setLabErroGlobal("");
    try {
      await api.pararLabAtivo();
      const st = await api.status();
      setStatusData(st);
    } catch (err) {
      setLabErroGlobal(err.message || "Não foi possível parar o laboratório.");
    } finally {
      setLabAcaoId("");
    }
  }

  return (
    <div className={`app-shell ${sidebarOpen ? "" : "sidebar-collapsed"}`}>
      <Sidebar
        open={sidebarOpen}
        usuarioAtivo={usuarioAtivo}
        view={view}
        labAtivo={labAtivo}
        labAcaoId={labAcaoId}
        totalUsuarios={usuarios.length}
        medalhasResumo={medalhasResumo}
        onSelectView={(v) => {
          if (v === "usuarios") {
            abrirRanking();
            return;
          }
          setCtfAtualId(null);
          setView(v);
          if (v === "status") api.status().then(setStatusData);
        }}
        onSelectLab={abrirLabSeguro}
        onStopActiveLab={handlePararLabAtivo}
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
              <PxPanelOpen size={16} />
              Mostrar Menu
            </button>
            <div className="topbar-brand">
              <AmanhecerIcon size={28} />
              <span className="brand-title" style={{ fontSize: "0.7rem" }}>
                Amanhecer Labs
              </span>
            </div>
            <span className="badge reward">{usuarioAtivo.pontos || 0} pts</span>
          </header>
        )}

        <main className="main-content">
          {view === "home" && (
            <TracksView
              usuarioAtivo={usuarioAtivo}
              trilhas={trilhas}
              labs={labs}
              labAtivo={labAtivo}
              labAcaoId={labAcaoId}
              labErro={labErroGlobal}
              bancoStatus={statusData.banco}
              onSelectLab={abrirLabSeguro}
              onStartLab={handleIniciarLabDireto}
              onStopActiveLab={handlePararLabAtivo}
              onGoUsers={abrirRanking}
            />
          )}

          {view === "usuarios" && (
            <RankingView
              usuarios={usuarios}
              usuarioAtivo={usuarioAtivo}
              totalLabs={labs.length}
              rankingMeta={rankingMeta}
              onRefresh={buscarRankingOnlineAgora}
            />
          )}

          {view === "perfil" && (
            <ProfileView
              usuarioAtivo={usuarioAtivo}
              trilhas={trilhas}
              labs={labs}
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
              onGoLab={abrirLabSeguro}
              onLabAtivoChange={atualizarLabAtivo}
              onRefreshUser={atualizarUsuarioELista}
            />
          )}

          {view === "status" && (
            <StatusView
              statusData={statusData}
              labAcaoId={labAcaoId}
              onRefresh={() => api.status().then(setStatusData)}
              onSelectLab={abrirLabSeguro}
              onGoHome={() => {
                setCtfAtualId(null);
                setView("home");
              }}
              onStopActiveLab={handlePararLabAtivo}
            />
          )}
        </main>
      </div>
    </div>
  );
}
