const TOKEN_KEY = "amanhecer_token";

export function getToken() {
  return localStorage.getItem(TOKEN_KEY) || "";
}

export function setToken(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const res = await fetch(path, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detalhe =
      typeof data.detail === "object" && data.detail !== null
        ? data.detail.mensagem || JSON.stringify(data.detail)
        : data.detail;
    const err = new Error(detalhe || data.erro || "Erro na requisição.");
    err.status = res.status;
    err.payload = data.detail;
    throw err;
  }
  return data;
}

export const api = {
  // Autenticação
  register: (payload) =>
    request("/api/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) =>
    request("/api/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: () => request("/api/auth/me"),
  logout: () => request("/api/auth/logout", { method: "POST" }),
  logoutAll: () => request("/api/auth/logout-all", { method: "POST" }),
  forgotPassword: (identificador) =>
    request("/api/auth/forgot-password", {
      method: "POST",
      body: JSON.stringify({ identificador }),
    }),
  resetPassword: (payload) =>
    request("/api/auth/reset-password", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // Catálogo & Controle de Labs
  catalogo: () => request("/api/catalogo"),
  status: () => request("/api/status"),
  obterDiagnosticoRede: () => request("/api/diagnostico-rede"),
  statusLab: (labId) => request(`/api/labs/${labId}/status`),
  controlarLab: (labId, acao, forcarTroca = false) =>
    request(`/api/labs/${labId}/controle`, {
      method: "POST",
      body: JSON.stringify({ acao, forcar_troca: forcarTroca }),
    }),
  resetarLab: (labId) =>
    request(`/api/labs/${labId}/resetar`, { method: "POST" }),
  pararLabAtivo: () => request("/api/labs/parar-ativo", { method: "POST" }),

  // Usuários, Ranking Online & Validação de Flags
  listarUsuarios: (forcar = false) =>
    request(`/api/usuarios${forcar ? "?forcar=true" : ""}`),
  sincronizarRanking: () =>
    request("/api/ranking/sincronizar", { method: "POST" }),
  criarUsuario: (payload) =>
    request("/api/usuarios", { method: "POST", body: JSON.stringify(payload) }),
  atualizarUsuario: (id, payload) =>
    request(`/api/usuarios/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  excluirUsuario: (id) =>
    request(`/api/usuarios/${id}`, { method: "DELETE" }),
  submeterFlag: (userId, labId, flagId, valor, tempoSegundos = null) =>
    request(`/api/usuarios/${userId}/submeter-flag`, {
      method: "POST",
      body: JSON.stringify({
        lab_id: labId,
        flag_id: flagId,
        valor,
        ...(tempoSegundos ? { tempo_segundos: tempoSegundos } : {}),
      }),
    }),
  registrarAjuda: (userId, labId, tipo, indice = null) =>
    request(`/api/usuarios/${userId}/registrar-ajuda`, {
      method: "POST",
      body: JSON.stringify({ lab_id: labId, tipo, indice }),
    }),

  // Preferências, Favoritos, Write-ups, Quiz, Backup & Speedrun
  atualizarPreferencias: (userId, payload) =>
    request(`/api/usuarios/${userId}/preferencias`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
  alternarFavorito: (userId, labId) =>
    request(`/api/usuarios/${userId}/favoritos/${labId}`, {
      method: "POST",
    }),
  salvarWriteup: (userId, labId, conteudo) =>
    request(`/api/usuarios/${userId}/writeup/${labId}`, {
      method: "PUT",
      body: JSON.stringify({ conteudo }),
    }),
  responderQuiz: (userId, labId, quizId, opcaoIndice) =>
    request(`/api/usuarios/${userId}/responder-quiz`, {
      method: "POST",
      body: JSON.stringify({
        lab_id: labId,
        quiz_id: quizId,
        opcao_indice: opcaoIndice,
      }),
    }),
  exportarBackup: (userId) => request(`/api/usuarios/${userId}/backup`),
  restaurarBackup: (userId, progresso) =>
    request(`/api/usuarios/${userId}/restaurar-backup`, {
      method: "POST",
      body: JSON.stringify({ progresso }),
    }),
  rankingSpeedrun: () => request("/api/ranking/speedrun"),

  // Exames Cronometrados, Certificados & Flashcards SRS (Onda B)
  iniciarExame: (userId, carreiraId, qtdQuestoes = 12) =>
    request(`/api/usuarios/${userId}/exames/iniciar`, {
      method: "POST",
      body: JSON.stringify({ carreira_id: carreiraId, qtd_questoes: qtdQuestoes }),
    }),
  submeterExame: (userId, examId, respostas) =>
    request(`/api/usuarios/${userId}/exames/${examId}/submeter`, {
      method: "POST",
      body: JSON.stringify({ respostas }),
    }),
  verificarCertificado: (codigo) =>
    request(`/api/certificados/verificar/${encodeURIComponent(String(codigo || "").trim())}`),
  obterFlashcards: (userId, equipe = "todas", limite = 20) =>
    request(
      `/api/usuarios/${userId}/flashcards?equipe=${encodeURIComponent(equipe)}&limite=${encodeURIComponent(limite)}`
    ),
  revisarFlashcard: (userId, cardId, qualidade) =>
    request(`/api/usuarios/${userId}/flashcards/revisar`, {
      method: "POST",
      body: JSON.stringify({ card_id: cardId, qualidade }),
    }),
  obterPlanoEstudo: (userId, certificacao = "") =>
    request(
      `/api/usuarios/${userId}/plano-estudo${
        certificacao ? `?certificacao=${encodeURIComponent(certificacao)}` : ""
      }`
    ),
};
