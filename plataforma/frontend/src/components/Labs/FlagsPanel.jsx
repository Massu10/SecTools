import React from "react";
import { Flag, CheckCircle2 } from "lucide-react";

export default function FlagsPanel({
  lab,
  flagsDef,
  capturadasSet,
  inputsFlag,
  feedbacks,
  enviandoId,
  onInputChange,
  onSubmitFlag,
}) {
  if (flagsDef.length === 0) {
    return (
      <div className="alert info">
        Este cenário ainda não possui flags configuradas para validação automática. Para ativar,
        adicione os hashes SHA-256 das flags em <code>{lab.arquivo_fonte}</code>.
      </div>
    );
  }

  return (
    <div>
      <p style={{ marginTop: 0, color: "var(--muted)", fontSize: "0.9rem" }}>
        Submeta cada flag encontrada durante o laboratório. A validação é feita no servidor e, ao
        capturar todas as flags, o lab é marcado automaticamente como <strong>Concluído</strong>.
      </p>

      <div className="flags-list">
        {flagsDef.map((flag) => {
          const capturada = capturadasSet.has(flag.id);
          const fb = feedbacks[flag.id];
          return (
            <div className={`flag-card ${capturada ? "captured" : ""}`} key={flag.id}>
              <div className="row" style={{ justifyContent: "space-between", marginBottom: 6 }}>
                <strong style={{ color: capturada ? "var(--ok)" : "#fff" }}>
                  {capturada && (
                    <CheckCircle2
                      size={15}
                      style={{ verticalAlign: "middle", marginRight: 6 }}
                    />
                  )}
                  {flag.titulo}
                </strong>
                <span className={`badge ${capturada ? "ok" : "accent"}`}>
                  {capturada ? `Capturada (+${flag.pontos} pts)` : `+${flag.pontos} pts`}
                </span>
              </div>
              <p style={{ margin: "0 0 10px", fontSize: "0.85rem", color: "var(--muted)" }}>
                {flag.descricao}
              </p>

              {!capturada && (
                <form className="flag-input-row" onSubmit={(e) => onSubmitFlag(e, flag.id)}>
                  <input
                    type="text"
                    placeholder="FLAG{...}"
                    value={inputsFlag[flag.id] || ""}
                    onChange={(e) => onInputChange(flag.id, e.target.value)}
                    required
                  />
                  <button
                    type="submit"
                    className="btn btn-sm"
                    disabled={enviandoId === flag.id}
                  >
                    <Flag size={14} />
                    {enviandoId === flag.id ? "Validando..." : "Verificar"}
                  </button>
                </form>
              )}

              {fb && (
                <div
                  className={`alert ${fb.ok ? "success" : "error"}`}
                  style={{ marginTop: 10, marginBottom: 0 }}
                >
                  {fb.texto}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
