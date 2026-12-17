"""
docker_control.py — Controle seguro (por allowlist) de containers dos labs via Docker SDK.

Permite apenas iniciar, parar, reiniciar e consultar o estado dos containers
explicitamente registrados no catálogo da plataforma, sem executar comandos arbitrários.
"""

from __future__ import annotations

from typing import Any

try:
    import docker
    from docker.errors import DockerException, NotFound
except ImportError:  # pragma: no cover
    docker = None
    DockerException = Exception
    NotFound = Exception

# Allowlist estrita de containers que a plataforma pode gerenciar
CONTAINERS_PERMITIDOS = {
    "amanhecer-lab01-alvo",
    "amanhecer-lab01-atacante",
}


def _obter_cliente():
    if docker is None:
        raise RuntimeError("Biblioteca Python 'docker' não instalada.")
    return docker.from_env(timeout=10)


def _filtrar_permitidos(nomes: list[str]) -> list[str]:
    return [n for n in nomes if n in CONTAINERS_PERMITIDOS]


def status_containers(nomes: list[str]) -> dict[str, Any]:
    permitidos = _filtrar_permitidos(nomes)
    if not permitidos:
        return {"disponivel": False, "detalhe": "Nenhum container configurado para este lab.", "containers": []}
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
        return {
            "disponivel": True,
            "todos_ativos": all(i["ativo"] for i in itens),
            "algum_ativo": any(i["ativo"] for i in itens),
            "containers": itens,
        }
    except Exception as exc:
        return {
            "disponivel": False,
            "todos_ativos": False,
            "algum_ativo": False,
            "detalhe": f"Docker socket indisponível: {exc}",
            "containers": [{"nome": n, "status": "desconhecido", "ativo": False} for n in permitidos],
        }


def controlar_containers(nomes: list[str], acao: str) -> dict[str, Any]:
    if acao not in ("iniciar", "parar", "reiniciar"):
        raise ValueError("Ação inválida. Use: iniciar, parar ou reiniciar.")

    permitidos = _filtrar_permitidos(nomes)
    if not permitidos:
        raise ValueError("Este laboratório não possui containers gerenciáveis configurados.")

    client = _obter_cliente()
    try:
        resultados = []
        for nome in permitidos:
            try:
                c = client.containers.get(nome)
                if acao == "iniciar":
                    if c.status != "running":
                        c.start()
                elif acao == "parar":
                    if c.status == "running":
                        c.stop(timeout=5)
                elif acao == "reiniciar":
                    c.restart(timeout=5)
                c.reload()
                resultados.append({"nome": nome, "status": c.status, "ativo": c.status == "running"})
            except NotFound:
                resultados.append({"nome": nome, "status": "nao_criado", "ativo": False})
        return {
            "acao": acao,
            "todos_ativos": all(r["ativo"] for r in resultados),
            "containers": resultados,
        }
    finally:
        client.close()
