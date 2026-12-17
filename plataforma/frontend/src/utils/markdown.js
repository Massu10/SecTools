function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function formatInline(text) {
  return escapeHtml(text)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[^*])\*([^*]+)\*(?!\*)/g, "$1<em>$2</em>")
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, "<span>$1</span>");
}

export function renderMarkdown(md) {
  const lines = String(md || "").split(/\r?\n/);
  let html = "";
  let listTag = ""; // "" | "ul" | "ol"
  let inCode = false;
  let codeBuf = [];
  let tableRows = [];

  const flushList = () => {
    if (listTag) {
      html += `</${listTag}>`;
      listTag = "";
    }
  };

  const openList = (tag) => {
    if (listTag && listTag !== tag) {
      html += `</${listTag}>`;
      listTag = "";
    }
    if (!listTag) {
      html += `<${tag}>`;
      listTag = tag;
    }
  };

  const flushTable = () => {
    if (!tableRows.length) return;
    const rows = tableRows.filter((r) => !/^\|?\s*[-:| ]+\s*\|?$/.test(r));
    if (rows.length) {
      html += "<table>";
      rows.forEach((row, idx) => {
        const cells = row
          .replace(/^\|/, "")
          .replace(/\|$/, "")
          .split("|")
          .map((c) => c.trim());
        const tag = idx === 0 ? "th" : "td";
        if (idx === 0) html += "<thead>";
        if (idx === 1) html += "<tbody>";
        html += "<tr>" + cells.map((c) => `<${tag}>${formatInline(c)}</${tag}>`).join("") + "</tr>";
        if (idx === 0) html += "</thead>";
      });
      if (rows.length > 1) html += "</tbody>";
      html += "</table>";
    }
    tableRows = [];
  };

  for (const raw of lines) {
    if (raw.trim().startsWith("```")) {
      flushList();
      flushTable();
      if (inCode) {
        html += `<pre><code>${escapeHtml(codeBuf.join("\n"))}</code></pre>`;
        codeBuf = [];
        inCode = false;
      } else {
        inCode = true;
      }
      continue;
    }
    if (inCode) {
      codeBuf.push(raw);
      continue;
    }

    const line = raw.trim();
    if (line.startsWith("|") && line.endsWith("|")) {
      flushList();
      tableRows.push(line);
      continue;
    }
    flushTable();

    if (!line || line === "---") {
      flushList();
      continue;
    }
    if (line.startsWith("### ")) {
      flushList();
      html += `<h3>${formatInline(line.slice(4))}</h3>`;
    } else if (line.startsWith("## ")) {
      flushList();
      html += `<h2>${formatInline(line.slice(3))}</h2>`;
    } else if (line.startsWith("# ")) {
      flushList();
      html += `<h1>${formatInline(line.slice(2))}</h1>`;
    } else if (line.startsWith("> ")) {
      flushList();
      html += `<blockquote>${formatInline(line.slice(2))}</blockquote>`;
    } else if (line.startsWith("- ")) {
      openList("ul");
      html += `<li>${formatInline(line.slice(2))}</li>`;
    } else if (/^\d+\.\s/.test(line)) {
      openList("ol");
      html += `<li>${formatInline(line.replace(/^\d+\.\s/, ""))}</li>`;
    } else {
      flushList();
      html += `<p>${formatInline(line)}</p>`;
    }
  }

  flushList();
  flushTable();
  if (inCode) {
    html += `<pre><code>${escapeHtml(codeBuf.join("\n"))}</code></pre>`;
  }
  return html;
}
