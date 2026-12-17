import React from "react";
import { DIVISIONS } from "../../utils/divisions";
import { RetroDivisionIcon } from "../Common/RetroIcons";

export default function DivisionSwitcher({ activeId, statsPorDivisao, onSelect }) {
  return (
    <div className="team-switcher" role="tablist" aria-label="Divisões de Cibersegurança">
      {DIVISIONS.map((div) => {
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
  );
}
