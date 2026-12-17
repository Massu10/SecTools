"""
ranking_online.py — Integração opcional do Ranking com Google Sheets (via Apps Script Web App).

Quando RANKING_ONLINE_URL está configurada no .env / docker-compose:
- Ao capturar uma flag ou concluir um lab, envia a pontuação atualizada (@apelido, nível,
  pontos, flags, labs concluídos) para a planilha no Google Drive.
- Ao abrir a tela de Ranking, puxa o placar online atualizado (com cache curto de 15s e
  fallback automático para o MongoDB local caso esteja sem internet).
"""

from __future__ import annotations

import json
import os
import threading
import time
import urllib.error
import urllib.request
from typing import Any


class OnlineRankingClient:
    def __init__(self) -> None:
        self.url = os.getenv("RANKING_ONLINE_URL", "").strip()
        self.token = os.getenv("RANKING_SYNC_TOKEN", "").strip()
        self.cache_ttl = int(os.getenv("RANKING_CACHE_TTL", "15"))
        self._lock = threading.Lock()
        self._cache_itens: list[dict[str, Any]] | None = None
        self._cache_ts: float = 0.0
        self._ultimo_erro: str = ""
        self._ultimo_sync: str = ""

    @property
    def habilitado(self) -> bool:
        return bool(self.url and self.url.startswith(("http://", "https://")))

    def status(self) -> dict[str, Any]:
        return {
            "habilitado": self.habilitado,
            "fonte": "google_sheets" if self.habilitado else "local",
            "ultimo_sync": self._ultimo_sync,
            "erro": self._ultimo_erro,
        }

    def invalidar_cache(self) -> None:
        with self._lock:
            self._cache_ts = 0.0

    def enviar_progresso(self, usuario: dict[str, Any], assincrono: bool = True) -> dict[str, Any]:
        """Envia o placar público do usuário (@apelido) para a planilha online."""
        if not self.habilitado:
            return {"sincronizado": False, "motivo": "Ranking online não configurado."}

        flags_map = usuario.get("flags_capturadas", {})
        total_flags = (
            int(usuario["total_flags"])
            if "total_flags" in usuario
            else sum(len(v) for v in flags_map.values() if isinstance(v, list))
        )
        labs_ok = usuario.get("labs_concluidos", [])
        trilhas_ok = usuario.get("trilhas_concluidas", [])

        payload = {
            "token": self.token,
            "apelido": str(usuario.get("apelido", "")).strip(),
            "nivel": str(usuario.get("nivel", "Iniciante")),
            "pontos": int(usuario.get("pontos", 0)),
            "total_flags": total_flags,
            "labs_count": len(labs_ok) if isinstance(labs_ok, list) else int(labs_ok or 0),
            "trilhas_count": len(trilhas_ok) if isinstance(trilhas_ok, list) else int(trilhas_ok or 0),
            "labs_concluidos": labs_ok if isinstance(labs_ok, list) else [],
        }

        def _post() -> dict[str, Any]:
            try:
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                req = urllib.request.Request(
                    self.url,
                    data=body,
                    method="POST",
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=8) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                self._ultimo_erro = ""
                self._ultimo_sync = time.strftime("%H:%M:%S")
                self.invalidar_cache()
                return {"sincronizado": True, "resposta": raw[:200]}
            except Exception as exc:
                self._ultimo_erro = str(exc)
                return {"sincronizado": False, "erro": str(exc)}

        if assincrono:
            threading.Thread(target=_post, daemon=True).start()
            return {"sincronizado": True, "assincrono": True}
        return _post()

    def buscar_ranking(self, forcar: bool = False) -> list[dict[str, Any]] | None:
        """Busca a lista pública do ranking na planilha online (retorna None em caso de falha/desativado)."""
        if not self.habilitado:
            return None

        agora = time.time()
        with self._lock:
            if not forcar and self._cache_itens is not None and (agora - self._cache_ts) < self.cache_ttl:
                return list(self._cache_itens)

        try:
            req = urllib.request.Request(self.url, method="GET", headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                dados = json.loads(resp.read().decode("utf-8", errors="replace"))

            brutos = dados.get("ranking", dados if isinstance(dados, list) else [])
            itens: list[dict[str, Any]] = []
            for row in brutos:
                if not isinstance(row, dict) or not row.get("apelido"):
                    continue
                labs_raw = row.get("labs_concluidos", [])
                labs_count = int(row.get("labs_count", len(labs_raw) if isinstance(labs_raw, list) else 0))
                itens.append(
                    {
                        "id": f"sheet:{str(row['apelido']).lower()}",
                        "apelido": str(row["apelido"]).strip(),
                        "nivel": str(row.get("nivel") or "Iniciante"),
                        "pontos": int(row.get("pontos") or 0),
                        "total_flags": int(row.get("total_flags") or 0),
                        "labs_count": labs_count,
                        "labs_concluidos": labs_raw if isinstance(labs_raw, list) else [],
                    }
                )

            itens.sort(key=lambda u: (-u["pontos"], -u["total_flags"], u["apelido"].lower()))
            with self._lock:
                self._cache_itens = itens
                self._cache_ts = time.time()
                self._ultimo_erro = ""
                self._ultimo_sync = time.strftime("%H:%M:%S")
            return list(itens)
        except Exception as exc:
            self._ultimo_erro = str(exc)
            return None
