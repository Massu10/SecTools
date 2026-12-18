import React, { useEffect, useMemo, useState } from "react";
import { DIVISIONS } from "../../utils/divisions";
import { RetroDivisionIcon } from "../Common/RetroIcons";

const MACRO_GROUPS = [
  { id: "todas", label: "Todas", ids: null },
  { id: "core", label: "Core Sec", ids: ["red", "blue", "purple", "soceng"] },
  { id: "infra", label: "Infra & Cloud", ids: ["cloud", "devsecops", "netsec", "database", "ad", "ot"] },
  {
    id: "especialidades",
    label: "Especialidades",
    ids: ["ai", "mobile", "iot", "reversing", "crypto", "web3"],
  },
  { id: "intel", label: "Intel & Governança", ids: ["osint", "cti", "secarch", "grc"] },
];

function encontrarGrupoParaDivisao(divId) {
  const found = MACRO_GROUPS.find((g) => Array.isArray(g.ids) && g.ids.includes(divId));
  return found ? found.id : "core";
}

export default function DivisionSwitcher({ activeId, statsPorDivisao, onSelect }) {
  const [grupoAtivo, setGrupoAtivo] = useState(() => encontrarGrupoParaDivisao(activeId));

  useEffect(() => {
    if (grupoAtivo === "todas") return;
    const grp = MACRO_GROUPS.find((g) => g.id === grupoAtivo);
    if (grp && Array.isArray(grp.ids) && !grp.ids.includes(activeId)) {
      setGrupoAtivo(encontrarGrupoParaDivisao(activeId));
    }
  }, [activeId, grupoAtivo]);

  const divisoesVisiveis = useMemo(() => {
    const grp = MACRO_GROUPS.find((g) => g.id === grupoAtivo);
    if (!grp || !Array.isArray(grp.ids)) return DIVISIONS;
    const byId = new Map(DIVISIONS.map((d) => [d.id, d]));
    return grp.ids.map((id) => byId.get(id)).filter(Boolean);
  }, [grupoAtivo]);

  function selecionarGrupo(grupo) {
    setGrupoAtivo(grupo.id);
    if (Array.isArray(grupo.ids) && grupo.ids.length > 0 && !grupo.ids.includes(activeId)) {
      onSelect(grupo.ids[0]);
    }
  }

  return (
    <div className="division-switcher-wrap">
      <div className="macro-group-bar" role="group" aria-label="Filtrar divisões por macro-grupo">
        {MACRO_GROUPS.map((g) => {
          const qtd = Array.isArray(g.ids) ? g.ids.length : DIVISIONS.length;
          const isActive = grupoAtivo === g.id;
          return (
            <button
              key={g.id}
              type="button"
              className={`macro-group-pill ${isActive ? "active" : ""}`}
              onClick={() => selecionarGrupo(g)}
            >
              <span>{g.label}</span>
              <span className="macro-group-count">{qtd}</span>
            </button>
          );
        })}
      </div>

      <div className="team-switcher" role="tablist" aria-label="Divisões de Cibersegurança">
        {divisoesVisiveis.map((div) => {
          const st = statsPorDivisao[div.id] || { trilhas: [], labs: [], feitos: 0 };
          const total = st.labs.length;
          const pct = total > 0 ? Math.round((st.feitos / total) * 100) : 0;
          const isSelected = activeId === div.id;

          return (
            <button
              key={div.id}
              type="button"
              role="tab"
              aria-selected={isSelected}
              className={`team-tab ${div.id} ${isSelected ? "active" : ""}`}
              onClick={() => onSelect(div.id)}
            >
              <div className="team-tab-top">
                <span className="team-tab-icon">
                  <RetroDivisionIcon id={div.id} size={26} />
                </span>
                <div>
                  <strong className="team-tab-title">{div.title}</strong>
                  <small className="team-tab-sub">{div.subtitle}</small>
                </div>
              </div>

              <div>
                <div className="team-tab-meta">
                  <span>{st.trilhas.length} trilhas</span>
                  <span>
                    {st.feitos}/{total} labs ({pct}%)
                  </span>
                </div>
                <div className="div-mini-progress">
                  <div className="div-mini-fill" style={{ width: `${pct}%` }} />
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
