import React, { useState } from "react";
import {
  PxPlay,
  PxSquare,
  PxRefresh,
  PxExternalLink,
  PxCopy,
  PxCheck,
} from "../Common/PixelUiIcons";
import { RetroLabStatusLed, RetroPixelIcon } from "../Common/RetroIcons";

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
  const destinoKali =
    comoRodar?.alvo_host === "cloud-api-lab"
      ? `${hostKali}:8089`
      : comoRodar?.alvo_host === "siem-lab"
        ? `${hostKali}:8087`
        : comoRodar?.alvo_host === "linux-box"
          ? `${hostKali}:2222`
          : comoRodar?.alvo_host === "app-interativo"
            ? `${hostKali}:8086`
            : comoRodar?.alvo_host === "web-labs"
              ? `${hostKali}:8085`
              : hostKali;
  const carregando = Boolean(acaoEmCurso);

  function copiarDestino() {
    navigator.clipboard?.writeText(destinoKali);
    setCopiadoIp(true);
    setTimeout(() => setCopiadoIp(false), 1500);
  }

  return (
    <div className={`lab-control-bar ${labOnline ? "online" : ""}`}>
      <div className="lab-control-info">
        <div className="row" style={{ gap: 9 }}>
          <RetroLabStatusLed online={labOnline} loading={carregando} size={18} />
          <strong>
            {carregando
              ? acaoEmCurso === "parar"
                ? "Encerrando container..."
                : acaoEmCurso === "resetar"
                  ? "Recriando container limpo..."
                  : "Subindo container do Lab..."
              : labOnline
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
            {copiadoIp ? <PxCheck size={12} /> : <PxCopy size={12} />}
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
                <PxExternalLink size={15} />
                Abrir Página do Lab
              </a>
            )}
            <button
              type="button"
              className="btn btn-sec btn-sm"
              disabled={carregando}
              onClick={() => onExecutarAcao("reiniciar")}
            >
              {acaoEmCurso === "reiniciar" ? (
                <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
              ) : (
                <PxRefresh size={15} />
              )}
              {acaoEmCurso === "reiniciar" ? "Reiniciando..." : "Reiniciar"}
            </button>
            <button
              type="button"
              className="btn btn-sec btn-sm"
              disabled={carregando}
              onClick={() => onExecutarAcao("resetar")}
              title="Recria o container do zero a partir da imagem original (limpa qualquer alteração local)"
            >
              {acaoEmCurso === "resetar" ? (
                <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
              ) : (
                <PxRefresh size={15} />
              )}
              {acaoEmCurso === "resetar" ? "Resetando..." : "Resetar Limpo"}
            </button>
            <button
              type="button"
              className="btn btn-danger btn-sm"
              disabled={carregando}
              onClick={() => onExecutarAcao("parar")}
            >
              {acaoEmCurso === "parar" ? (
                <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
              ) : (
                <PxSquare size={14} />
              )}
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
              disabled={carregando || !dockerDisponivel}
              onClick={() => onExecutarAcao("iniciar", true)}
            >
              {acaoEmCurso === "trocar" ? (
                <RetroPixelIcon name="hourglass" size={14} className="pixel-hourglass-anim" />
              ) : (
                <PxPlay size={15} />
              )}
              {acaoEmCurso === "trocar" ? "Trocando..." : "Parar outro e Iniciar este"}
            </button>
          </>
        ) : (
          <button
            type="button"
            className="btn btn-cyan"
            disabled={carregando || (labStatus && !dockerDisponivel)}
            onClick={() => onExecutarAcao("iniciar")}
          >
            {acaoEmCurso === "iniciar" ? (
              <RetroPixelIcon name="hourglass" size={15} className="pixel-hourglass-anim" />
            ) : (
              <PxPlay size={16} />
            )}
            {acaoEmCurso === "iniciar" ? "Subindo Container..." : "Iniciar Lab"}
          </button>
        )}
      </div>
    </div>
  );
}
