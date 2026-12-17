import React, { useState } from "react";
import { UserPlus } from "lucide-react";
import AuthLayout from "./AuthLayout";
import { api, setToken } from "../../api";

export default function RegisterPage({ onSuccess, onGoLogin }) {
  const [nome, setNome] = useState("");
  const [apelido, setApelido] = useState("");
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [confirmar, setConfirmar] = useState("");
  const [erro, setErro] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setErro("");
    if (senha !== confirmar) {
      setErro("As senhas não conferem.");
      return;
    }
    setLoading(true);
    try {
      const res = await api.register({ nome, apelido, email, senha });
      setToken(res.token);
      onSuccess(res.usuario);
    } catch (err) {
      setErro(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthLayout
      title="Criar conta"
      subtitle="Comece como Iniciante — seu nível sobe automaticamente ao concluir cada trilha."
    >
      {erro && <div className="alert error">{erro}</div>}

      <form onSubmit={handleSubmit}>
        <div className="field">
          <label>Nome completo</label>
          <input
            type="text"
            placeholder="Ex: Ana Silva"
            value={nome}
            onChange={(e) => setNome(e.target.value)}
            required
            minLength={2}
          />
        </div>

        <div className="field">
          <label>Nick (exibido no Ranking)</label>
          <input
            type="text"
            placeholder="Ex: anasec"
            value={apelido}
            onChange={(e) => setApelido(e.target.value)}
            required
            minLength={2}
          />
        </div>

        <div className="field">
          <label>E-mail (uso interno de login/recuperação)</label>
          <input
            type="email"
            placeholder="voce@exemplo.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </div>

        <div className="form-grid" style={{ marginBottom: 6 }}>
          <div className="field">
            <label>Senha (mín. 6)</label>
            <input
              type="password"
              value={senha}
              onChange={(e) => setSenha(e.target.value)}
              required
              minLength={6}
            />
          </div>
          <div className="field">
            <label>Confirmar senha</label>
            <input
              type="password"
              value={confirmar}
              onChange={(e) => setConfirmar(e.target.value)}
              required
              minLength={6}
            />
          </div>
        </div>

        <button className="btn btn-block" type="submit" disabled={loading}>
          <UserPlus size={16} />
          {loading ? "Criando conta..." : "Criar conta e entrar"}
        </button>
      </form>

      <div className="auth-links" style={{ justifyContent: "center" }}>
        <button type="button" className="link-btn" onClick={onGoLogin}>
          Já tenho conta — voltar ao login
        </button>
      </div>
    </AuthLayout>
  );
}
