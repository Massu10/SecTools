import React from "react";
import { RefreshCw, Container } from "lucide-react";

export default function StatusView({ statusData, onRefresh }) {
  const banco = statusData?.banco || {};
  const servicos = statusData?.servicos || [];
  const host = statusData?.host || "alvo-rede";
  const emDocker = statusData?.modo_execucao === "docker";

  return (
    <section>
      <div className="card">
        <h1>Status Docker & Banco de Dados</h1>

        <div className="status-item" style={{ marginBottom: 12 }}>
          <div>
            <strong style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <Container size={16} /> Ambiente de Execução
            </strong>
            <div style={{ fontSize: "0.82rem", color: "var(--muted)", marginTop: 2 }}>
              {emDocker
                ? `Rodando dentro do Docker Compose (alvo verificado em ${host}).`
                : `Rodando localmente fora do Docker (verificando alvo em ${host}). Para subir tudo junto com MongoDB e o Lab 01, use docker compose.`}
            </div>
          </div>
          <span className={`badge ${emDocker ? "ok" : "warn"}`}>
            {emDocker ? "Docker" : "Preview Local"}
          </span>
        </div>

        <div className="status-item" style={{ marginBottom: 16 }}>
          <div>
            <strong>Banco de Dados ({banco.modo || "local"})</strong>
            <div style={{ fontSize: "0.82rem", color: "var(--muted)", marginTop: 2 }}>
              {banco.detalhe || "Verificando conexão..."}
            </div>
          </div>
          <span className={`badge ${banco.conectado_mongodb ? "ok" : "warn"}`}>
            {banco.conectado_mongodb ? "MongoDB" : "JSON Local"}
          </span>
        </div>

        <div className="card" style={{ background: "var(--panel-2)", padding: "14px 16px", marginBottom: 14 }}>
          <strong style={{ fontSize: "0.86rem", color: "var(--neon-cyan)" }}>
            Comandos Docker da Amanhecer Labs
          </strong>
          <pre style={{ marginBottom: 0 }}>
            <code>{`# Subir Plataforma + MongoDB + Lab 01 (alvo e atacante)
cd plataforma
docker compose up --build -d

# Abrir terminal atacante dentro da rede isolada
docker exec -it amanhecer-lab01-atacante bash

# Parar todos os containers
docker compose down`}</code>
          </pre>
        </div>

        <button className="btn btn-sec btn-sm" onClick={onRefresh}>
          <RefreshCw size={14} /> Atualizar status
        </button>

        <div className="status-grid">
          {servicos.map((s) => (
            <div className="status-item" key={s.porta}>
              <div>
                <strong>
                  {host}:{s.porta}
                </strong>
                <div style={{ fontSize: "0.8rem", color: "var(--muted)" }}>{s.nome}</div>
              </div>
              <span className={`badge ${s.ativo ? "ok" : "danger"}`}>
                {s.ativo ? "Ativo" : "Parado"}
              </span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
