import React, { useState } from "react";
import { Play, Square, RotateCw, ExternalLink, Copy, Check } from "lucide-react";

export default function LabControlBar({
  labOnline,
  outroAtivo,
  dockerDisponivel,
  labStatus,
  dockerInfo,
  comoRodar,
  acaoEmCurso,
  onExecutarAcao,
  onGoLab,
}) {
  const [copiadoIp, setCopiadoIp] = useState(false);
  const hostKali = labStatus?.host_kali || "127.0.0.1";
  const ehWebLab = comoRodar?.alvo_host === "web-labs";
  const destinoKali = ehWebLab ? `${hostKali}:8085` : hostKali;

  function copiarDestino() {
    navigator.clipboard?.writeText(destinoKali);
    setCopiadoIp(true);
    setTimeout(() => setCopiadoIp(false), 1500);
  }

  return (
    <div className={`lab-control-bar ${labOnline ? "online" : ""}`}>
      <div className="lab-control-info">
        <div className="row" style={{ gap: 8 }}>
          <span className={`status-dot ${labOnline ? "online" : "offline"}`} />
          <strong>
            {labOnline
              ? "Este Lab está Online"
              : outroAtivo
                ? `Outro lab ativo: ${dockerInfo.lab_ativo_titulo}`
                : "Ambiente em Standby"}
          </strong>
          <button
            type="button"
            className="badge accent"
            style={{ cursor: "pointer", display: "inline-flex", alignItems: "center", gap: 5 }}
            onClick={copiarDestino}
            title="Clique para copiar o endereço alvo para usar na sua VM Kali"
          >
            Alvo (Kali): {destinoKali}
            {copiadoIp ? <Check size={11} /> : <Copy size={11} />}
          </button>
        </div>
        <small style={{ color: "var(--muted)", display: "block", marginTop: 4 }}>
          {outroAtivo
            ? "Apenas 1 laboratório pode rodar por vez. Clique em Trocar para encerrar o anterior e iniciar este."
            : labOnline
              ? `Pronto! Aponte as ferramentas da sua VM Kali para ${destinoKali}.`
              : "Clique em Iniciar Lab para subir o alvo automaticamente e liberar as portas para sua VM Kali."}
        </small>
      </div>

      <div className="row">
        {labOnline ? (
          <>
            {comoRodar.url_local && (
              <a
                href={comoRodar.url_local}
                target="_blank"
                rel="noreferrer"
                className="btn btn-cyan btn-sm"
                style={{ textDecoration: "none" }}
              >
                <ExternalLink size={14} />
                Abrir Página do Lab
              </a>
            )}
            <button
              type="button"
              className="btn btn-sec btn-sm"
              disabled={Boolean(acaoEmCurso)}
              onClick={() => onExecutarAcao("reiniciar")}
            >
              <RotateCw size={14} />
              {acaoEmCurso === "reiniciar" ? "Reiniciando..." : "Reiniciar"}
            </button>
            <button
              type="button"
              className="btn btn-danger btn-sm"
              disabled={Boolean(acaoEmCurso)}
              onClick={() => onExecutarAcao("parar")}
            >
              <Square size={14} />
              {acaoEmCurso === "parar" ? "Parando..." : "Parar Lab"}
            </button>
          </>
        ) : outroAtivo ? (
          <>
            <button
              type="button"
              className="btn btn-sec btn-sm"
              onClick={() => onGoLab?.(dockerInfo.lab_ativo_id)}
            >
              Ir para lab ativo
            </button>
            <button
              type="button"
              className="btn btn-cyan btn-sm"
              disabled={Boolean(acaoEmCurso) || !dockerDisponivel}
              onClick={() => onExecutarAcao("iniciar", true)}
            >
              <Play size={14} />
              {acaoEmCurso === "trocar" ? "Trocando..." : "Parar outro e Iniciar este"}
            </button>
          </>
        ) : (
          <button
            type="button"
            className="btn btn-cyan"
            disabled={Boolean(acaoEmCurso) || (labStatus && !dockerDisponivel)}
            onClick={() => onExecutarAcao("iniciar")}
          >
            <Play size={15} />
            {acaoEmCurso === "iniciar" ? "Iniciando..." : "Iniciar Lab"}
          </button>
        )}
      </div>
    </div>
  );
}
