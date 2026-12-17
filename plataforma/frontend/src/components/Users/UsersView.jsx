import React, { useState } from "react";
import { UserPlus, Pencil, Trash2, Trophy } from "lucide-react";
import { api } from "../../api";

export default function UsersView({ usuarios, usuarioAtivo, totalLabs, onRefresh }) {
  const [editId, setEditId] = useState("");
  const [nome, setNome] = useState("");
  const [apelido, setApelido] = useState("");
  const [email, setEmail] = useState("");
  const [nivel, setNivel] = useState("Iniciante");
  const [senha, setSenha] = useState("");
  const [msg, setMsg] = useState("");
  const [erro, setErro] = useState("");

  function iniciarEdicao(u) {
    setEditId(u.id);
    setNome(u.nome);
    setApelido(u.apelido);
    setEmail(u.email || "");
    setNivel(u.nivel || "Iniciante");
    setSenha("");
    setMsg("");
    setErro("");
  }

  function cancelar() {
    setEditId("");
    setNome("");
    setApelido("");
    setEmail("");
    setNivel("Iniciante");
    setSenha("");
  }

  async function salvar(e) {
    e.preventDefault();
    setMsg("");
    setErro("");
    try {
      if (editId) {
        await api.atualizarUsuario(editId, { nome, apelido, email, nivel });
        setMsg("Usuário atualizado com sucesso!");
      } else {
        await api.criarUsuario({ nome, apelido, email, nivel, senha: senha || null });
        setMsg("Usuário criado com sucesso!");
      }
      cancelar();
      await onRefresh();
    } catch (err) {
      setErro(err.message);
    }
  }

  async function remover(id) {
    if (!window.confirm("Deseja remover este usuário?")) return;
    try {
      await api.excluirUsuario(id);
      await onRefresh();
    } catch (err) {
      setErro(err.message);
    }
  }

  return (
    <section>
      <div className="card">
        <h1>Usuários & Ranking</h1>
        <p style={{ color: "var(--muted)", marginTop: 0 }}>
          CRUD completo de perfis persistidos no <strong>MongoDB</strong> (ou JSON local em fallback).
        </p>

        {erro && <div className="alert error">{erro}</div>}
        {msg && <div className="alert success">{msg}</div>}

        <form onSubmit={salvar}>
          <div className="form-grid">
            <input
              type="text"
              placeholder="Nome completo"
              value={nome}
              onChange={(e) => setNome(e.target.value)}
              required
              minLength={2}
            />
            <input
              type="text"
              placeholder="Apelido / Handle"
              value={apelido}
              onChange={(e) => setApelido(e.target.value)}
              required
              minLength={2}
            />
            <input
              type="email"
              placeholder="E-mail (opcional no CRUD)"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
            <select value={nivel} onChange={(e) => setNivel(e.target.value)}>
              <option value="Iniciante">Iniciante</option>
              <option value="Intermediário">Intermediário</option>
              <option value="Avançado">Avançado</option>
            </select>
            {!editId && (
              <input
                type="password"
                placeholder="Senha inicial (opcional)"
                value={senha}
                onChange={(e) => setSenha(e.target.value)}
              />
            )}
          </div>
          <div className="row">
            <button type="submit" className="btn">
              <UserPlus size={15} />
              {editId ? "Salvar Alterações" : "Adicionar Usuário"}
            </button>
            {editId && (
              <button type="button" className="btn btn-sec" onClick={cancelar}>
                Cancelar
              </button>
            )}
          </div>
        </form>
      </div>

      <div className="card">
        <h3 style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <Trophy size={18} />
          Ranking de Pontuação
        </h3>
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Usuário</th>
              <th>E-mail</th>
              <th>Nível</th>
              <th>Labs</th>
              <th>Pontos</th>
              <th>Ações</th>
            </tr>
          </thead>
          <tbody>
            {usuarios.length === 0 ? (
              <tr>
                <td colSpan={7} style={{ color: "var(--muted)" }}>
                  Nenhum usuário cadastrado ainda.
                </td>
              </tr>
            ) : (
              usuarios.map((u, idx) => {
                const ativo = usuarioAtivo?.id === u.id;
                return (
                  <tr key={u.id}>
                    <td>
                      <strong>#{idx + 1}</strong>
                    </td>
                    <td>
                      <strong>{u.nome}</strong>{" "}
                      <span style={{ color: "var(--muted)" }}>(@{u.apelido})</span>
                      {ativo && (
                        <span className="badge ok" style={{ marginLeft: 6 }}>
                          Você
                        </span>
                      )}
                    </td>
                    <td style={{ color: "var(--muted)" }}>{u.email || "—"}</td>
                    <td>
                      <span className="badge neon">{u.nivel}</span>
                    </td>
                    <td>
                      {(u.labs_concluidos || []).length}/{totalLabs}
                    </td>
                    <td>
                      <strong style={{ color: "var(--neon-cyan)" }}>{u.pontos || 0} pts</strong>
                    </td>
                    <td>
                      <div className="row">
                        <button className="btn btn-sec btn-sm" onClick={() => iniciarEdicao(u)}>
                          <Pencil size={13} />
                        </button>
                        <button className="btn btn-danger btn-sm" onClick={() => remover(u.id)}>
                          <Trash2 size={13} />
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
