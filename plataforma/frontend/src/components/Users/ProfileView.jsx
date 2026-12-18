import React, { useEffect, useMemo, useRef, useState } from "react";
import {
  PxDownload,
  PxPrinter,
  PxSparkles,
  PxCheckCircle,
  PxAward,
  PxRefresh,
  PxMedal,
  PxCopy,
  PxCheck,
  PxShield,
} from "../Common/PixelUiIcons";
import { api } from "../../api";
import { DIVISIONS } from "../../utils/divisions";
import {
  calcularMedalhas,
  calcularRadarCompetencias,
  gerarRelatorioMarkdown,
} from "../../utils/achievements";
import { formatarDataCertificado, imprimirCertificado } from "../../utils/certificatePrint";
import AmanhecerIcon from "../Common/AmanhecerIcon";
import {
  RetroDivisionIcon,
  RetroPixelIcon,
  RetroCrownIcon,
  RetroLockIcon,
} from "../Common/RetroIcons";

function RadarChartSvg({ eixos }) {
  const cx = 160;
  const cy = 142;
  const maxR = 88;
  const count = eixos.length || 5;

  function pointAt(idx, ratio) {
    const angle = -Math.PI / 2 + (idx * 2 * Math.PI) / count;
    return {
      x: cx + Math.cos(angle) * maxR * ratio,
      y: cy + Math.sin(angle) * maxR * ratio,
    };
  }

  function polygonPoints(ratio) {
    return eixos
      .map((_, i) => {
        const p = pointAt(i, ratio);
        return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
      })
      .join(" ");
  }

  const dataPoints = eixos
    .map((e, i) => {
      const r = Math.max(0.06, Math.min(1, (e.pct || 0) / 100));
      const p = pointAt(i, r);
      return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
    })
    .join(" ");

  return (
    <div className="radar-wrap">
      <svg
        viewBox="0 0 320 286"
        className="radar-svg"
        role="img"
        aria-label="Gráfico Radar de Competências em 5 macro-áreas"
      >
        {[0.25, 0.5, 0.75, 1].map((lvl) => (
          <polygon
            key={lvl}
            points={polygonPoints(lvl)}
            fill="none"
            stroke="rgba(139, 155, 180, 0.25)"
            strokeWidth={lvl === 1 ? "1.5" : "1"}
          />
        ))}

        {eixos.map((_, i) => {
          const outer = pointAt(i, 1);
          return (
            <line
              key={i}
              x1={cx}
              y1={cy}
              x2={outer.x}
              y2={outer.y}
              stroke="rgba(139, 155, 180, 0.25)"
              strokeWidth="1"
            />
          );
        })}

        <polygon
          points={dataPoints}
          fill="rgba(0, 240, 144, 0.22)"
          stroke="#00F090"
          strokeWidth="2.2"
        />

        {eixos.map((e, i) => {
          const r = Math.max(0.06, Math.min(1, (e.pct || 0) / 100));
          const p = pointAt(i, r);
          const lbl = pointAt(i, 1.24);
          const anchor =
            Math.abs(lbl.x - cx) < 18 ? "middle" : lbl.x > cx ? "start" : "end";
          return (
            <g key={e.id}>
              <circle cx={p.x} cy={p.y} r="4" fill="#05D9E8" stroke="#0B0E14" strokeWidth="1.5" />
              <text
                x={lbl.x}
                y={lbl.y}
                textAnchor={anchor}
                fill="#E2E8F0"
                fontSize="10.5"
                fontWeight="600"
              >
                {e.eixo}
              </text>
              <text
                x={lbl.x}
                y={lbl.y + 12}
                textAnchor={anchor}
                fill="#00F090"
                fontSize="10"
                fontFamily="JetBrains Mono, monospace"
              >
                {e.pct}%
              </text>
            </g>
          );
        })}
      </svg>

      <div className="radar-legend">
        {eixos.map((e) => (
          <div key={e.id} className="radar-legend-row">
            <span>{e.eixo}</span>
            <strong>
              {e.feitos}/{e.total} ({e.pct}%)
            </strong>
          </div>
        ))}
      </div>
    </div>
  );
}

function ActivityHeatmap({ atividadeDiaria = {}, streakAtual = 0, melhorStreak = 0 }) {
  const { semanas, total84 } = useMemo(() => {
    const hoje = new Date();
    const hojeUtc = Date.UTC(hoje.getUTCFullYear(), hoje.getUTCMonth(), hoje.getUTCDate());
    const dias = [];
    let soma = 0;

    for (let i = 83; i >= 0; i -= 1) {
      const dt = new Date(hojeUtc - i * 86400000);
      const iso = dt.toISOString().slice(0, 10);
      const qtd = Number(atividadeDiaria?.[iso] || 0);
      soma += qtd;
      const lvl = qtd <= 0 ? 0 : qtd === 1 ? 1 : qtd === 2 ? 2 : qtd <= 4 ? 3 : 4;
      dias.push({ iso, qtd, lvl });
    }

    const cols = [];
    for (let w = 0; w < 12; w += 1) {
      cols.push(dias.slice(w * 7, w * 7 + 7));
    }
    return { semanas: cols, total84: soma };
  }, [atividadeDiaria]);

  return (
    <div className="heatmap-wrap">
      <div className="row" style={{ justifyContent: "space-between", marginBottom: 10 }}>
        <span className="badge ok">🔥 Streak: {streakAtual} dia(s)</span>
        <span className="badge reward">Melhor: {melhorStreak} dia(s)</span>
        <span className="badge accent">{total84} atividade(s) em 12 sem.</span>
      </div>

      <div className="heatmap-grid" role="grid" aria-label="Atividade nos últimos 84 dias">
        {semanas.map((semana, wIdx) => (
          <div className="heatmap-col" key={wIdx} role="row">
            {semana.map((dia) => (
              <span
                key={dia.iso}
                className={`heatmap-cell hm-lvl-${dia.lvl}`}
                title={`${dia.iso}: ${dia.qtd} atividade(s)`}
                role="gridcell"
              />
            ))}
          </div>
        ))}
      </div>

      <div className="heatmap-legend">
        <span>12 semanas atrás</span>
        <div className="row" style={{ gap: 4 }}>
          <small>Menos</small>
          {[0, 1, 2, 3, 4].map((lvl) => (
            <span key={lvl} className={`heatmap-cell hm-lvl-${lvl}`} />
          ))}
          <small>Mais</small>
        </div>
        <span>Hoje</span>
      </div>
    </div>
  );
}

export default function ProfileView({
  usuarioAtivo,
  trilhas,
  labs,
  frameworksCatalogo = { mitre: [], owasp: [], certificacoes: [] },
  onRefreshUser,
  onSelectLab,
  onGoExames,
}) {
  const [statusMsg, setStatusMsg] = useState({ tipo: "", texto: "" });
  const [salvandoTitulo, setSalvandoTitulo] = useState(false);
  const [processandoBackup, setProcessandoBackup] = useState(false);
  const [fwTab, setFwTab] = useState("certificacoes");
  const [certCopiado, setCertCopiado] = useState("");
  const [certMentor, setCertMentor] = useState("Todas");
  const [planoEstudo, setPlanoEstudo] = useState(null);
  const [carregandoPlano, setCarregandoPlano] = useState(false);
  const fileInputRef = useRef(null);

  useEffect(() => {
    if (!usuarioAtivo?.id) return;
    let ativo = true;
    setCarregandoPlano(true);
    api
      .obterPlanoEstudo(usuarioAtivo.id, certMentor === "Todas" ? "" : certMentor)
      .then((res) => {
        if (ativo) setPlanoEstudo(res);
      })
      .catch(() => {})
      .finally(() => {
        if (ativo) setCarregandoPlano(false);
      });
    return () => {
      ativo = false;
    };
  }, [usuarioAtivo?.id, usuarioAtivo?.pontos, certMentor]);

  const resumo = calcularMedalhas(usuarioAtivo, trilhas, labs);
  const concluidos = new Set(usuarioAtivo?.labs_concluidos || []);
  const certificadosUsuario = usuarioAtivo?.certificados || [];
  const radarEixos = useMemo(
    () => calcularRadarCompetencias(labs, concluidos),
    [labs, usuarioAtivo?.labs_concluidos]
  );
  const medalhasDesbloqueadas = resumo.medalhas.filter((m) => m.desbloqueada);

  const matrizItens = useMemo(() => {
    const lista = frameworksCatalogo?.[fwTab] || [];
    return lista.map((item) => {
      const labIds = item.lab_ids || [];
      const total = Number(item.total_labs || labIds.length || 0);
      const feitos = labIds.filter((id) => concluidos.has(id)).length;
      const pct = total > 0 ? Math.round((feitos / total) * 100) : 0;
      return { nome: item.nome, feitos, total, pct };
    });
  }, [frameworksCatalogo, fwTab, usuarioAtivo?.labs_concluidos]);

  const matrizResumo = useMemo(() => {
    const iniciadas = matrizItens.filter((i) => i.feitos > 0).length;
    const media = matrizItens.length
      ? Math.round(matrizItens.reduce((acc, i) => acc + i.pct, 0) / matrizItens.length)
      : 0;
    return { iniciadas, totalTags: matrizItens.length, media };
  }, [matrizItens]);

  function copiarCodigoCert(codigo) {
    if (!codigo) return;
    navigator.clipboard?.writeText(codigo);
    setCertCopiado(codigo);
    mostrarMsg("success", `Código ${codigo} copiado para a área de transferência!`);
    setTimeout(() => setCertCopiado((prev) => (prev === codigo ? "" : prev)), 1800);
  }

  function mostrarMsg(tipo, texto) {
    setStatusMsg({ tipo, texto });
    setTimeout(() => {
      setStatusMsg((prev) => (prev.texto === texto ? { tipo: "", texto: "" } : prev));
    }, 4500);
  }

  function baixarMarkdown() {
    let md = gerarRelatorioMarkdown(usuarioAtivo, trilhas, labs, resumo);
    if (certificadosUsuario.length > 0) {
      md += "\n\n## Certificados Oficiais Verificáveis (Amanhecer Labs)\n\n";
      md += "| Carreira | Nota | Código de Verificação | Emitido em |\n|---|---:|---|---|\n";
      certificadosUsuario.forEach((c) => {
        md += `| ${c.carreira_titulo} | ${c.nota_percentual}% | \`${c.codigo_verificacao}\` | ${formatarDataCertificado(c.emitido_em)} |\n`;
      });
    }
    if (planoEstudo?.certificacoes_prontidao?.length) {
      md += "\n\n## Cobertura de Certificações de Mercado\n\n";
      md += "| Certificação | Labs Concluídos | Cobertura |\n|---|---:|---:|\n";
      planoEstudo.certificacoes_prontidao.forEach((c) => {
        md += `| ${c.nome} | ${c.concluidos}/${c.total} | ${c.percentual}% |\n`;
      });
    }
    const blob = new Blob([md], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `dossie-amanhecer-${usuarioAtivo?.apelido || "perfil"}.md`;
    a.click();
    URL.revokeObjectURL(url);
    mostrarMsg("success", "Dossiê técnico (.md) baixado! Pronto para colar no GitHub ou LinkedIn.");
  }

  function imprimirPortfolio() {
    const esc = (s) =>
      String(s ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    const md = gerarRelatorioMarkdown(usuarioAtivo, trilhas, labs, resumo);
    const certsHtml = certificadosUsuario.length
      ? `<div class="sec"><h2>Certificados Verificáveis (${certificadosUsuario.length})</h2><table><thead><tr><th>Carreira</th><th>Nota</th><th>Código SHA-256</th><th>Data</th></tr></thead><tbody>${certificadosUsuario
          .map(
            (c) =>
              `<tr><td><strong>${esc(c.carreira_titulo)}</strong></td><td>${esc(c.nota_percentual)}%</td><td><code>${esc(c.codigo_verificacao)}</code></td><td>${esc(formatarDataCertificado(c.emitido_em))}</td></tr>`
          )
          .join("")}</tbody></table></div>`
      : "";
    const radarHtml = `<div class="sec"><h2>Domínio por Macro-Área</h2><div class="grid">${radarEixos
      .map(
        (e) =>
          `<div class="kpi"><small>${esc(e.eixo)}</small><b>${esc(e.pct)}%</b><span>${esc(e.feitos)}/${esc(e.total)} labs</span></div>`
      )
      .join("")}</div></div>`;
    const certsMercado = (planoEstudo?.certificacoes_prontidao || []).slice(0, 9);
    const fwHtml = certsMercado.length
      ? `<div class="sec"><h2>Cobertura de Certificações de Mercado</h2><div class="grid">${certsMercado
          .map(
            (c) =>
              `<div class="kpi"><small>${esc(c.nome)}</small><b>${esc(c.percentual)}%</b><span>${esc(c.concluidos)}/${esc(c.total)} labs</span></div>`
          )
          .join("")}</div></div>`
      : "";
    const win = window.open("", "_blank", "width=960,height=760");
    if (!win) return;
    win.document.write(`<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>Dossiê Técnico — @${esc(usuarioAtivo?.apelido || "perfil")} | Amanhecer Labs</title>
  <style>
    body { font-family: "Space Grotesk", system-ui, sans-serif; max-width: 880px; margin: 28px auto; padding: 0 22px; color: #0B0E14; line-height: 1.55; }
    .banner { background: linear-gradient(135deg, #0B0E14, #131823); color: #E2E8F0; border: 2px solid #232C3F; border-top: 4px solid #00F090; padding: 22px 26px; border-radius: 6px; margin-bottom: 20px; }
    .banner h1 { margin: 0 0 6px; font-size: 1.4rem; color: #00F090; }
    .banner p { margin: 0; color: #FFC857; font-size: 0.92rem; }
    .sec { margin: 18px 0; }
    .sec h2 { font-size: 1.02rem; border-bottom: 2px solid #05D9E8; padding-bottom: 4px; margin: 0 0 10px; color: #0B0E14; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }
    .kpi { border: 1px solid #CBD5E1; border-radius: 6px; padding: 10px 12px; background: #F8FAFC; }
    .kpi small { display: block; color: #475569; font-size: 0.78rem; }
    .kpi b { display: block; font-size: 1.25rem; color: #0F172A; }
    .kpi span { font-size: 0.75rem; color: #64748B; }
    table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
    th, td { border: 1px solid #CBD5E1; padding: 8px 10px; text-align: left; }
    th { background: #F1F5F9; }
    pre { background: #131823; color: #E2E8F0; border: 2px solid #232C3F; border-left: 4px solid #05D9E8; border-radius: 6px; padding: 16px; white-space: pre-wrap; font-family: "JetBrains Mono", ui-monospace, Consolas, monospace; font-size: 0.82rem; }
    @media print { .no-print { display: none; } body { margin: 12px; } }
  </style>
</head>
<body>
  <div class="banner">
    <h1>Amanhecer Labs — Dossiê Técnico &amp; Portfólio Prático</h1>
    <p>@${esc(usuarioAtivo?.apelido || "perfil")} ${usuarioAtivo?.titulo_equipado ? "· « " + esc(usuarioAtivo.titulo_equipado) + " » " : ""}· Nível: ${esc(usuarioAtivo?.nivel || "Iniciante")} · ${esc(usuarioAtivo?.pontos || 0)} pts · ${concluidos.size}/${labs.length} labs</p>
  </div>
  <button class="no-print" onclick="window.print()" style="margin-bottom:14px;padding:9px 18px;cursor:pointer;font-weight:700;">Imprimir / Salvar Dossiê em PDF</button>
  ${certsHtml}
  ${radarHtml}
  ${fwHtml}
  <div class="sec"><h2>Relatório Completo &amp; Write-ups</h2><pre>${esc(md)}</pre></div>
</body>
</html>`);
    win.document.close();
  }

  async function handleEquiparTitulo(novoTitulo) {
    if (!usuarioAtivo || salvandoTitulo) return;
    setSalvandoTitulo(true);
    try {
      await api.atualizarPreferencias(usuarioAtivo.id, { titulo_equipado: novoTitulo });
      await onRefreshUser?.();
      mostrarMsg(
        "success",
        novoTitulo ? `Título "${novoTitulo}" equipado no seu perfil!` : "Título removido do perfil."
      );
    } catch (err) {
      mostrarMsg("error", err.message || "Não foi possível atualizar o título equipado.");
    } finally {
      setSalvandoTitulo(false);
    }
  }

  async function handleExportarBackup() {
    if (!usuarioAtivo || processandoBackup) return;
    setProcessandoBackup(true);
    try {
      const backup = await api.exportarBackup(usuarioAtivo.id);
      const blob = new Blob([JSON.stringify(backup, null, 2)], {
        type: "application/json;charset=utf-8",
      });
      const url = URL.createObjectURL(blob);
      const hoje = new Date().toISOString().slice(0, 10);
      const a = document.createElement("a");
      a.href = url;
      a.download = `backup-amanhecer-${usuarioAtivo.apelido || "perfil"}-${hoje}.json`;
      a.click();
      URL.revokeObjectURL(url);
      mostrarMsg("success", "Backup JSON exportado com sucesso!");
    } catch (err) {
      mostrarMsg("error", err.message || "Não foi possível exportar o backup.");
    } finally {
      setProcessandoBackup(false);
    }
  }

  async function handleRestaurarArquivo(e) {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file || !usuarioAtivo) return;

    setProcessandoBackup(true);
    try {
      const texto = await file.text();
      const parsed = JSON.parse(texto);
      const progresso = parsed?.progresso && typeof parsed.progresso === "object"
        ? parsed.progresso
        : parsed;
      if (!progresso || typeof progresso !== "object") {
        throw new Error("Arquivo JSON inválido para restauração.");
      }
      const res = await api.restaurarBackup(usuarioAtivo.id, progresso);
      await onRefreshUser?.();
      mostrarMsg("success", res.mensagem || "Backup restaurado com sucesso!");
    } catch (err) {
      mostrarMsg("error", err.message || "Erro ao ler ou restaurar arquivo de backup (.json).");
    } finally {
      setProcessandoBackup(false);
    }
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
            Acompanhe suas medalhas retrô, desempenho nas {DIVISIONS.length} divisões e exporte seu
            relatório prático para o GitHub ou LinkedIn.
          </p>
          <div className="row" style={{ marginTop: 14 }}>
            <span className="badge neon">Nível: {usuarioAtivo?.nivel || "Iniciante"}</span>
            {usuarioAtivo?.titulo_equipado && (
              <span className="badge reward">« {usuarioAtivo.titulo_equipado} »</span>
            )}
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
            <button
              type="button"
              className="btn btn-sec btn-sm"
              disabled={processandoBackup}
              onClick={handleExportarBackup}
            >
              <PxDownload size={15} /> Exportar Backup (.json)
            </button>
            <button
              type="button"
              className="btn btn-sec btn-sm"
              disabled={processandoBackup}
              onClick={() => fileInputRef.current?.click()}
            >
              <PxRefresh size={15} /> Restaurar Backup (.json)
            </button>
            <input
              ref={fileInputRef}
              type="file"
              accept=".json,application/json"
              style={{ display: "none" }}
              onChange={handleRestaurarArquivo}
            />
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

      {statusMsg.texto && <div className={`alert ${statusMsg.tipo}`}>{statusMsg.texto}</div>}

      {/* Título Equipado */}
      <div className="card profile-tools-bar">
        <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <strong style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
              <PxAward size={16} />
              Título Equipado no Ranking &amp; Sidebar
            </strong>
            <div style={{ fontSize: "0.82rem", color: "var(--muted)", marginTop: 2 }}>
              Escolha qualquer medalha desbloqueada para exibir como título público abaixo do seu
              nickname.
            </div>
          </div>
          <div className="row">
            <select
              className="title-select"
              value={usuarioAtivo?.titulo_equipado || ""}
              disabled={salvandoTitulo}
              onChange={(e) => handleEquiparTitulo(e.target.value)}
              aria-label="Selecionar título equipado"
            >
              <option value="">Nenhum título equipado</option>
              {medalhasDesbloqueadas.map((m) => (
                <option key={m.id} value={m.titulo}>
                  {m.icone} {m.titulo}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Radar de Competências + Heatmap 12 semanas */}
      <div className="profile-analytics-grid">
        <div className="card" style={{ marginBottom: 0 }}>
          <h2 style={{ marginTop: 0 }}>Radar de Competências</h2>
          <RadarChartSvg eixos={radarEixos} />
        </div>

        <div className="card" style={{ marginBottom: 0 }}>
          <h2 style={{ marginTop: 0 }}>Heatmap de Atividade (12 Semanas)</h2>
          <ActivityHeatmap
            atividadeDiaria={usuarioAtivo?.atividade_diaria || {}}
            streakAtual={Number(usuarioAtivo?.streak_atual || 0)}
            melhorStreak={Number(usuarioAtivo?.melhor_streak || 0)}
          />
        </div>
      </div>

      {/* Mentor Adaptativo & Analytics Pessoal */}
      <div className="card mentor-card" style={{ marginTop: 20 }}>
        <div className="row" style={{ justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
          <div>
            <h2 style={{ margin: "0 0 4px", display: "flex", alignItems: "center", gap: 8 }}>
              <PxSparkles size={18} />
              Mentor Adaptativo &amp; Plano de Estudo
            </h2>
            <small style={{ color: "var(--muted)" }}>
              Analisa seus gaps MITRE/OWASP, erros SRS e notas S/A/B/C para recomendar o próximo foco.
            </small>
          </div>
          <div className="row" style={{ gap: 8 }}>
            <label htmlFor="mentor-cert-select" style={{ fontSize: "0.82rem", color: "var(--muted)" }}>
              Foco de Certificação:
            </label>
            <select
              id="mentor-cert-select"
              className="title-select"
              value={certMentor}
              onChange={(e) => setCertMentor(e.target.value)}
            >
              <option value="Todas">Todas as Certificações</option>
              {(planoEstudo?.certificacoes_prontidao || []).map((c) => (
                <option key={c.nome} value={c.nome}>
                  {c.nome} ({c.percentual}%)
                </option>
              ))}
            </select>
          </div>
        </div>

        {carregandoPlano && !planoEstudo ? (
          <p style={{ color: "var(--muted)", margin: 0 }}>Calculando plano adaptativo...</p>
        ) : planoEstudo ? (
          <>
            <div className="mentor-analytics-row">
              <span className="badge reward">
                Notas: S:{planoEstudo.analytics?.distribuicao_notas?.S || 0} · A:{planoEstudo.analytics?.distribuicao_notas?.A || 0} · B:{planoEstudo.analytics?.distribuicao_notas?.B || 0} · C:{planoEstudo.analytics?.distribuicao_notas?.C || 0}
              </span>
              <span className="badge accent">
                Média Exames: {planoEstudo.analytics?.media_exames_pct || 0}% ({planoEstudo.analytics?.exames_realizados || 0})
              </span>
              <span className="badge ok">
                Atividade 7d: {planoEstudo.analytics?.atividade_ultimos_7_dias || 0} ação(ões)
              </span>
              <span className="badge">
                SRS Pendentes: {planoEstudo.analytics?.cards_revisao_pendentes || 0}
              </span>
            </div>

            <div className="mentor-grid">
              <div>
                <h3 style={{ margin: "0 0 8px", fontSize: "0.92rem", color: "var(--info)" }}>
                  Pontos a Reforçar ({planoEstudo.certificacao_alvo})
                </h3>
                {(planoEstudo.pontos_fracos || []).length === 0 ? (
                  <p style={{ color: "var(--muted)", fontSize: "0.85rem" }}>
                    Excelente! Todos os domínios deste recorte estão 100% cobertos.
                  </p>
                ) : (
                  <div className="mentor-list">
                    {planoEstudo.pontos_fracos.map((pf) => (
                      <div key={`${pf.categoria}-${pf.dominio}`} className="mentor-gap-item">
                        <div className="row" style={{ justifyContent: "space-between", fontSize: "0.82rem" }}>
                          <strong>{pf.dominio}</strong>
                          <span style={{ color: "var(--muted)" }}>
                            {pf.concluidos}/{pf.total} ({pf.percentual}%)
                            {pf.erros_srs > 0 ? ` · ${pf.erros_srs} erro(s) SRS` : ""}
                          </span>
                        </div>
                        <div className="framework-bar" style={{ marginTop: 5 }}>
                          <div className="framework-bar-fill" style={{ width: `${pf.percentual}%` }} />
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div>
                <h3 style={{ margin: "0 0 8px", fontSize: "0.92rem", color: "var(--primary)" }}>
                  Próximos Labs Recomendados
                </h3>
                <div className="mentor-list">
                  {(planoEstudo.proximos_labs || []).map((rec) => (
                    <div key={rec.lab_id} className="mentor-rec-item">
                      <div>
                        <div style={{ fontWeight: 700, fontSize: "0.86rem" }}>
                          <span style={{ color: "var(--info)", marginRight: 6 }}>{rec.codigo}</span>
                          {rec.titulo}
                        </div>
                        <small style={{ color: "var(--muted)" }}>
                          {rec.motivo} · +{rec.pontos} XP
                        </small>
                      </div>
                      {onSelectLab && (
                        <button
                          type="button"
                          className="btn btn-cyan btn-sm"
                          onClick={() => onSelectLab(rec.lab_id)}
                        >
                          Ir ao Lab
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </>
        ) : null}
      </div>

      {/* Galeria de Certificados Conquistados */}
      <div className="card" style={{ marginTop: 20 }}>
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
          <div>
            <h2 style={{ margin: "0 0 4px", display: "flex", alignItems: "center", gap: 8 }}>
              <PxMedal size={20} />
              Certificados Oficiais Conquistados ({certificadosUsuario.length})
            </h2>
            <small style={{ color: "var(--muted)" }}>
              Emitidos nos Exames Cronometrados Sem Dicas com assinatura SHA-256 verificável.
            </small>
          </div>
          {onGoExames && (
            <button type="button" className="btn btn-cyan btn-sm" onClick={onGoExames}>
              <PxAward size={14} /> Simulados &amp; Certificações
            </button>
          )}
        </div>

        {certificadosUsuario.length === 0 ? (
          <div className="empty-filter-state">
            <p style={{ margin: "0 0 10px", color: "var(--muted)" }}>
              Você ainda não conquistou nenhum Certificado de Carreira. Faça um exame cronometrado
              (15 min · 12 questões · nota ≥ 75%) para emitir o seu primeiro certificado verificável!
            </p>
            {onGoExames && (
              <button type="button" className="btn btn-purple btn-sm" onClick={onGoExames}>
                Ir para Exames &amp; Certificados
              </button>
            )}
          </div>
        ) : (
          <div className="cert-gallery-grid">
            {certificadosUsuario.map((cert) => {
              const copiado = certCopiado === cert.codigo_verificacao;
              return (
                <div
                  key={cert.codigo_verificacao || cert.carreira_id}
                  className="cert-mini-card"
                  style={{ borderTopColor: cert.cor || "var(--reward)" }}
                >
                  <div className="row" style={{ justifyContent: "space-between", marginBottom: 6 }}>
                    <span
                      className="badge"
                      style={{
                        color: cert.cor || "var(--info)",
                        borderColor: cert.cor || "var(--info)",
                      }}
                    >
                      <PxMedal size={12} /> {cert.badge || "CERT"}
                    </span>
                    <span className="badge ok">{cert.nota_percentual}%</span>
                  </div>
                  <strong style={{ display: "block", marginBottom: 4 }}>{cert.carreira_titulo}</strong>
                  <small style={{ color: "var(--muted)", display: "block", marginBottom: 8 }}>
                    Emitido em {formatarDataCertificado(cert.emitido_em)} · {cert.acertos}/{cert.total_questoes} acertos
                  </small>
                  <div className="cert-mini-code-row">
                    <code className="certificate-code">{cert.codigo_verificacao}</code>
                  </div>
                  <div className="row" style={{ marginTop: 10, gap: 6 }}>
                    <button
                      type="button"
                      className="btn btn-cyan btn-sm"
                      style={{ flex: 1, justifyContent: "center" }}
                      onClick={() => imprimirCertificado(cert, usuarioAtivo)}
                    >
                      <PxPrinter size={13} /> Visualizar / PDF
                    </button>
                    <button
                      type="button"
                      className="btn btn-sec btn-sm"
                      onClick={() => copiarCodigoCert(cert.codigo_verificacao)}
                      title="Copiar código de verificação"
                    >
                      {copiado ? <PxCheck size={13} /> : <PxCopy size={13} />}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Matriz de Cobertura de Frameworks & Certificações */}
      <div className="card framework-matrix" style={{ marginTop: 20 }}>
        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start", marginBottom: 14 }}>
          <div>
            <h2 style={{ margin: "0 0 4px", display: "flex", alignItems: "center", gap: 8 }}>
              <PxShield size={20} />
              Matriz de Cobertura de Frameworks &amp; Certificações
            </h2>
            <small style={{ color: "var(--muted)" }}>
              Mapeamento real dos labs concluídos contra MITRE ATT&amp;CK, OWASP e certificações de mercado.
            </small>
          </div>
          <span className="badge neon">
            {matrizResumo.iniciadas}/{matrizResumo.totalTags} áreas iniciadas · média {matrizResumo.media}%
          </span>
        </div>

        <div className="framework-tabs" role="tablist" aria-label="Selecionar matriz de framework">
          <button
            type="button"
            role="tab"
            aria-selected={fwTab === "certificacoes"}
            className={`kali-chip ${fwTab === "certificacoes" ? "active" : ""}`}
            onClick={() => setFwTab("certificacoes")}
          >
            Certificações de Mercado ({(frameworksCatalogo?.certificacoes || []).length})
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={fwTab === "mitre"}
            className={`kali-chip ${fwTab === "mitre" ? "active" : ""}`}
            onClick={() => setFwTab("mitre")}
          >
            MITRE ATT&amp;CK ({(frameworksCatalogo?.mitre || []).length})
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={fwTab === "owasp"}
            className={`kali-chip ${fwTab === "owasp" ? "active" : ""}`}
            onClick={() => setFwTab("owasp")}
          >
            OWASP Top 10 / API / LLM / MASVS ({(frameworksCatalogo?.owasp || []).length})
          </button>
        </div>

        {matrizItens.length === 0 ? (
          <p style={{ color: "var(--muted)", margin: "12px 0 0" }}>
            Nenhum mapeamento disponível nesta categoria.
          </p>
        ) : (
          <div className="framework-matrix-grid">
            {matrizItens.map((item) => (
              <div key={item.nome} className="framework-matrix-item">
                <div className="row" style={{ justifyContent: "space-between", gap: 8, marginBottom: 6 }}>
                  <span
                    className={`fw-chip ${
                      fwTab === "mitre"
                        ? "fw-mitre"
                        : fwTab === "owasp"
                          ? "fw-owasp"
                          : "fw-cert"
                    }`}
                  >
                    {item.nome}
                  </span>
                  <strong style={{ fontSize: "0.8rem", fontFamily: "var(--font-mono)" }}>
                    {item.feitos}/{item.total} ({item.pct}%)
                  </strong>
                </div>
                <div className="framework-bar">
                  <div
                    className={`framework-bar-fill is-${fwTab}`}
                    style={{ width: `${item.pct}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="card" style={{ marginTop: 20 }}>
        <h2 style={{ marginTop: 0 }}>Progresso nas {DIVISIONS.length} Divisões</h2>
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
