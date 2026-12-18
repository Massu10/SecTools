import React, { useEffect } from "react";
import { PxClose, PxSparkles } from "./PixelUiIcons";
import { RetroCrownIcon, RetroCheckpointFlag, RetroPixelIcon } from "./RetroIcons";

const TOAST_META = {
  flag: {
    cls: "toast-flag",
    defaultTitle: "STAGE CLEAR!",
    renderIcon: () => <RetroCheckpointFlag captured={true} size={22} />,
  },
  boss: {
    cls: "toast-boss",
    defaultTitle: "BOSS DERROTADO!",
    renderIcon: () => <RetroCrownIcon size={22} />,
  },
  medal: {
    cls: "toast-medal",
    defaultTitle: "MEDALHA DESBLOQUEADA!",
    renderIcon: () => <RetroPixelIcon name="trophy" size={22} />,
  },
  daily: {
    cls: "toast-daily",
    defaultTitle: "MISSÃO DO DIA 2×!",
    renderIcon: () => <PxSparkles size={20} />,
  },
  info: {
    cls: "toast-info",
    defaultTitle: "AMANHECER LABS",
    renderIcon: () => <RetroPixelIcon name="star" size={20} />,
  },
};

function ToastItem({ toast, onDismiss }) {
  useEffect(() => {
    const timer = setTimeout(() => {
      onDismiss?.(toast.id);
    }, 4500);
    return () => clearTimeout(timer);
  }, [toast.id, onDismiss]);

  const meta = TOAST_META[toast.tipo] || TOAST_META.info;

  return (
    <div className={`arcade-toast ${meta.cls}`} role="status" aria-live="polite">
      <div className="arcade-toast-icon">{meta.renderIcon()}</div>
      <div className="arcade-toast-body">
        <strong className="arcade-toast-title">{toast.titulo || meta.defaultTitle}</strong>
        {toast.detalhe && <p className="arcade-toast-desc">{toast.detalhe}</p>}
      </div>
      <button
        type="button"
        className="arcade-toast-close"
        onClick={() => onDismiss?.(toast.id)}
        aria-label="Fechar notificação"
      >
        <PxClose size={14} />
      </button>
      <div className="arcade-toast-bar" />
    </div>
  );
}

export default function ArcadeToast({ toasts = [], onDismiss }) {
  if (!toasts.length) return null;

  return (
    <div className="arcade-toast-stack" aria-label="Notificações Arcade">
      {toasts.map((toast) => (
        <ToastItem key={toast.id} toast={toast} onDismiss={onDismiss} />
      ))}
    </div>
  );
}
