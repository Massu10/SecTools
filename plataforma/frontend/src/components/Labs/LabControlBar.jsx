import React from "react";
import { Play, Square, RotateCw, ExternalLink, Terminal } from "lucide-react";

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
  onOpenTerminal,
}) {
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
          <span className="badge">
            Alvo: {comoRodar.alvo_ip || labStatus?.host || "alvo-rede"}
          </span>
        </div>
        <small style={{ color: "var(--muted)", display: "block", marginTop: 4 }}>
          {outroAtivo
            ? "Apenas 1 laboratório pode rodar por vez. Pare o lab ativo ou clique em Trocar para iniciar este."
            : "Apenas 1 laboratório roda por vez — clique no botão para iniciar ou encerrar este ambiente."}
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
              onClick={onOpenTerminal}
            >
              <Terminal size={14} />
              Terminal Web
            </button>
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
