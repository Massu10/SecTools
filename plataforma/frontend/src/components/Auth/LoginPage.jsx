import React, { useState } from "react";
import { PxLogIn } from "../Common/PixelUiIcons";
import AuthLayout from "./AuthLayout";
import { api, setToken } from "../../api";

export default function LoginPage({ onSuccess, onGoRegister, onGoForgot }) {
  const [identificador, setIdentificador] = useState("");
  const [senha, setSenha] = useState("");
  const [erro, setErro] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setErro("");
    setLoading(true);
    try {
      const res = await api.login({ identificador, senha });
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
      title="Entrar na plataforma"
      subtitle="Acesse seus laboratórios, validação de flags e pontuação."
    >
      {erro && <div className="alert error">{erro}</div>}

      <form onSubmit={handleSubmit}>
        <div className="field">
          <label>E-mail ou nickname</label>
          <input
            type="text"
            placeholder="voce@exemplo.com ou seu_nickname"
            value={identificador}
            onChange={(e) => setIdentificador(e.target.value)}
            required
          />
        </div>
        <div className="field">
          <label>Senha</label>
          <input
            type="password"
            placeholder="Sua senha"
            value={senha}
            onChange={(e) => setSenha(e.target.value)}
            required
          />
        </div>

        <button className="btn btn-block" type="submit" disabled={loading}>
          <PxLogIn size={17} />
          {loading ? "Entrando..." : "Entrar"}
        </button>
      </form>

      <div className="auth-links">
        <button type="button" className="link-btn" onClick={onGoForgot}>
          Esqueci minha senha
        </button>
        <button type="button" className="link-btn" onClick={onGoRegister}>
          Criar nova conta
        </button>
      </div>
    </AuthLayout>
  );
}
