import React from "react";
import { RefreshCw, Container, Play, Square, Compass } from "lucide-react";

export default function StatusView({
  statusData,
  labAcaoId,
  onRefresh,
  onSelectLab,
  onGoHome,
  onStopActiveLab,
}) {
  const banco = statusData?.banco || {};
  const servicos = statusData?.servicos || [];
  const containersLabs = statusData?.containers_labs || [];
  const labAtivo = statusData?.lab_ativo || {};
  const host = statusData?.host || "alvo-rede";
  const emDocker = statusData?.modo_execucao === "docker";

  return (
    <section>
      <div className="card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
          <h1 style={{ margin: 0 }}>Status Docker &amp; Banco de Dados</h1>
          <button className="btn btn-sec btn-sm" onClick={onRefresh}>
            <RefreshCw size={14} /> Atualizar status
          </button>
        </div>

        <div className="status-item" style={{ marginBottom: 12 }}>
          <div>
            <strong style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <Container size={16} /> Ambiente de Execução
            </strong>
            <div style={{ fontSize: "0.82rem", color: "var(--muted)", marginTop: 2 }}>
              {emDocker
                ? "Plataforma rodando em Docker com controle automático 1-clique dos containers dos labs."
                : "Rodando localmente fora do Docker. Para gerenciar containers pelo botão Iniciar Lab, suba a plataforma via Docker."}
            </div>
          </div>
          <span className={`badge ${emDocker ? "ok" : "warn"}`}>
            {emDocker ? "Docker Ativo" : "Preview Local"}
          </span>
        </div>

        <div className="status-item" style={{ marginBottom: 14 }}>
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

        {/* Controle do Lab Ativo */}
        <div className={`lab-control-bar ${labAtivo?.lab_id ? "online" : ""}`}>
          <div className="lab-control-info">
            <div className="row" style={{ gap: 8 }}>
              <span className={`status-dot ${labAtivo?.lab_id ? "online" : "offline"}`} />
              <strong>
                {labAtivo?.lab_id
                  ? `Lab em execução: ${labAtivo.titulo || labAtivo.lab_id}`
                  : "Nenhum lab em execução (Standby)"}
              </strong>
            </div>
            <small style={{ color: "var(--muted)", display: "block", marginTop: 4 }}>
              {labAtivo?.lab_id
                ? "Todos os containers deste lab estão gerenciados automaticamente pela plataforma."
                : "Nenhum comando manual é necessário — escolha qualquer lab nas trilhas e clique em Iniciar Lab."}
            </small>
          </div>

          <div className="row">
            {labAtivo?.lab_id ? (
              <>
                <button
                  type="button"
                  className="btn btn-cyan btn-sm"
                  onClick={() => onSelectLab?.(labAtivo.lab_id)}
                >
                  <Play size={14} /> Abrir Lab
                </button>
                <button
                  type="button"
                  className="btn btn-danger btn-sm"
                  disabled={Boolean(labAcaoId)}
                  onClick={() => onStopActiveLab?.()}
                >
                  <Square size={14} />
                  {labAcaoId === "__parar__" ? "Parando..." : "Parar Lab"}
                </button>
              </>
            ) : (
              <button
                type="button"
                className="btn btn-sec btn-sm"
                onClick={() => onGoHome?.()}
              >
                <Compass size={14} /> Ir para Trilhas
              </button>
            )}
          </div>
        </div>

        <h3>Containers dos Labs (gerenciados pelo botão)</h3>
        <div className="status-grid" style={{ marginBottom: 18 }}>
          {containersLabs.map((c) => (
            <div className="status-item" key={c.nome}>
              <div>
                <strong>{c.nome}</strong>
                <div style={{ fontSize: "0.78rem", color: "var(--muted)" }}>
                  {c.ativo ? "Em execução para o lab ativo" : "Em standby (inicia pelo botão)"}
                </div>
              </div>
              <span className={`badge ${c.ativo ? "ok" : "neon"}`}>
                {c.ativo ? "Online" : "Standby"}
              </span>
            </div>
          ))}
        </div>

        {servicos.length > 0 && (
          <>
            <h3>Portas do Lab Ativo ({host})</h3>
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
          </>
        )}
      </div>
    </section>
  );
}
