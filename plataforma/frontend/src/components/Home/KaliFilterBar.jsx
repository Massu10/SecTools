import React from "react";
import { PxSearch, PxClose } from "../Common/PixelUiIcons";

const KALI_TOOLS_FILTER = [
  "nmap",
  "curl",
  "nc",
  "john",
  "hashcat",
  "tshark",
  "python",
  "openssl",
  "exiftool",
  "jq",
  "grep",
  "git",
  "docker",
  "strings",
];

const STATUS_OPTIONS = [
  { id: "todos", label: "Todos" },
  { id: "nao_iniciados", label: "Não iniciados" },
  { id: "em_andamento", label: "Em andamento" },
  { id: "concluidos", label: "Concluídos" },
  { id: "favoritos", label: "Favoritos ★" },
  { id: "sem_writeup", label: "Sem Write-up" },
];

const ALVO_OPTIONS = [
  { id: "todos", label: "Todos" },
  { id: "web-labs", label: "web-labs" },
  { id: "alvo-rede", label: "alvo-rede" },
  { id: "app-interativo", label: "app-interativo" },
  { id: "siem-lab", label: "siem-lab" },
  { id: "linux-box", label: "linux-box" },
  { id: "cloud-api-lab", label: "cloud-api-lab" },
  { id: "multi-container", label: "Range 2–3 nós" },
];

const FRAMEWORK_OPTIONS = [
  { id: "todos", label: "Todos" },
  { id: "BTL1", label: "BTL1" },
  { id: "eJPT", label: "eJPT" },
  { id: "Security+", label: "Security+" },
  { id: "CySA+", label: "CySA+" },
  { id: "AWS Security", label: "AWS Security" },
  { id: "CKS", label: "CKS" },
  { id: "OWASP", label: "OWASP" },
  { id: "MITRE", label: "MITRE" },
];

export default function KaliFilterBar({
  divisaoShort,
  buscaTexto,
  toolFiltro,
  statusFiltro = "todos",
  alvoFiltro = "todos",
  frameworkFiltro = "todos",
  totalEncontrados,
  onBuscaChange,
  onToolToggle,
  onStatusChange,
  onAlvoChange,
  onFrameworkChange,
  onClear,
}) {
  const filtroAtivo = Boolean(
    buscaTexto.trim() ||
      toolFiltro ||
      statusFiltro !== "todos" ||
      alvoFiltro !== "todos" ||
      frameworkFiltro !== "todos"
  );

  return (
    <div className="kali-filter-bar">
      <div className="kali-search-row">
        <div className="kali-search-input-wrap">
          <PxSearch size={16} color="var(--info)" />
          <input
            id="busca-global-labs"
            type="text"
            value={buscaTexto}
            onChange={(e) => onBuscaChange(e.target.value)}
            placeholder={`Buscar lab ou ferramenta em ${divisaoShort} (atalho / · ex: nmap, .eml, docker)...`}
          />
          {!filtroAtivo && <kbd className="search-kbd-hint">/</kbd>}
          {filtroAtivo && (
            <>
              <span className="badge accent">{totalEncontrados} lab(s)</span>
              <button
                type="button"
                className="icon-btn"
                style={{ width: 26, height: 26 }}
                onClick={onClear}
                title="Limpar filtros"
              >
                <PxClose size={13} />
              </button>
            </>
          )}
        </div>
      </div>

      <div className="kali-chips-row">
        <span className="filter-row-label">Status:</span>
        {STATUS_OPTIONS.map((opt) => (
          <button
            key={opt.id}
            type="button"
            className={`kali-chip ${statusFiltro === opt.id ? "active" : ""}`}
            onClick={() => onStatusChange?.(opt.id)}
          >
            {opt.label}
          </button>
        ))}
      </div>

      <div className="kali-chips-row">
        <span className="filter-row-label">Alvo:</span>
        {ALVO_OPTIONS.map((opt) => (
          <button
            key={opt.id}
            type="button"
            className={`kali-chip ${alvoFiltro === opt.id ? "active" : ""}`}
            onClick={() => onAlvoChange?.(opt.id)}
          >
            {opt.label}
          </button>
        ))}
      </div>

      <div className="kali-chips-row">
        <span className="filter-row-label">Framework:</span>
        {FRAMEWORK_OPTIONS.map((opt) => (
          <button
            key={opt.id}
            type="button"
            className={`kali-chip ${frameworkFiltro === opt.id ? "active" : ""}`}
            onClick={() => onFrameworkChange?.(opt.id)}
          >
            {opt.label}
          </button>
        ))}
      </div>

      <div className="kali-chips-row">
        <span className="filter-row-label">Ferramentas:</span>
        {KALI_TOOLS_FILTER.map((tool) => (
          <button
            key={tool}
            type="button"
            className={`kali-chip ${toolFiltro === tool ? "active" : ""}`}
            onClick={() => onToolToggle(tool)}
          >
            {tool}
          </button>
        ))}
      </div>
    </div>
  );
}
