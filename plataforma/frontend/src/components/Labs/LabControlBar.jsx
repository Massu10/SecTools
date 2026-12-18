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
  const [copiadoIp, setCopiadoIp] = useState("");
  const hostKali = labStatus?.host_kali || "127.0.0.1";
  const containersLista = comoRodar?.containers || [];
  const multiContainer = Boolean(comoRodar?.multi_container || containersLista.length > 1);
  const nosTopologia = (comoRodar?.portas || []).map((p) => {
    const hostNode = p.alvo_host || comoRodar?.alvo_host || "alvo-rede";
    const srvMatch = (labStatus?.servicos || []).find((s) => Number(s.porta) === Number(p.porta));
    return {
      porta: p.porta,
      nome: p.nome,
      alvo_host: hostNode,
      endereco: `${hostKali}:${p.porta}`,
      ativo: Boolean(srvMatch?.ativo),
    };
  });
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

  function copiarDestino(valor = destinoKali) {
    navigator.clipboard?.writeText(valor);
    setCopiadoIp(valor);
    setTimeout(() => setCopiadoIp((prev) => (prev === valor ? "" : prev)), 1500);
  }

  return (
    <div className={`lab-control-bar ${labOnline ? "online" : ""} ${multiContainer ? "is-cyber-range" : ""}`}>
      <div className="lab-control-info">
        <div className="row" style={{ gap: 9 }}>
          <RetroLabStatusLed online={labOnline} loading={carregando} size={18} />
          <strong>
            {carregando
              ? acaoEmCurso === "parar"
                ? "Encerrando container(s)..."
                : acaoEmCurso === "resetar"
                  ? "Recriando ambiente limpo..."
                  : multiContainer
                    ? `Subindo Range (${containersLista.length} nós)...`
                    : "Subindo container do Lab..."
              : labOnline
                ? multiContainer
                  ? `Cyber Range Online (${containersLista.length} nós)`
                  : "Este Lab está Online"
                : outroAtivo
                  ? `Outro lab ativo: ${dockerInfo.lab_ativo_titulo}`
                  : multiContainer
                    ? `Cyber Range em Standby (${containersLista.length} nós)`
                    : "Ambiente em Standby"}
          </strong>
          {multiContainer && (
            <span className="badge range-badge">
              RANGE {containersLista.length} NÓS
            </span>
          )}
          {!multiContainer && (
            <button
              type="button"
              className="badge accent"
              style={{ cursor: "pointer", display: "inline-flex", alignItems: "center", gap: 5 }}
              onClick={() => copiarDestino(destinoKali)}
              title="Clique para copiar o endereço alvo para usar na sua VM Kali"
            >
              Alvo (Kali): {destinoKali}
              {copiadoIp === destinoKali ? <PxCheck size={12} /> : <PxCopy size={12} />}
            </button>
          )}
        </div>
        {multiContainer && nosTopologia.length > 0 && (
          <div className="range-nodes-bar" aria-label="Topologia multi-container">
            {nosTopologia.map((no, idx) => (
              <React.Fragment key={`${no.alvo_host}-${no.porta}`}>
                <button
                  type="button"
                  className={`range-node-chip ${no.ativo ? "is-online" : ""}`}
                  onClick={() => copiarDestino(no.endereco)}
                  title={`${no.nome} — clique para copiar ${no.endereco}`}
                >
                  <RetroLabStatusLed online={no.ativo} loading={carregando} size={10} />
                  <span>{no.alvo_host}:{no.porta}</span>
                  {copiadoIp === no.endereco ? <PxCheck size={11} /> : <PxCopy size={11} />}
                </button>
                {idx < nosTopologia.length - 1 && (
                  <span className="range-node-arrow" aria-hidden="true">⇄</span>
                )}
              </React.Fragment>
            ))}
          </div>
        )}
        <small style={{ color: "var(--muted)", display: "block", marginTop: 4 }}>
          {outroAtivo
            ? "Clique em Trocar para encerrar o lab anterior e subir esta topologia."
            : labOnline
              ? multiContainer
                ? "Todos os nós estão ativos na mesma rede Docker isolada. Clique em qualquer nó acima para copiar o IP:porta."
                : `Pronto! Aponte as ferramentas da sua VM Kali para ${destinoKali}.`
              : multiContainer
                ? `Clique em Iniciar Range para subir os ${containersLista.length} containers simultaneamente na mesma rede.`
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
            {acaoEmCurso === "iniciar"
              ? multiContainer
                ? `Subindo ${containersLista.length} nós...`
                : "Subindo Container..."
              : multiContainer
                ? `Iniciar Range (${containersLista.length} nós)`
                : "Iniciar Lab"}
          </button>
        )}
      </div>
    </div>
  );
}
