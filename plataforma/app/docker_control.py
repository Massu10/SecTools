"""
docker_control.py — Controle seguro (por allowlist) de containers dos labs via Docker SDK,
garantindo que apenas 1 laboratório fique em execução por vez e que tudo seja iniciado,
trocado e encerrado pelo botão da plataforma (sem comandos manuais).
"""

from __future__ import annotations

import shlex
import threading
from typing import Any

try:
    import docker
    from docker.errors import ImageNotFound, NotFound
except ImportError:  # pragma: no cover
    docker = None
    NotFound = Exception
    ImageNotFound = Exception

# Allowlist estrita e especificação de fallback para criação automática se o container faltar
CONTAINER_SPECS: dict[str, dict[str, Any]] = {
    "amanhecer-lab01-alvo": {
        "images": ["amanhecer-lab-alvo:latest", "plataforma-alvo-rede:latest"],
        "hostname": "alvo-rede",
        "ip": "172.29.0.20",
        "ports": {
            "2121/tcp": ("127.0.0.1", 2121),
            "8080/tcp": ("127.0.0.1", 8080),
            "9001/tcp": ("127.0.0.1", 9001),
            "9002/tcp": ("127.0.0.1", 9002),
            "4444/tcp": ("127.0.0.1", 4444),
            "9090/udp": ("127.0.0.1", 9090),
        },
        "command": None,
        "tty": False,
        "stdin_open": False,
    },
    "amanhecer-web-labs": {
        "images": ["amanhecer-web-labs:latest", "plataforma-web-labs:latest"],
        "hostname": "web-labs",
        "ip": "172.29.0.30",
        "ports": {
            "8085/tcp": ("127.0.0.1", 8085),
        },
        "command": None,
        "tty": False,
        "stdin_open": False,
    },
    "amanhecer-lab01-atacante": {
        "images": ["amanhecer-lab-atacante:latest", "plataforma-atacante:latest"],
        "hostname": "atacante",
        "ip": "172.29.0.10",
        "ports": {},
        "command": ["sleep", "infinity"],
        "tty": True,
        "stdin_open": True,
    },
}

CONTAINERS_PERMITIDOS = set(CONTAINER_SPECS.keys())

_LOCK = threading.Lock()
_LAB_ATIVO: dict[str, Any] = {
    "lab_id": None,
    "titulo": None,
    "containers": [],
}


def _obter_cliente():
    if docker is None:
        raise RuntimeError("Biblioteca Python 'docker' não instalada.")
    return docker.from_env(timeout=15)


def _filtrar_permitidos(nomes: list[str]) -> list[str]:
    return [n for n in nomes if n in CONTAINERS_PERMITIDOS]


def _descobrir_rede_plataforma(client) -> str | None:
    """Descobre dinamicamente o nome da rede Docker usada pelo container amanhecer-plataforma."""
    try:
        plat = client.containers.get("amanhecer-plataforma")
        redes = plat.attrs.get("NetworkSettings", {}).get("Networks", {}) or {}
        for nome_rede in redes.keys():
            if "amanhecer" in nome_rede:
                return nome_rede
        if redes:
            return next(iter(redes.keys()))
    except Exception:
        pass
    try:
        for net in client.networks.list():
            if "amanhecer" in (net.name or ""):
                return net.name
    except Exception:
        pass
    return None


def _obter_ou_criar_container(client, nome: str):
    """Retorna o container existente ou cria automaticamente a partir da imagem compilada."""
    try:
        return client.containers.get(nome)
    except NotFound:
        pass

    spec = CONTAINER_SPECS.get(nome)
    if not spec:
        raise NotFound(f"Container {nome} fora da allowlist.")

    imagem_encontrada = None
    for tag in spec["images"]:
        try:
            client.images.get(tag)
            imagem_encontrada = tag
            break
        except ImageNotFound:
            continue

    if not imagem_encontrada:
        raise RuntimeError(
            f"Imagem Docker do container '{nome}' não encontrada. "
            "Execute 'docker compose build' na pasta plataforma uma vez para preparar as imagens."
        )

    net_name = _descobrir_rede_plataforma(client)
    kwargs: dict[str, Any] = {
        "image": imagem_encontrada,
        "name": nome,
        "hostname": spec["hostname"],
        "detach": True,
        "tty": spec["tty"],
        "stdin_open": spec["stdin_open"],
    }
    if spec["ports"]:
        kwargs["ports"] = spec["ports"]
    if spec["command"]:
        kwargs["command"] = spec["command"]

    if net_name:
        endpoint = client.api.create_endpoint_config(
            ipv4_address=spec["ip"],
            aliases=[spec["hostname"]],
        )
        kwargs["networking_config"] = {net_name: endpoint}
        kwargs["network"] = net_name

    return client.containers.create(**kwargs)


def obter_lab_ativo() -> dict[str, Any]:
    with _LOCK:
        return {
            "lab_id": _LAB_ATIVO["lab_id"],
            "titulo": _LAB_ATIVO["titulo"],
            "containers": list(_LAB_ATIVO["containers"]),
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
            resultados.append({"nome": nome, "status": "standby", "ativo": False})
    return resultados


def _iniciar_lista(client, nomes: list[str]) -> list[dict[str, Any]]:
    resultados = []
    for nome in _filtrar_permitidos(nomes):
        c = _obter_ou_criar_container(client, nome)
        if c.status != "running":
            c.start()
        c.reload()
        resultados.append({"nome": nome, "status": c.status, "ativo": c.status == "running"})
    return resultados


def _reiniciar_lista(client, nomes: list[str]) -> list[dict[str, Any]]:
    resultados = []
    for nome in _filtrar_permitidos(nomes):
        c = _obter_ou_criar_container(client, nome)
        if c.status == "running":
            c.restart(timeout=3)
        else:
            c.start()
        c.reload()
        resultados.append({"nome": nome, "status": c.status, "ativo": c.status == "running"})
    return resultados


def parar_todos_labs_standby() -> list[dict[str, Any]]:
    """Coloca todos os containers de labs em standby (parados) aguardando o botão Iniciar Lab."""
    with _LOCK:
        _LAB_ATIVO["lab_id"] = None
        _LAB_ATIVO["titulo"] = None
        _LAB_ATIVO["containers"] = []
        try:
            client = _obter_cliente()
            try:
                return _parar_lista(client, list(CONTAINERS_PERMITIDOS))
            finally:
                client.close()
        except Exception:
            return []


def listar_status_todos_containers() -> list[dict[str, Any]]:
    """Retorna o status atual dos 3 containers gerenciáveis de labs."""
    nomes_ordenados = [
        "amanhecer-lab01-alvo",
        "amanhecer-web-labs",
        "amanhecer-lab01-atacante",
    ]
    try:
        client = _obter_cliente()
        itens = []
        try:
            for nome in nomes_ordenados:
                try:
                    c = client.containers.get(nome)
                    c.reload()
                    itens.append(
                        {
                            "nome": nome,
                            "status": "online" if c.status == "running" else "standby",
                            "raw_status": c.status,
                            "ativo": c.status == "running",
                        }
                    )
                except NotFound:
                    itens.append(
                        {
                            "nome": nome,
                            "status": "standby",
                            "raw_status": "nao_criado",
                            "ativo": False,
                        }
                    )
        finally:
            client.close()
        return itens
    except Exception:
        return [
            {"nome": n, "status": "indisponivel", "raw_status": "erro", "ativo": False}
            for n in nomes_ordenados
        ]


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
        try:
            for nome in permitidos:
                try:
                    c = client.containers.get(nome)
                    c.reload()
                    itens.append(
                        {
                            "nome": nome,
                            "status": "online" if c.status == "running" else "standby",
                            "ativo": c.status == "running",
                        }
                    )
                except NotFound:
                    itens.append({"nome": nome, "status": "standby", "ativo": False})
        finally:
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

        if acao == "iniciar" and atual_id and atual_id != lab_id and not forcar_troca:
            raise OutroLabAtivoError(atual_id, atual_titulo or atual_id)

        client = _obter_cliente()
        try:
            if acao == "iniciar":
                # Garante que nenhum container de outro lab fique rodando em paralelo
                outros = [n for n in CONTAINERS_PERMITIDOS if n not in permitidos]
                if outros:
                    _parar_lista(client, outros)
                resultados = _iniciar_lista(client, permitidos)
                if not all(r["ativo"] for r in resultados):
                    falhos = [r["nome"] for r in resultados if not r["ativo"]]
                    raise RuntimeError(f"Não foi possível iniciar os containers: {', '.join(falhos)}")
                _LAB_ATIVO["lab_id"] = lab_id
                _LAB_ATIVO["titulo"] = titulo
                _LAB_ATIVO["containers"] = permitidos
            elif acao == "parar":
                resultados = _parar_lista(client, list(CONTAINERS_PERMITIDOS))
                _LAB_ATIVO["lab_id"] = None
                _LAB_ATIVO["titulo"] = None
                _LAB_ATIVO["containers"] = []
            else:  # reiniciar
                if atual_id and atual_id != lab_id:
                    raise OutroLabAtivoError(atual_id, atual_titulo or atual_id)
                outros = [n for n in CONTAINERS_PERMITIDOS if n not in permitidos]
                if outros:
                    _parar_lista(client, outros)
                resultados = _reiniciar_lista(client, permitidos)
                if not all(r["ativo"] for r in resultados):
                    falhos = [r["nome"] for r in resultados if not r["ativo"]]
                    raise RuntimeError(f"Não foi possível reiniciar os containers: {', '.join(falhos)}")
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


def executar_comando_atacante(
    lab_id: str,
    comando: str,
    cwd: str = "/tmp/lab",
    timeout_sec: int = 15,
) -> dict[str, Any]:
    """Executa um comando shell isolado dentro de amanhecer-lab01-atacante apenas quando o lab está Online."""
    cmd_clean = (comando or "").strip()
    if not cmd_clean:
        raise ValueError("Digite um comando para executar.")

    ativo = obter_lab_ativo()
    if ativo.get("lab_id") != lab_id:
        raise RuntimeError("Inicie este laboratório primeiro pelo botão 'Iniciar Lab' para usar o Terminal Web.")

    safe_cwd = (cwd or "/tmp/lab").strip() or "/tmp/lab"
    if not safe_cwd.startswith("/"):
        safe_cwd = "/tmp/lab"

    marker = "__AMANHECER_CWD_9F3A__"
    script = (
        "export ALVO=alvo-rede WEB_ALVO=http://web-labs:8085 WL=/labs/comum/wordlist-lab.txt; "
        "mkdir -p /tmp/lab; "
        f"cd {shlex.quote(safe_cwd)} 2>/dev/null || cd /tmp/lab; "
        f"{cmd_clean}\n"
        "__ec=$?\n"
        f"printf '\\n{marker}%s\\n' \"$PWD\"\n"
        "exit $__ec\n"
    )

    client = _obter_cliente()
    try:
        try:
            container = client.containers.get("amanhecer-lab01-atacante")
            container.reload()
        except NotFound:
            raise RuntimeError("Container atacante não está ativo. Clique em 'Iniciar Lab'.")

        if container.status != "running":
            raise RuntimeError("Container atacante está em standby. Clique em 'Iniciar Lab'.")

        exec_res = container.exec_run(
            cmd=["timeout", "-k", "2", str(timeout_sec), "bash", "-c", script],
            demux=True,
        )
        exit_code = int(exec_res.exit_code or 0)
        out_raw, err_raw = exec_res.output if isinstance(exec_res.output, tuple) else (exec_res.output, b"")
        stdout = (out_raw or b"").decode("utf-8", errors="replace")
        stderr = (err_raw or b"").decode("utf-8", errors="replace")

        novo_cwd = safe_cwd
        if marker in stdout:
            partes = stdout.rsplit(marker, 1)
            stdout = partes[0].rstrip("\r\n")
            cand = partes[1].strip().splitlines()[0].strip() if partes[1].strip() else safe_cwd
            if cand.startswith("/"):
                novo_cwd = cand

        if exit_code == 124:
            aviso = f"[timeout {timeout_sec}s] Comando interrompido automaticamente (use -w 2 no nc ou -c 3 no ping)."
            stderr = f"{stderr}\n{aviso}".strip() if stderr else aviso

        max_chars = 24000
        truncado = False
        if len(stdout) > max_chars:
            stdout = stdout[:max_chars] + "\n... [saída truncada em 24 KB]"
            truncado = True
        if len(stderr) > max_chars:
            stderr = stderr[:max_chars] + "\n... [stderr truncado em 24 KB]"
            truncado = True

        return {
            "ok": exit_code == 0,
            "exit_code": exit_code,
            "stdout": stdout,
            "stderr": stderr,
            "cwd": novo_cwd,
            "truncado": truncado,
        }
    finally:
        client.close()
