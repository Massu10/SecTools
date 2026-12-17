import React from "react";
import AmanhecerIcon from "../Common/AmanhecerIcon";

export default function AuthLayout({ title, subtitle, children }) {
  return (
    <div className="auth-wrapper">
      <div className="auth-card">
        <div className="auth-logo">
          <div className="brand-icon">
            <AmanhecerIcon size={44} />
          </div>
          <div>
            <div className="brand-title">Amanhecer Labs</div>
            <span className="brand-sub">Plataforma de Trilhas & CTF</span>
          </div>
        </div>
        <h2 style={{ marginTop: 0, marginBottom: 6 }}>{title}</h2>
        <p style={{ marginTop: 0, marginBottom: 18, color: "var(--muted)", fontSize: "0.88rem" }}>
          {subtitle}
        </p>
        {children}
      </div>
    </div>
  );
}
