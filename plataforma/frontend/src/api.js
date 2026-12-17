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

  // Catálogo & Ferramentas
  catalogo: () => request("/api/catalogo"),
  status: () => request("/api/status"),
  analisarHashes: (texto) =>
    request("/api/analisar-hashes", { method: "POST", body: JSON.stringify({ texto }) }),

  // CRUD Usuários & Progresso
  listarUsuarios: () => request("/api/usuarios"),
  criarUsuario: (payload) =>
    request("/api/usuarios", { method: "POST", body: JSON.stringify(payload) }),
  atualizarUsuario: (id, payload) =>
    request(`/api/usuarios/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  excluirUsuario: (id) =>
    request(`/api/usuarios/${id}`, { method: "DELETE" }),
  concluirLab: (userId, labId, concluido) =>
    request(`/api/usuarios/${userId}/concluir`, {
      method: "POST",
      body: JSON.stringify({ lab_id: labId, concluido }),
    }),
  salvarNota: (userId, labId, texto) =>
    request(`/api/usuarios/${userId}/notas/${labId}`, {
      method: "PUT",
      body: JSON.stringify({ texto }),
    }),
};
