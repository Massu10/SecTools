/**
 * Amanhecer Labs — Ranking Online via Google Sheets (Apps Script Web App)
 *
 * Como instalar (1 minuto):
 * 1. Crie uma planilha no seu Google Drive (ex.: "Amanhecer Labs - Ranking").
 * 2. Vá em Extensões -> Apps Script e cole todo este arquivo.
 * 3. (Opcional) Defina SYNC_TOKEN abaixo igual ao RANKING_SYNC_TOKEN do seu .env.
 * 4. Clique em Implantar -> Nova implantação -> App da Web:
 *      - Executar como: Eu
 *      - Quem pode acessar: Qualquer pessoa
 * 5. Copie a URL gerada (https://script.google.com/macros/s/.../exec) e coloque em
 *    RANKING_ONLINE_URL no arquivo plataforma/.env.
 */

const SHEET_NAME = "Ranking";
const SYNC_TOKEN = ""; // Opcional: preencha se quiser exigir um token no POST

function getOrCreateSheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_NAME);
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow([
      "apelido",
      "nivel",
      "pontos",
      "total_flags",
      "labs_count",
      "trilhas_count",
      "atualizado_em",
    ]);
    sheet.setFrozenRows(1);
  }
  return sheet;
}

function jsonOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(
    ContentService.MimeType.JSON
  );
}

function doGet() {
  const sheet = getOrCreateSheet_();
  const rows = sheet.getDataRange().getValues();
  const ranking = [];

  for (let i = 1; i < rows.length; i++) {
    const [apelido, nivel, pontos, totalFlags, labsCount, trilhasCount, atualizadoEm] = rows[i];
    if (!apelido) continue;
    ranking.push({
      apelido: String(apelido).trim(),
      nivel: String(nivel || "Iniciante"),
      pontos: Number(pontos) || 0,
      total_flags: Number(totalFlags) || 0,
      labs_count: Number(labsCount) || 0,
      trilhas_count: Number(trilhasCount) || 0,
      atualizado_em: atualizadoEm ? String(atualizadoEm) : "",
    });
  }

  ranking.sort((a, b) => b.pontos - a.pontos || b.total_flags - a.total_flags);
  return jsonOut_({ ok: true, total: ranking.length, ranking: ranking });
}

function doPost(e) {
  try {
    const data = JSON.parse((e && e.postData && e.postData.contents) || "{}");
    if (SYNC_TOKEN && String(data.token || "") !== SYNC_TOKEN) {
      return jsonOut_({ ok: false, erro: "Token inválido." });
    }

    const apelido = String(data.apelido || "").trim();
    if (!apelido) {
      return jsonOut_({ ok: false, erro: "Campo apelido obrigatório." });
    }

    const nivel = String(data.nivel || "Iniciante");
    const pontos = Number(data.pontos) || 0;
    const totalFlags = Number(data.total_flags) || 0;
    const labsCount = Number(data.labs_count) || 0;
    const trilhasCount = Number(data.trilhas_count) || 0;
    const agora = new Date().toISOString();

    const sheet = getOrCreateSheet_();
    const values = sheet.getDataRange().getValues();
    let targetRow = -1;

    for (let i = 1; i < values.length; i++) {
      if (String(values[i][0] || "").trim().toLowerCase() === apelido.toLowerCase()) {
        targetRow = i + 1;
        break;
      }
    }

    const linha = [apelido, nivel, pontos, totalFlags, labsCount, trilhasCount, agora];
    if (targetRow > 0) {
      sheet.getRange(targetRow, 1, 1, linha.length).setValues([linha]);
    } else {
      sheet.appendRow(linha);
    }

    return jsonOut_({ ok: true, apelido: apelido, pontos: pontos, atualizado_em: agora });
  } catch (err) {
    return jsonOut_({ ok: false, erro: String(err) });
  }
}
