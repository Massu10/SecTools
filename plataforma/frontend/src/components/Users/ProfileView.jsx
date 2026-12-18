import React, { useState } from "react";
import {
  PxDownload,
  PxPrinter,
  PxSparkles,
  PxCheckCircle,
} from "../Common/PixelUiIcons";
import { DIVISIONS } from "../../utils/divisions";
import { calcularMedalhas, gerarRelatorioMarkdown } from "../../utils/achievements";
import AmanhecerIcon from "../Common/AmanhecerIcon";
import {
  RetroDivisionIcon,
  RetroPixelIcon,
  RetroCrownIcon,
  RetroLockIcon,
} from "../Common/RetroIcons";

export default function ProfileView({ usuarioAtivo, trilhas, labs }) {
  const [copiadoMsg, setCopiadoMsg] = useState("");
  const resumo = calcularMedalhas(usuarioAtivo, trilhas, labs);
  const concluidos = new Set(usuarioAtivo?.labs_concluidos || []);

  function baixarMarkdown() {
    const md = gerarRelatorioMarkdown(usuarioAtivo, trilhas, labs, resumo);
    const blob = new Blob([md], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `portfolio-amanhecer-${usuarioAtivo?.apelido || "perfil"}.md`;
    a.click();
    URL.revokeObjectURL(url);
    setCopiadoMsg("Relatório Markdown baixado! Pronto para colar no GitHub ou LinkedIn.");
    setTimeout(() => setCopiadoMsg(""), 3500);
  }

  function imprimirPortfolio() {
    const md = gerarRelatorioMarkdown(usuarioAtivo, trilhas, labs, resumo);
    const win = window.open("", "_blank", "width=900,height=700");
    if (!win) return;
    const escaped = md.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    win.document.write(`<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>Portfólio — @${usuarioAtivo?.apelido || "perfil"} | Amanhecer Labs</title>
  <style>
    body { font-family: "Space Grotesk", system-ui, sans-serif; max-width: 820px; margin: 32px auto; padding: 0 20px; color: #0B0E14; line-height: 1.6; }
    .banner { background: linear-gradient(135deg, #0B0E14, #131823); color: #E2E8F0; border: 2px solid #232C3F; border-top: 4px solid #00F090; padding: 24px 28px; border-radius: 6px; margin-bottom: 24px; }
    .banner h1 { margin: 0 0 6px; font-size: 1.45rem; color: #00F090; }
    .banner p { margin: 0; color: #FFC857; }
    pre { background: #131823; color: #E2E8F0; border: 2px solid #232C3F; border-left: 4px solid #05D9E8; border-radius: 6px; padding: 18px; white-space: pre-wrap; font-family: "JetBrains Mono", ui-monospace, Consolas, monospace; font-size: 0.88rem; }
    @media print { .no-print { display: none; } }
  </style>
</head>
<body>
  <div class="banner">
    <h1>Amanhecer Labs — Certificado &amp; Portfólio Prático</h1>
    <p>@${usuarioAtivo?.apelido || "perfil"} · Nível: ${usuarioAtivo?.nivel || "Iniciante"} · ${usuarioAtivo?.pontos || 0} pts · ${concluidos.size}/${labs.length} labs</p>
  </div>
  <button class="no-print" onclick="window.print()" style="margin-bottom:14px;padding:8px 16px;cursor:pointer;">Imprimir / Salvar em PDF</button>
  <pre>${escaped}</pre>
</body>
</html>`);
    win.document.close();
  }

  return (
    <section>
      <div className="hero">
        <div>
          <h1 style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <RetroPixelIcon name="trophy" size={26} />
            @{usuarioAtivo?.apelido} — Conquistas &amp; Portfólio
          </h1>
          <p>
            Acompanhe suas medalhas retrô, desempenho nas 6 divisões e exporte seu relatório prático
            para o GitHub ou LinkedIn.
          </p>
          <div className="row" style={{ marginTop: 14 }}>
            <span className="badge neon">Nível: {usuarioAtivo?.nivel || "Iniciante"}</span>
            <span className="badge ok">
              <PxSparkles size={13} />
              {resumo.semSpoilerCount} lab(s) Sem Spoiler
            </span>
            <span className="badge boss" style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
              <RetroCrownIcon size={13} />
              {resumo.bossesConcluidos} Boss(es)
            </span>
          </div>
          <div className="row" style={{ marginTop: 14 }}>
            <button type="button" className="btn btn-cyan btn-sm" onClick={baixarMarkdown}>
              <PxDownload size={15} /> Baixar Portfólio (.md)
            </button>
            <button type="button" className="btn btn-purple btn-sm" onClick={imprimirPortfolio}>
              <PxPrinter size={15} /> Imprimir / Salvar PDF
            </button>
          </div>
        </div>

        <div className="stats-row">
          <div className="stat-pill">
            <b>
              {resumo.desbloqueadas}/{resumo.total}
            </b>
            <small>Medalhas</small>
          </div>
          <div className="stat-pill">
            <b>{usuarioAtivo?.pontos || 0}</b>
            <small>Pontos</small>
          </div>
          <div className="stat-pill">
            <b>
              {concluidos.size}/{labs.length}
            </b>
            <small>Labs OK</small>
          </div>
        </div>
      </div>

      {copiadoMsg && <div className="alert success">{copiadoMsg}</div>}

      <div className="card">
        <h2 style={{ marginTop: 0 }}>Progresso nas 6 Divisões</h2>
        <div className="div-progress-grid">
          {DIVISIONS.map((div) => {
            const ls = labs.filter((l) => (l.equipe || "red") === div.id);
            const ok = ls.filter((l) => concluidos.has(l.id)).length;
            const pct = ls.length ? Math.round((ok / ls.length) * 100) : 0;
            return (
              <div className={`div-progress-item team-${div.id}`} key={div.id}>
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <span className={`badge team-${div.id}`} style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                    <RetroDivisionIcon id={div.id} size={14} /> {div.short}
                  </span>
                  <strong style={{ fontSize: "0.84rem" }}>
                    {ok}/{ls.length} ({pct}%)
                  </strong>
                </div>
                <div className="progress-bar" style={{ margin: "10px 0 0" }}>
                  <div className="progress-fill" style={{ width: `${pct}%` }} />
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <div className="card">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
          <h2 style={{ margin: 0 }}>Medalhas Retrô ({resumo.desbloqueadas}/{resumo.total})</h2>
          <span className="badge accent">Desbloqueadas automaticamente</span>
        </div>

        <div className="medals-grid">
          {resumo.medalhas.map((m) => (
            <div
              key={m.id}
              className={`medal-card raridade-${m.raridade} ${m.desbloqueada ? "unlocked" : "locked"}`}
            >
              <div className="medal-icon">
                {m.iconName === "amanhecer" ? (
                  <AmanhecerIcon size={28} />
                ) : (
                  <RetroPixelIcon name={m.iconName || "trophy"} size={28} dimmed={!m.desbloqueada} />
                )}
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <div className="row" style={{ justifyContent: "space-between", gap: 6, marginBottom: 4 }}>
                  <strong className="medal-title">{m.titulo}</strong>
                  {m.desbloqueada ? (
                    <span className="badge ok" style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                      <PxCheckCircle size={12} /> Obtida
                    </span>
                  ) : (
                    <span className="badge" style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                      <RetroLockIcon size={12} />
                      Bloqueada
                    </span>
                  )}
                </div>
                <p className="medal-desc">{m.descricao}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
