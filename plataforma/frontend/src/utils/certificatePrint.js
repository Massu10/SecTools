function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export function formatarDataCertificado(isoStr) {
  if (!isoStr) return "—";
  const dt = new Date(isoStr);
  if (Number.isNaN(dt.getTime())) return String(isoStr).slice(0, 10);
  return dt.toLocaleDateString("pt-BR", {
    day: "2-digit",
    month: "long",
    year: "numeric",
  });
}

export function imprimirCertificado(cert, usuarioFallback = null) {
  if (!cert) return false;
  const win = window.open("", "_blank", "width=1060,height=780");
  if (!win) return false;

  const operador = escapeHtml(cert.apelido || usuarioFallback?.apelido || "operador");
  const carreiraTitulo = escapeHtml(cert.carreira_titulo || "Carreira Cibernética");
  const badge = escapeHtml(cert.badge || "CERTIFICADO");
  const nota = escapeHtml(cert.nota_percentual ?? 0);
  const acertos = escapeHtml(cert.acertos ?? 0);
  const totalQ = escapeHtml(cert.total_questoes ?? 12);
  const codigo = escapeHtml(cert.codigo_verificacao || "AMNH-0000-0000-0000");
  const assinatura = escapeHtml(cert.sha256_assinatura || "—");
  const dataFmt = escapeHtml(formatarDataCertificado(cert.emitido_em));
  const cor = /^#[0-9a-fA-F]{3,8}$/.test(String(cert.cor || "")) ? cert.cor : "#05D9E8";

  win.document.write(`<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>Certificado Oficial — ${carreiraTitulo} | Amanhecer Labs</title>
  <style>
    @page { size: landscape; margin: 12mm; }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 28px;
      background: #0B0E14;
      color: #E2E8F0;
      font-family: "Space Grotesk", "Segoe UI", system-ui, sans-serif;
      display: flex;
      flex-direction: column;
      align-items: center;
      min-height: 100vh;
    }
    .toolbar {
      width: 100%;
      max-width: 960px;
      display: flex;
      justify-content: flex-end;
      gap: 10px;
      margin-bottom: 18px;
    }
    .toolbar button {
      background: linear-gradient(135deg, #00F090, #05D9E8);
      color: #0B0E14;
      border: 0;
      border-radius: 6px;
      padding: 10px 18px;
      font-weight: 700;
      font-size: 0.92rem;
      cursor: pointer;
    }
    .toolbar button.sec {
      background: #1A2233;
      color: #E2E8F0;
      border: 1px solid #334155;
    }
    .sheet {
      width: 100%;
      max-width: 960px;
      background: radial-gradient(circle at top right, rgba(255, 200, 87, 0.14), transparent 45%),
                  radial-gradient(circle at bottom left, rgba(5, 217, 232, 0.12), transparent 45%),
                  #111622;
      border: 3px solid #FFC857;
      box-shadow: 0 0 0 6px #0B0E14, 0 0 0 8px rgba(5, 217, 232, 0.55), 0 24px 60px rgba(0, 0, 0, 0.65);
      border-radius: 10px;
      padding: 42px 48px;
      position: relative;
      text-align: center;
    }
    .eyebrow {
      font-family: "JetBrains Mono", Consolas, monospace;
      font-size: 0.78rem;
      letter-spacing: 0.24em;
      text-transform: uppercase;
      color: #FFC857;
      margin-bottom: 10px;
    }
    .brand {
      font-size: 1.7rem;
      font-weight: 800;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #00F090;
      margin: 0 0 6px;
    }
    .subtitle {
      font-size: 0.95rem;
      color: #94A3B8;
      margin: 0 0 26px;
    }
    .recipient-label {
      font-size: 0.85rem;
      text-transform: uppercase;
      letter-spacing: 0.14em;
      color: #94A3B8;
      margin-bottom: 8px;
    }
    .recipient {
      font-size: 2.3rem;
      font-weight: 800;
      color: #FFFFFF;
      margin: 0 0 18px;
      padding-bottom: 12px;
      border-bottom: 2px solid rgba(255, 200, 87, 0.45);
      display: inline-block;
      min-width: 340px;
    }
    .statement {
      max-width: 680px;
      margin: 0 auto 18px;
      font-size: 1rem;
      line-height: 1.6;
      color: #CBD5E1;
    }
    .career-pill {
      display: inline-block;
      padding: 8px 20px;
      border-radius: 999px;
      border: 2px solid ${cor};
      color: ${cor};
      background: rgba(5, 217, 232, 0.08);
      font-weight: 700;
      font-size: 1.05rem;
      margin-bottom: 26px;
    }
    .metrics {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 14px;
      margin: 0 auto 26px;
      max-width: 740px;
    }
    .metric {
      background: rgba(11, 14, 20, 0.72);
      border: 1px solid #26324A;
      border-radius: 8px;
      padding: 12px 14px;
    }
    .metric small {
      display: block;
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: #8B9BB4;
      margin-bottom: 4px;
    }
    .metric strong {
      font-size: 1.05rem;
      color: #00F090;
      font-family: "JetBrains Mono", Consolas, monospace;
    }
    .verify-box {
      background: rgba(11, 14, 20, 0.85);
      border: 1px dashed rgba(255, 200, 87, 0.55);
      border-radius: 8px;
      padding: 14px 18px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
      text-align: left;
      font-family: "JetBrains Mono", Consolas, monospace;
      font-size: 0.78rem;
    }
    .verify-box strong {
      color: #FFC857;
      font-size: 0.92rem;
    }
    .sig {
      color: #7CF0FA;
      word-break: break-all;
    }
    @media print {
      body { background: #0B0E14 !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; padding: 0; }
      .toolbar { display: none !important; }
      .sheet { box-shadow: none; margin: 0 auto; }
    }
  </style>
</head>
<body>
  <div class="toolbar">
    <button type="button" onclick="window.print()">Imprimir / Salvar PDF</button>
    <button type="button" class="sec" onclick="window.close()">Fechar</button>
  </div>
  <div class="sheet">
    <div class="eyebrow">Certificado Oficial de Proficiência Prática</div>
    <h1 class="brand">AMANHECER LABS · CYBERSECURITY ACADEMY</h1>
    <p class="subtitle">Exame Cronometrado Sem Dicas · Validação Criptográfica Local</p>

    <div class="recipient-label">Certificamos que o(a) operador(a)</div>
    <div class="recipient">@${operador}</div>

    <p class="statement">
      concluiu com aprovação o exame cronometrado oficial da trilha de carreira abaixo,
      demonstrando domínio prático e defensivo sob condições controladas de tempo e sem consulta a dicas.
    </p>

    <div class="career-pill">${badge} · ${carreiraTitulo}</div>

    <div class="metrics">
      <div class="metric">
        <small>Aproveitamento</small>
        <strong>${nota}% (${acertos}/${totalQ})</strong>
      </div>
      <div class="metric">
        <small>Emitido em</small>
        <strong>${dataFmt}</strong>
      </div>
      <div class="metric">
        <small>Código de Verificação</small>
        <strong>${codigo}</strong>
      </div>
    </div>

    <div class="verify-box">
      <div>
        <div style="color:#8B9BB4;margin-bottom:3px;">VERIFICAÇÃO DE AUTENTICIDADE</div>
        <strong>${codigo}</strong>
      </div>
      <div style="flex:1;min-width:240px;">
        <div style="color:#8B9BB4;margin-bottom:3px;">ASSINATURA SHA-256</div>
        <span class="sig">${assinatura}</span>
      </div>
    </div>
  </div>
</body>
</html>`);
  win.document.close();
  return true;
}
