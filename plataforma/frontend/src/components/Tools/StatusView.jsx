import React, { useState } from "react";
import {
  PxRefresh,
  PxContainer,
  PxPlay,
  PxSquare,
  PxCompass,
  PxActivity,
  PxCopy,
  PxCheck,
} from "../Common/PixelUiIcons";
import { RetroLabStatusLed, RetroPixelIcon } from "../Common/RetroIcons";
import { api } from "../../api";

export default function StatusView({
  statusData,
  labAcaoId,
  onRefresh,
  onSelectLab,
  onGoHome,
  onStopActiveLab,
}) {
  const [diagData, setDiagData] = useState(null);
  const [diagLoading, setDiagLoading] = useState(false);
  const [diagErro, setDiagErro] = useState("");
  const [cmdCopiado, setCmdCopiado] = useState(false);
  const [checkMarcados, setCheckMarcados] = useState({});

  const banco = statusData?.banco || {};
  const servicos = statusData?.servicos || [];
  const containersLabs = statusData?.containers_labs || [];
  const labAtivo = statusData?.lab_ativo || {};
  const host = statusData?.host || "alvo-rede";
  const emDocker = statusData?.modo_execucao === "docker";

  async function handleTestarConectividade() {
    setDiagLoading(true);
    setDiagErro("");
    try {
      const res = await api.obterDiagnosticoRede();
      setDiagData(res);
    } catch (err) {
      setDiagErro(err.message || "Não foi possível executar o diagnóstico de rede.");
    } finally {
      setDiagLoading(false);
    }
  }

  function handleCopiarComandoKali() {
    if (!diagData?.comando_kali) return;
    navigator.clipboard?.writeText(diagData.comando_kali);
    setCmdCopiado(true);
    setTimeout(() => setCmdCopiado(false), 1600);
  }

  function toggleCheckItem(idx) {
    setCheckMarcados((prev) => ({ ...prev, [idx]: !prev[idx] }));
  }

  return (
    <section>
      <div className="card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
          <h1 style={{ margin: 0 }}>Status Docker &amp; Banco de Dados</h1>
          <button className="btn btn-sec btn-sm" onClick={onRefresh}>
            <PxRefresh size={15} /> Atualizar status
          </button>
        </div>

        <div className="status-item" style={{ marginBottom: 12 }}>
          <div>
            <strong style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <PxContainer size={16} /> Ambiente de Execução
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
            <div className="row" style={{ gap: 9 }}>
              <RetroLabStatusLed
                online={Boolean(labAtivo?.lab_id)}
                loading={Boolean(labAcaoId)}
                size={18}
              />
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
                  <PxPlay size={15} /> Abrir Lab
                </button>
                <button
                  type="button"
                  className="btn btn-danger btn-sm"
                  disabled={Boolean(labAcaoId)}
                  onClick={() => onStopActiveLab?.()}
                >
                  {labAcaoId === "__parar__" ? (
                    <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
                  ) : (
                    <PxSquare size={14} />
                  )}
                  {labAcaoId === "__parar__" ? "Parando..." : "Parar Lab"}
                </button>
              </>
            ) : (
              <button
                type="button"
                className="btn btn-purple btn-sm"
                onClick={() => onGoHome?.()}
              >
                <PxCompass size={15} /> Ir para Trilhas
              </button>
            )}
          </div>
        </div>

        <h3>Containers dos Labs (gerenciados pelo botão)</h3>
        <div className="status-grid" style={{ marginBottom: 18 }}>
          {containersLabs.map((c) => (
            <div className="status-item" key={c.nome}>
              <div className="row" style={{ gap: 10 }}>
                <RetroLabStatusLed online={Boolean(c.ativo)} loading={Boolean(labAcaoId)} size={16} />
                <div>
                  <strong>{c.nome}</strong>
                  <div style={{ fontSize: "0.78rem", color: "var(--muted)" }}>
                    {c.ativo ? "Em execução para o lab ativo" : "Em standby (inicia pelo botão)"}
                  </div>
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

      {/* Card de Diagnóstico 1-Clique Kali <-> Host */}
      <div className="card diag-card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 12 }}>
          <div>
            <h2 style={{ margin: "0 0 4px", display: "flex", alignItems: "center", gap: 8 }}>
              <PxActivity size={18} />
              Diagnóstico 1-Clique Kali ↔ Host
            </h2>
            <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.86rem" }}>
              Sonda os containers alvo, verifica portas TCP acessíveis e gera o bloco pronto de
              verificação para a VM Kali Linux.
            </p>
          </div>
          <button
            type="button"
            className="btn btn-cyan btn-sm"
            disabled={diagLoading}
            onClick={handleTestarConectividade}
          >
            {diagLoading ? (
              <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
            ) : (
              <PxActivity size={14} />
            )}
            {diagLoading ? "Testando..." : "Testar Conectividade"}
          </button>
        </div>

        {diagErro && <div className="alert error">{diagErro}</div>}

        {!diagData && !diagLoading && (
          <div className="diag-empty">
            Clique em <strong>Testar Conectividade</strong> para inspecionar os containers, testar as
            portas TCP e gerar o comando pronto para o seu Kali Linux.
          </div>
        )}

        {diagData && (
          <div className="diag-results">
            <div className="row" style={{ gap: 8, marginBottom: 14 }}>
              <span className="badge neon">Host Kali: {diagData.host_kali || "192.168.56.1"}</span>
              <span className={`badge ${diagData.modo_execucao === "docker" ? "ok" : "warn"}`}>
                Modo: {diagData.modo_execucao || "local"}
              </span>
              {diagData.lab_ativo?.lab_id ? (
                <span className="badge ok">
                  Lab Ativo: {diagData.lab_ativo.titulo || diagData.lab_ativo.lab_id}
                </span>
              ) : (
                <span className="badge">Nenhum lab ativo (Standby)</span>
              )}
            </div>

            <div className="diag-table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Container Alvo</th>
                    <th>Hostname / IP Interno</th>
                    <th>Status</th>
                    <th>Portas TCP</th>
                  </tr>
                </thead>
                <tbody>
                  {(diagData.alvos || []).map((alvo) => (
                    <tr key={alvo.container}>
                      <td>
                        <div className="row" style={{ gap: 8 }}>
                          <RetroLabStatusLed online={Boolean(alvo.ativo)} size={13} />
                          <strong>{alvo.container}</strong>
                        </div>
                      </td>
                      <td>
                        <code>{alvo.hostname}</code>
                        {alvo.ip_interno && (
                          <div style={{ fontSize: "0.75rem", color: "var(--muted)" }}>
                            {alvo.ip_interno}
                          </div>
                        )}
                      </td>
                      <td>
                        <span className={`badge ${alvo.ativo ? "ok" : "neon"}`}>
                          {alvo.ativo ? "Online" : alvo.status || "Standby"}
                        </span>
                      </td>
                      <td>
                        <div className="diag-ports-list">
                          {(alvo.portas || []).length === 0 ? (
                            <span style={{ color: "var(--muted)", fontSize: "0.78rem" }}>—</span>
                          ) : (
                            (alvo.portas || []).map((p) => (
                              <span
                                key={`${alvo.container}-${p.porta}`}
                                className={`badge ${p.acessivel ? "ok" : "danger"}`}
                                title={
                                  p.acessivel
                                    ? `Porta TCP ${p.porta} acessível`
                                    : `Porta TCP ${p.porta} fechada / container em standby`
                                }
                              >
                                {p.porta}/{p.protocolo || "tcp"} · {p.acessivel ? "OK" : "OFF"}
                              </span>
                            ))
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {diagData.comando_kali && (
              <div className="diag-kali-block">
                <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}>
                  <strong style={{ display: "flex", alignItems: "center", gap: 8, fontSize: "0.88rem" }}>
                    <RetroPixelIcon name="terminal" size={16} />
                    Comando pronto para colar no Kali Linux
                  </strong>
                  <button
                    type="button"
                    className={`btn btn-sm ${cmdCopiado ? "btn-cyan" : "btn-sec"}`}
                    onClick={handleCopiarComandoKali}
                  >
                    {cmdCopiado ? <PxCheck size={13} /> : <PxCopy size={13} />}
                    {cmdCopiado ? "Copiado!" : "Copiar comando"}
                  </button>
                </div>
                <pre className="cheatsheet-code">
                  <code>{diagData.comando_kali}</code>
                </pre>
              </div>
            )}

            {Array.isArray(diagData.checklist) && diagData.checklist.length > 0 && (
              <div className="diag-checklist-box">
                <strong style={{ display: "block", marginBottom: 8, fontSize: "0.88rem" }}>
                  Checklist Interativo de Troubleshooting
                </strong>
                <ul className="diag-checklist">
                  {diagData.checklist.map((item, idx) => {
                    const checked = Boolean(checkMarcados[idx]);
                    return (
                      <li key={idx} className={checked ? "is-checked" : ""}>
                        <label>
                          <input
                            type="checkbox"
                            checked={checked}
                            onChange={() => toggleCheckItem(idx)}
                          />
                          <span>{item}</span>
                        </label>
                      </li>
                    );
                  })}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </section>
  );
}
