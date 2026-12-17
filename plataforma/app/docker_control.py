"""
docker_control.py — Controle seguro (por allowlist) de containers dos labs via Docker SDK,
garantindo que apenas 1 laboratório fique em execução por vez na plataforma.
"""

from __future__ import annotations

import threading
from typing import Any

try:
    import docker
    from docker.errors import NotFound
except ImportError:  # pragma: no cover
    docker = None
    NotFound = Exception

# Allowlist estrita de containers que a plataforma pode gerenciar
CONTAINERS_PERMITIDOS = {
    "amanhecer-lab01-alvo",
    "amanhecer-lab01-atacante",
    "amanhecer-web-labs",
}

_LOCK = threading.Lock()
_LAB_ATIVO: dict[str, Any] = {
    "lab_id": None,
    "titulo": None,
    "containers": [],
}


def _obter_cliente():
    if docker is None:
        raise RuntimeError("Biblioteca Python 'docker' não instalada.")
    return docker.from_env(timeout=10)


def _filtrar_permitidos(nomes: list[str]) -> list[str]:
    return [n for n in nomes if n in CONTAINERS_PERMITIDOS]


def obter_lab_ativo() -> dict[str, Any]:
    with _LOCK:
        return {
            "lab_id": _LAB_ATIVO["lab_id"],
            "titulo": _LAB_ATIVO["titulo"],
        }


def _parar_lista(client, nomes: list[str]) -> list[dict[str, Any]]:
    resultados = []
    for nome in _filtrar_permitidos(nomes):
        try:
            c = client.containers.get(nome)
            if c.status == "running":
                c.stop(timeout=3)
            c.reload()
            resultados.append({"nome": nome, "status": c.status, "ativo": c.status == "running"})
        except NotFound:
            resultados.append({"nome": nome, "status": "nao_criado", "ativo": False})
    return resultados


def _iniciar_lista(client, nomes: list[str]) -> list[dict[str, Any]]:
    resultados = []
    for nome in _filtrar_permitidos(nomes):
        try:
            c = client.containers.get(nome)
            if c.status != "running":
                c.start()
            c.reload()
            resultados.append({"nome": nome, "status": c.status, "ativo": c.status == "running"})
        except NotFound:
            resultados.append({"nome": nome, "status": "nao_criado", "ativo": False})
    return resultados


def _reiniciar_lista(client, nomes: list[str]) -> list[dict[str, Any]]:
    resultados = []
    for nome in _filtrar_permitidos(nomes):
        try:
            c = client.containers.get(nome)
            c.restart(timeout=3)
            c.reload()
            resultados.append({"nome": nome, "status": c.status, "ativo": c.status == "running"})
        except NotFound:
            resultados.append({"nome": nome, "status": "nao_criado", "ativo": False})
    return resultados


def status_containers(nomes: list[str], lab_id: str | None = None) -> dict[str, Any]:
    permitidos = _filtrar_permitidos(nomes)
    ativo_info = obter_lab_ativo()
    este_lab_ativo = bool(lab_id and ativo_info["lab_id"] == lab_id)
    outro_lab_ativo = bool(ativo_info["lab_id"] and ativo_info["lab_id"] != lab_id)

    if not permitidos:
        return {
            "disponivel": False,
            "todos_ativos": False,
            "este_lab_ativo": este_lab_ativo,
            "outro_lab_ativo": outro_lab_ativo,
            "lab_ativo_id": ativo_info["lab_id"],
            "lab_ativo_titulo": ativo_info["titulo"],
            "detalhe": "Nenhum container configurado para este lab.",
            "containers": [],
        }

    try:
        client = _obter_cliente()
        itens = []
        for nome in permitidos:
            try:
                c = client.containers.get(nome)
                c.reload()
                itens.append(
                    {
                        "nome": nome,
                        "status": c.status,
                        "ativo": c.status == "running",
                    }
                )
            except NotFound:
                itens.append({"nome": nome, "status": "nao_criado", "ativo": False})
        client.close()

        containers_rodando = all(i["ativo"] for i in itens)
        # Se este lab estava marcado como ativo mas os containers foram parados externamente, limpa o estado
        if este_lab_ativo and not containers_rodando:
            with _LOCK:
                if _LAB_ATIVO["lab_id"] == lab_id:
                    _LAB_ATIVO["lab_id"] = None
                    _LAB_ATIVO["titulo"] = None
                    _LAB_ATIVO["containers"] = []
            este_lab_ativo = False
            ativo_info = {"lab_id": None, "titulo": None}

        return {
            "disponivel": True,
            "todos_ativos": este_lab_ativo and containers_rodando,
            "este_lab_ativo": este_lab_ativo and containers_rodando,
            "outro_lab_ativo": outro_lab_ativo,
            "lab_ativo_id": ativo_info["lab_id"],
            "lab_ativo_titulo": ativo_info["titulo"],
            "containers": itens,
        }
    except Exception as exc:
        return {
            "disponivel": False,
            "todos_ativos": False,
            "este_lab_ativo": False,
            "outro_lab_ativo": outro_lab_ativo,
            "lab_ativo_id": ativo_info["lab_id"],
            "lab_ativo_titulo": ativo_info["titulo"],
            "detalhe": f"Docker socket indisponível: {exc}",
            "containers": [{"nome": n, "status": "desconhecido", "ativo": False} for n in permitidos],
        }


class OutroLabAtivoError(Exception):
    def __init__(self, lab_ativo_id: str, lab_ativo_titulo: str) -> None:
        self.lab_ativo_id = lab_ativo_id
        self.lab_ativo_titulo = lab_ativo_titulo
        super().__init__(
            f"Já existe um laboratório ativo ({lab_ativo_titulo}). Pare-o antes de iniciar outro."
        )


def controlar_lab_unico(
    lab_id: str,
    titulo: str,
    nomes: list[str],
    acao: str,
    forcar_troca: bool = False,
) -> dict[str, Any]:
    if acao not in ("iniciar", "parar", "reiniciar"):
        raise ValueError("Ação inválida. Use: iniciar, parar ou reiniciar.")

    permitidos = _filtrar_permitidos(nomes)
    if not permitidos:
        raise ValueError("Este laboratório não possui containers gerenciáveis configurados.")

    with _LOCK:
        atual_id = _LAB_ATIVO["lab_id"]
        atual_titulo = _LAB_ATIVO["titulo"]
        atual_containers = list(_LAB_ATIVO["containers"])

        if acao == "iniciar" and atual_id and atual_id != lab_id and not forcar_troca:
            raise OutroLabAtivoError(atual_id, atual_titulo or atual_id)

        client = _obter_cliente()
        try:
            if acao == "iniciar":
                if atual_id and atual_id != lab_id and forcar_troca:
                    _parar_lista(client, atual_containers)
                resultados = _iniciar_lista(client, permitidos)
                if all(r["ativo"] for r in resultados):
                    _LAB_ATIVO["lab_id"] = lab_id
                    _LAB_ATIVO["titulo"] = titulo
                    _LAB_ATIVO["containers"] = permitidos
            elif acao == "parar":
                resultados = _parar_lista(client, permitidos)
                if atual_id == lab_id or not atual_id:
                    _LAB_ATIVO["lab_id"] = None
                    _LAB_ATIVO["titulo"] = None
                    _LAB_ATIVO["containers"] = []
            else:  # reiniciar
                if atual_id and atual_id != lab_id:
                    raise OutroLabAtivoError(atual_id, atual_titulo or atual_id)
                resultados = _reiniciar_lista(client, permitidos)
                if all(r["ativo"] for r in resultados):
                    _LAB_ATIVO["lab_id"] = lab_id
                    _LAB_ATIVO["titulo"] = titulo
                    _LAB_ATIVO["containers"] = permitidos

            return {
                "acao": acao,
                "lab_ativo_id": _LAB_ATIVO["lab_id"],
                "lab_ativo_titulo": _LAB_ATIVO["titulo"],
                "todos_ativos": _LAB_ATIVO["lab_id"] == lab_id and all(r["ativo"] for r in resultados),
                "containers": resultados,
            }
        finally:
            client.close()
