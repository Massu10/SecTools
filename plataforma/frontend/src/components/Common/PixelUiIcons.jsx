import React from "react";

/**
 * Ícones de UI em grade 24x24 pixel art (inspirados em Pixelarticons).
 * Mantêm consistência visual retrô com traços retos de 2px e cor herdada (currentColor).
 */
function PixelSvg({ size = 16, className = "", style, color, children }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      shapeRendering="crispEdges"
      className={`pixel-ui-icon ${className}`}
      style={{ display: "inline-block", verticalAlign: "middle", flexShrink: 0, color, ...style }}
      aria-hidden="true"
    >
      {children}
    </svg>
  );
}

export function PxPlay(props) {
  return (
    <PixelSvg {...props}>
      <path d="M6 4h2v2h2v2h2v2h4v4h-4v2h-2v2H8v2H6V4zm2 4v8h2v-2h2v-4h-2V8H8z" fill="currentColor" />
    </PixelSvg>
  );
}

export function PxSquare(props) {
  return (
    <PixelSvg {...props}>
      <path d="M5 5h14v14H5V5zm2 2v10h10V7H7z" fill="currentColor" />
      <rect x="9" y="9" width="6" height="6" fill="currentColor" />
    </PixelSvg>
  );
}

export function PxTrophy(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M6 3h12v2h3v5h-2v2h-2v-2h2V7h-1v4h-2v2h-2v2h-1v2h3v2h2v2H6v-2h2v-2h3v-2h-1v-2H8v-2H6V7H5v3h2v2H5v-2H3V5h3V3zm2 2v6h2v2h4v-2h2V5H8z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxAward(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M7 3h10v2h2v7h-2v2h-2v7h-2v-2h-2v2H9v-7H7v-2H5V5h2V3zm0 4v5h10V5H7v2zm4 7v4h2v-4h-2z"
        fill="currentColor"
      />
      <rect x="10" y="7" width="4" height="3" fill="currentColor" />
    </PixelSvg>
  );
}

export function PxCompass(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M6 3h12v2h2v2h1v10h-1v2h-2v2H6v-2H4v-2H3V7h1V5h2V3zm0 2v2H5v10h1v2h12v-2h1V7h-1V5H6zm8 3h2v4h-2v2h-2v2H8v-4h2v-2h2V8h2zm-2 4h-2v2h2v-2z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxActivity(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M3 12h4v-2h2V6h2v4h2v6h2v-4h2v-2h4v2h-2v2h-2v4h-4v-6h-2V8h-1v4H8v2H3v-2z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxLogOut(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M4 4h9v2H6v12h7v2H4V4zm11 4h2v2h2v4h-2v2h-2v-2h2v-1H9v-2h8v-1h-2V8z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxLogIn(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M11 4h9v16h-9v-2h7V6h-7V4zM9 8h2v2h2v4h-2v2H9v-2h2v-1H3v-2h8v-1H9V8z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxUserPlus(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M7 4h6v6H7V4zm2 2v2h2V6H9zm-5 8h12v6H4v-6zm2 2v2h8v-2H6zm12-8h2v3h3v2h-3v3h-2v-3h-3V9h3V6z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxPanelClose(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M3 4h18v16H3V4zm2 2v12h4V6H5zm6 0v12h8V6h-8zm4 3h2v2h-2v2h2v2h-2v-2h-2v-2h2V9z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxPanelOpen(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M3 4h18v16H3V4zm2 2v12h4V6H5zm6 0v12h8V6h-8zm2 3h2v2h2v2h-2v2h-2v-2h2v-2h-2V9z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxChevronDown(props) {
  return (
    <PixelSvg {...props}>
      <path d="M5 8h2v2h2v2h2v2h2v-2h2v-2h2V8h2v2h-2v2h-2v2h-2v2h-2v-2H9v-2H7v-2H5V8z" fill="currentColor" />
    </PixelSvg>
  );
}

export function PxChevronRight(props) {
  return (
    <PixelSvg {...props}>
      <path d="M8 5h2v2h2v2h2v2h2v2h-2v2h-2v2h-2v2H8v-2h2v-2h2v-2h2v-2h-2V9h-2V7H8V5z" fill="currentColor" />
    </PixelSvg>
  );
}

export function PxChevronsUpDown(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M11 4h2v2h2v2h2v2h-2V8h-2V6h-2v2H9v2H7V8h2V6h2V4zM7 14h2v2h2v2h2v-2h2v-2h2v2h-2v2h-2v2h-2v-2H9v-2H7v-2z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxSparkles(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M11 3h2v4h2v2h4v2h-4v2h-2v4h-2v-4H9v-2H5V9h4V7h2V3zm0 6H9v2h2v2h2v-2h2V9h-2V7h-2v2zM4 16h2v2h2v2H6v2H4v-2H2v-2h2v-2zm15-1h2v2h1v2h-1v1h-2v-1h-1v-2h1v-2z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxFlag(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M5 3h2v18H5V3zm2 1h12v2h-2v2h-2v2h2v2h2v2H7V4zm2 2v6h6v-2h-2V8h2V6H9z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxCheck(props) {
  return (
    <PixelSvg {...props}>
      <path d="M18 6h2v2h-2v2h-2v2h-2v2h-2v2h-2v2H8v-2H6v-2H4v-2h2v2h2v2h2v-2h2v-2h2v-2h2V8h2V6z" fill="currentColor" />
    </PixelSvg>
  );
}

export function PxCheckCircle(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M7 3h10v2h2v2h2v10h-2v2h-2v2H7v-2H5v-2H3V7h2V5h2V3zm0 2v2H5v10h2v2h10v-2h2V7h-2V5H7zm9 3h2v2h-2v2h-2v2h-2v2h-2v-2H8v-2H6v-2h2v2h2v2h2v-2h2v-2h2V8z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxRotateCcw(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M6 4h2v3h3v2H4V4h2zm3 0h8v2h2v2h2v8h-2v2h-2v2H7v-2H5v-2h2v2h10v-2h2V8h-2V6H9V4z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxRefresh(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M16 4h4v6h-6V8h3V6H7v2H5v4H3V8h2V6h2V4h9zM4 14h6v2H7v2h10v-2h2v-4h2v4h-2v2h-2v2H7v-2H4v-4z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxSwap(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M15 4h2v2h2v2h2v2h-2v2h-2v-2h-1V9H5V7h11V6h-1V4zM7 12h2v2H8v1h11v2H8v1h1v2H7v-2H5v-2H3v-2h2v-2h2v2z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxSearch(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M6 3h8v2h2v2h2v6h-2v2h-2v2H6v-2H4v-2H3V7h1V5h2V3zm0 2v2H5v6h1v2h8v-2h2V7h-2V5H6zm10 11h2v2h2v2h-2v-2h-2v-2z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxClose(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M5 5h2v2h2v2h2v2h2V9h2V7h2V5h2v2h-2v2h-2v2h-2v2h2v2h2v2h2v2h-2v-2h-2v-2h-2v-2h-2v2H9v2H7v2H5v-2h2v-2h2v-2h2v-2H9V9H7V7H5V5z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxArrowLeft(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M10 5h2v2h-2v2H8v2h13v2H8v2h2v2h2v2h-2v-2H8v-2H6v-2H4v-2h2V9h2V7h2V5z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxBook(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M4 4h7v2h2V4h7v16h-7v-2h-2v2H4V4zm2 2v12h5v-2h2v2h5V6h-5v10h-2V6H6z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxContainer(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M10 3h4v2h4v2h3v10h-3v2h-4v2h-4v-2H6v-2H3V7h3V5h4V3zm0 2v2H6v2H5v6h1v2h4v2h4v-2h4v-2h1V9h-1V7h-4V5h-4zm1 4h2v6h-2V9zm-3 1h2v4H8v-4zm6 0h2v4h-2v-4z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxShield(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M10 3h4v1h5v2h1v6h-1v3h-2v2h-2v2h-2v2h-2v-2H9v-2H7v-2H5v-3H4V6h1V4h5V3zm0 2v1H6v6h1v2h2v2h2v2h2v-2h2v-2h2v-2h1V6h-4V5h-4zm5 3h2v2h-2v2h-2v2h-2v-2H9v-2h2v2h2v-2h2V8z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxTimer(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M9 2h6v2h-2v2h4v2h2v2h1v6h-1v2h-2v2H7v-2H5v-2H4v-6h1V8h2V6h4V4H9V2zm-2 6v2H6v6h1v2h10v-2h1v-6h-1V8H7zm4 2h2v4h3v2h-5v-6z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxExternalLink(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M4 4h8v2H6v12h12v-6h2v8H4V4zm10 0h6v6h-2V7h-2v2h-2v2h-2v2h-2v-2h2V9h2V7h2V6h-2V4z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxCopy(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M4 3h11v4h5v14H9v-4H4V3zm2 2v10h3V7h4V5H6zm5 4v10h7V9h-7z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxEye(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M8 6h8v2h3v2h2v4h-2v2h-3v2H8v-2H5v-2H3v-4h2V8h3V6zm0 2v2H5v4h3v2h8v-2h3v-4h-3V8H8zm2 2h4v4h-4v-4z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxEyeOff(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M3 3h2v2h2v2h10v2h3v2h1v4h-2v2h-1v2h2v2h-2v-2h-2v-2H8v-2H5v-2H3v-4h2V9h1V7H4V5H3V3zm5 7v4h3v2h4v-2h-3v-2h-2v-2H8zm6 0h2v2h3v-2h-3V8h-2v2z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxDownload(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M11 3h2v10h2v-2h2v2h-2v2h-2v2h-2v-2H9v-2H7v-2h2v2h2V3zM4 17h2v2h12v-2h2v4H4v-4z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxPrinter(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M7 3h10v5h4v9h-4v4H7v-4H3V8h4V3zm2 2v3h6V5H9zm-4 5v5h2v-2h10v2h2v-5H5zm4 5v4h6v-4H9z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxCloud(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M8 6h7v2h2v2h3v2h1v5h-1v2H4v-2H3v-4h1v-2h2V8h2V6zm0 2v2H6v3H5v4h14v-5h-3v-2h-2V8H8z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxDrive(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M4 4h16v16H4V4zm2 2v8h12V6H6zm0 10v2h12v-2H6zm2-8h8v2H8V8zm8 8h2v2h-2v-2z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxKey(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M5 7h8v2h2v2h6v4h-2v-2h-2v2h-2v-2h-2v2h-2v2H5v-2H3V9h2V7zm0 2v6h6V9H5zm2 2h2v2H7v-2z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxCrown(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M3 6h2v2h2v2h2V8h2V6h2v2h2v2h2V8h2V6h2v12H3V6zm2 4v6h14v-6h-2v2h-2v-2h-2V8h-2v2H9v2H7v-2H5z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}

export function PxMedal(props) {
  return (
    <PixelSvg {...props}>
      <path
        d="M6 3h12v2h-2v3h2v2h1v6h-1v2h-2v2H8v-2H6v-2H5v-6h1V8h2V5H6V3zm4 2v3h4V5h-4zm-3 5v6h2v2h6v-2h2v-6H7zm4 1h2v4h-2v-4z"
        fill="currentColor"
      />
    </PixelSvg>
  );
}
