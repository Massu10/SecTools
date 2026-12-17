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
    throw new Error(data.detail || data.erro || "Erro na requisição.");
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

  // Catálogo, Status por Lab & Ferramentas
  catalogo: () => request("/api/catalogo"),
  status: () => request("/api/status"),
  statusLab: (labId) => request(`/api/labs/${labId}/status`),
  controlarLab: (labId, acao) =>
    request(`/api/labs/${labId}/controle`, {
      method: "POST",
      body: JSON.stringify({ acao }),
    }),
  analisarHashes: (texto) =>
    request("/api/analisar-hashes", { method: "POST", body: JSON.stringify({ texto }) }),

  // CRUD Usuários & Validação de Flags
  listarUsuarios: () => request("/api/usuarios"),
  criarUsuario: (payload) =>
    request("/api/usuarios", { method: "POST", body: JSON.stringify(payload) }),
  atualizarUsuario: (id, payload) =>
    request(`/api/usuarios/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  excluirUsuario: (id) =>
    request(`/api/usuarios/${id}`, { method: "DELETE" }),
  submeterFlag: (userId, labId, flagId, valor) =>
    request(`/api/usuarios/${userId}/submeter-flag`, {
      method: "POST",
      body: JSON.stringify({ lab_id: labId, flag_id: flagId, valor }),
    }),
};
