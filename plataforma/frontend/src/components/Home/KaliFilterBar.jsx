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

export default function KaliFilterBar({
  divisaoShort,
  buscaTexto,
  toolFiltro,
  totalEncontrados,
  onBuscaChange,
  onToolToggle,
  onClear,
}) {
  const filtroAtivo = Boolean(buscaTexto.trim() || toolFiltro);

  return (
    <div className="kali-filter-bar">
      <div className="kali-search-row">
        <div className="kali-search-input-wrap">
          <PxSearch size={16} color="var(--info)" />
          <input
            type="text"
            value={buscaTexto}
            onChange={(e) => onBuscaChange(e.target.value)}
            placeholder={`Buscar lab ou ferramenta em ${divisaoShort} (ex: nmap, .eml, docker, xor)...`}
          />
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
        <span style={{ fontSize: "0.74rem", color: "var(--muted)" }}>Ferramentas:</span>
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
