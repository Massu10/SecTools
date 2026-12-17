import React, { useEffect, useState } from "react";
import { ArrowLeft, Eye, EyeOff, Save } from "lucide-react";
import { renderMarkdown } from "../../utils/markdown";
import { api } from "../../api";

export default function LabDetailView({ lab, usuarioAtivo, onBack, onRefreshUser }) {
  const [subtab, setSubtab] = useState("roteiro");
  const [gabaritoVisivel, setGabaritoVisivel] = useState(false);
  const [nota, setNota] = useState("");
  const [notaMsg, setNotaMsg] = useState("");

  useEffect(() => {
    setSubtab("roteiro");
    setGabaritoVisivel(false);
    setNota(usuarioAtivo?.notas?.[lab.id] || "");
    setNotaMsg("");
  }, [lab.id, usuarioAtivo?.id]);

  const concluido = Boolean(usuarioAtivo?.labs_concluidos?.includes(lab.id));

  async function toggleConcluido(checked) {
    if (!usuarioAtivo) return;
    await api.concluirLab(usuarioAtivo.id, lab.id, checked);
    await onRefreshUser();
  }

  async function salvarNota() {
    if (!usuarioAtivo) return;
    setNotaMsg("Salvando...");
    await api.salvarNota(usuarioAtivo.id, lab.id, nota);
    setNotaMsg("Anotações salvas!");
    await onRefreshUser();
  }

  return (
    <section>
      <div className="card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
          <div className="row">
            <button className="btn btn-sec btn-sm" onClick={onBack}>
              <ArrowLeft size={14} /> Trilhas
            </button>
            <span className="badge neon">{lab.modo}</span>
            <span className="badge accent">+{lab.pontos} pts</span>
          </div>

          <label style={{ fontSize: "0.88rem", cursor: "pointer", display: "flex", alignItems: "center", gap: 6 }}>
            <input
              type="checkbox"
              checked={concluido}
              onChange={(e) => toggleConcluido(e.target.checked)}
            />
            Marcar como concluído
          </label>
        </div>

        <div className="subtabs">
          {[
            ["roteiro", "Roteiro"],
            ["dicas", "Dicas Progressivas"],
            ["gabarito", "Gabarito"],
            ["notas", "Caderno de Anotações"],
          ].map(([id, label]) => (
            <button
              key={id}
              className={`subtab ${subtab === id ? "active" : ""}`}
              onClick={() => setSubtab(id)}
            >
              {label}
            </button>
          ))}
        </div>

        {subtab === "roteiro" && (
          <div dangerouslySetInnerHTML={{ __html: renderMarkdown(lab.conteudo) }} />
        )}

        {subtab === "dicas" && (
          <div>
            <p style={{ color: "var(--muted)", fontSize: "0.9rem", marginTop: 0 }}>
              Abra uma dica por vez somente quando travar em alguma etapa.
            </p>
            {(lab.dicas || []).map((dica, idx) => (
              <details className="dica" key={idx}>
                <summary>Dica {idx + 1}</summary>
                <p>{dica}</p>
              </details>
            ))}
          </div>
        )}

        {subtab === "gabarito" && (
          <div>
            <div className="row" style={{ justifyContent: "space-between" }}>
              <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.9rem" }}>
                O gabarito fica oculto por padrão para evitar spoilers.
              </p>
              <button
                className="btn btn-sec btn-sm"
                onClick={() => setGabaritoVisivel((v) => !v)}
              >
                {gabaritoVisivel ? <EyeOff size={14} /> : <Eye size={14} />}
                {gabaritoVisivel ? "Ocultar Gabarito" : "Revelar Gabarito"}
              </button>
            </div>
            {gabaritoVisivel && (
              <div className="spoiler-box">
                {lab.gabarito && lab.gabarito.trim() ? (
                  <div dangerouslySetInnerHTML={{ __html: renderMarkdown(lab.gabarito) }} />
                ) : (
                  <p style={{ margin: 0, color: "var(--muted)" }}>
                    Nenhum arquivo <code>{lab.gabarito_caminho}</code> encontrado para este cenário ainda.
                    Use a aba <strong>Caderno de Anotações</strong> para registrar suas evidências e conclusões defensivas.
                  </p>
                )}
              </div>
            )}
          </div>
        )}

        {subtab === "notas" && (
          <div>
            <p style={{ fontSize: "0.88rem", color: "var(--muted)", marginTop: 0 }}>
              Suas anotações ficam salvas na sua conta (MongoDB / JSON local).
            </p>
            <textarea
              value={nota}
              onChange={(e) => setNota(e.target.value)}
              placeholder="Anote portas descobertas, hipóteses, evidências e correções..."
            />
            <div className="row" style={{ marginTop: 10 }}>
              <button className="btn btn-sm" onClick={salvarNota}>
                <Save size={14} /> Salvar Anotações
              </button>
              {notaMsg && <span style={{ fontSize: "0.84rem", color: "var(--ok)" }}>{notaMsg}</span>}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
