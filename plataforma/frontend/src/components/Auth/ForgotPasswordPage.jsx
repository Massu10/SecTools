import React, { useState } from "react";
import { KeyRound, ShieldCheck } from "lucide-react";
import AuthLayout from "./AuthLayout";
import { api } from "../../api";

export default function ForgotPasswordPage({ onGoLogin }) {
  const [etapa, setEtapa] = useState(1);
  const [identificador, setIdentificador] = useState("");
  const [codigoLocal, setCodigoLocal] = useState("");
  const [codigo, setCodigo] = useState("");
  const [novaSenha, setNovaSenha] = useState("");
  const [erro, setErro] = useState("");
  const [sucesso, setSucesso] = useState("");
  const [loading, setLoading] = useState(false);

  async function solicitarCodigo(e) {
    e.preventDefault();
    setErro("");
    setSucesso("");
    setLoading(true);
    try {
      const res = await api.forgotPassword(identificador);
      setCodigoLocal(res.codigo_local || "");
      setEtapa(2);
    } catch (err) {
      setErro(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function redefinirSenha(e) {
    e.preventDefault();
    setErro("");
    setLoading(true);
    try {
      const res = await api.resetPassword({
        identificador,
        codigo,
        nova_senha: novaSenha,
      });
      setSucesso(res.mensagem);
      setEtapa(3);
    } catch (err) {
      setErro(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthLayout
      title="Recuperar senha"
      subtitle="Gere um código de verificação temporário para redefinir sua senha."
    >
      {erro && <div className="alert error">{erro}</div>}
      {sucesso && <div className="alert success">{sucesso}</div>}

      {etapa === 1 && (
        <form onSubmit={solicitarCodigo}>
          <div className="field">
            <label>E-mail ou nickname da conta</label>
            <input
              type="text"
              placeholder="voce@exemplo.com ou seu_nickname"
              value={identificador}
              onChange={(e) => setIdentificador(e.target.value)}
              required
            />
          </div>
          <button className="btn btn-block" type="submit" disabled={loading}>
            <KeyRound size={16} />
            {loading ? "Gerando código..." : "Gerar código de recuperação"}
          </button>
        </form>
      )}

      {etapa === 2 && (
        <form onSubmit={redefinirSenha}>
          {codigoLocal && (
            <div className="alert info">
              <strong>Modo laboratório local:</strong> seu código de 6 dígitos é{" "}
              <code style={{ fontSize: "1rem" }}>{codigoLocal}</code> (válido por 15 min).
            </div>
          )}
          <div className="field">
            <label>Código de 6 dígitos</label>
            <input
              type="text"
              placeholder="000000"
              value={codigo}
              onChange={(e) => setCodigo(e.target.value)}
              required
              maxLength={6}
            />
          </div>
          <div className="field">
            <label>Nova senha (mín. 6 caracteres)</label>
            <input
              type="password"
              value={novaSenha}
              onChange={(e) => setNovaSenha(e.target.value)}
              required
              minLength={6}
            />
          </div>
          <button className="btn btn-cyan btn-block" type="submit" disabled={loading}>
            <ShieldCheck size={16} />
            {loading ? "Redefinindo..." : "Confirmar nova senha"}
          </button>
        </form>
      )}

      <div className="auth-links" style={{ justifyContent: "center" }}>
        <button type="button" className="link-btn" onClick={onGoLogin}>
          Voltar para o login
        </button>
      </div>
    </AuthLayout>
  );
}
