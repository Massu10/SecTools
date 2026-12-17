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
  statusLab: (labId) => request(`/api/labs/${labId}/status`),
  controlarLab: (labId, acao, forcarTroca = false) =>
    request(`/api/labs/${labId}/controle`, {
      method: "POST",
      body: JSON.stringify({ acao, forcar_troca: forcarTroca }),
    }),
  pararLabAtivo: () => request("/api/labs/parar-ativo", { method: "POST" }),
  executarTerminal: (labId, comando, cwd = "/tmp/lab") =>
    request(`/api/labs/${labId}/terminal`, {
      method: "POST",
      body: JSON.stringify({ comando, cwd }),
    }),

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
};
