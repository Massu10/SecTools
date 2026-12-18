"""
main.py — Backend FastAPI da plataforma Amanhecer Labs.

Centraliza:
- Autenticação (registro, login, recuperação/redefinição de senha, sessão Bearer)
- Catálogo modular por laboratório (roteiro, controle Docker, dicas/comandos Kali, gabarito e flags SHA-256)
- Usuários, validação de flags e conclusão automática (MongoDB com fallback JSON local)
- Controle 1-clique e verificação de status das portas dos laboratórios no Docker
- Entrega do frontend React compilado (static/)
"""

from __future__ import annotations

import hashlib
import hmac
import os
import socket
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any

from contextlib import asynccontextmanager
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.db import UserRepository
from app.docker_control import (
    CONTAINER_SPECS,
    OutroLabAtivoError,
    controlar_lab_unico,
    listar_status_todos_containers,
    obter_lab_ativo,
    parar_todos_labs_standby,
    resetar_lab_limpo,
    status_containers,
)
from app.labs_catalog import (
    carregar_catalogo,
    gerar_exame_carreira,
    gerar_plano_estudo_adaptativo,
    listar_labs_boss,
    listar_todas_questoes_quiz,
    mapa_flags_todos_labs,
    mapa_trilhas_labs,
    obter_desafio_semanal,
    obter_lab_por_id,
    obter_missao_diaria,
    obter_quiz_lab,
    verificar_acesso_lab,
)
from app.ranking_online import OnlineRankingClient


def _resolver_data_dir() -> Path:
    data_env = os.getenv("SECTOOLS_DATA_DIR")
    if data_env:
        return Path(data_env).resolve()
    local_app = os.getenv("LOCALAPPDATA")
    if local_app:
        return Path(local_app) / "AmanhecerLabs"
    return Path.home() / ".local" / "share" / "amanhecer-labs"


def _resolver_caminhos() -> tuple[Path, Path]:
    data_dir = _resolver_data_dir()
    plataforma_dir = Path(__file__).resolve().parent.parent
    static_dir = plataforma_dir / "static"
    return static_dir, data_dir


STATIC_DIR, DATA_DIR = _resolver_caminhos()
repo_usuarios = UserRepository(data_dir=DATA_DIR)
ranking_online = OnlineRankingClient()

@asynccontextmanager
async def _lifespan(_app: FastAPI):
    # Ao subir a plataforma, garante que todos os labs comecem em standby
    # até o usuário clicar no botão "Iniciar Lab".
    parar_todos_labs_standby()
    yield


app = FastAPI(
    title="Amanhecer Labs — Plataforma Local",
    version="3.0.0",
    description="Plataforma Docker de trilhas de cibersegurança, controle 1-clique de labs, validação de flags e ranking em MongoDB.",
    lifespan=_lifespan,
)

ASSETS_DIR = STATIC_DIR / "assets"
if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")

LAB_TARGET_HOST = os.getenv("LAB_TARGET_HOST", "127.0.0.1")
WEB_LAB_HOST = os.getenv("WEB_LAB_HOST", "127.0.0.1")
INTERACTIVE_LAB_HOST = os.getenv("INTERACTIVE_LAB_HOST", "127.0.0.1")
LINUX_BOX_HOST = os.getenv("LINUX_BOX_HOST", "127.0.0.1")
SIEM_LAB_HOST = os.getenv("SIEM_LAB_HOST", "127.0.0.1")
CLOUD_API_HOST = os.getenv("CLOUD_API_HOST", "127.0.0.1")
HOST_KALI_IP = os.getenv("HOST_KALI_IP", "127.0.0.1")


class SlidingWindowRateLimiter:
    """Rate limiter defensivo em memória por janela deslizante para proteger auth e submissão de flags."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._buckets: dict[str, deque[float]] = {}

    def verificar(self, chave: str, limite: int, janela_segundos: int) -> tuple[bool, int]:
        agora = time.monotonic()
        with self._lock:
            fila = self._buckets.setdefault(chave, deque())
            while fila and (agora - fila[0]) >= janela_segundos:
                fila.popleft()
            if len(fila) >= limite:
                espera = max(1, int(janela_segundos - (agora - fila[0])))
                return False, espera
            fila.append(agora)
            return True, 0

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()


rate_limiter = SlidingWindowRateLimiter()


def _aplicar_rate_limit(request: Request, escopo: str, limite: int, janela: int, extra: str = "") -> None:
    if os.getenv("DISABLE_RATE_LIMIT", "").lower() in ("1", "true", "yes"):
        return
    ip = request.client.host if request.client else "local"
    chave = f"{escopo}:{ip}:{extra}".lower()
    permitido, espera = rate_limiter.verificar(chave, limite, janela)
    if not permitido:
        raise HTTPException(
            status_code=429,
            detail=f"Muitas tentativas em curto intervalo. Aguarde {espera}s e tente novamente.",
            headers={"Retry-After": str(espera)},
        )


def _resolver_host_por_nome(alvo: str | None) -> str:
    if alvo == "web-labs":
        return WEB_LAB_HOST
    if alvo == "app-interativo":
        return INTERACTIVE_LAB_HOST
    if alvo == "linux-box":
        return LINUX_BOX_HOST
    if alvo == "siem-lab":
        return SIEM_LAB_HOST
    if alvo == "cloud-api-lab":
        return CLOUD_API_HOST
    return LAB_TARGET_HOST


def _resolver_host_lab(como_rodar: dict[str, Any]) -> str:
    return _resolver_host_por_nome(como_rodar.get("alvo_host"))


def _extrair_usuario_autenticado(authorization: str | None) -> dict[str, Any] | None:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization[7:].strip()
    return repo_usuarios.obter_por_token(token) if token else None


def _verificar_servicos_lab(portas: list[dict[str, Any]], host: str, lab_ativo: bool) -> list[dict[str, Any]]:
    saida: list[dict[str, Any]] = []
    for item in portas:
        alvo_item = item.get("alvo_host")
        host_item = _resolver_host_por_nome(alvo_item) if alvo_item else host
        porta_num = int(item["porta"])
        entry: dict[str, Any] = {
            "porta": porta_num,
            "nome": item["nome"],
            "ativo": lab_ativo and _checar_porta_local(porta_num, host=host_item),
        }
        if alvo_item:
            entry["alvo_host"] = alvo_item
            entry["destino_kali"] = f"{HOST_KALI_IP}:{porta_num}"
        if item.get("container"):
            entry["container"] = item["container"]
        saida.append(entry)
    return saida


# --- Schemas ---
class RegisterPayload(BaseModel):
    apelido: str = Field(..., min_length=2, max_length=32)
    email: str = Field(..., min_length=5, max_length=120)
    senha: str = Field(..., min_length=6, max_length=128)


class LoginPayload(BaseModel):
    identificador: str = Field(..., min_length=2, max_length=120)
    senha: str = Field(..., min_length=1, max_length=128)


class ForgotPasswordPayload(BaseModel):
    identificador: str = Field(..., min_length=2, max_length=120)


class ResetPasswordPayload(BaseModel):
    identificador: str = Field(..., min_length=2, max_length=120)
    codigo: str = Field(..., min_length=6, max_length=6)
    nova_senha: str = Field(..., min_length=6, max_length=128)


class UsuarioPayload(BaseModel):
    apelido: str = Field(..., min_length=2, max_length=32)
    email: str = Field(default="", max_length=120)
    nivel: str = Field(default="Iniciante", max_length=24)
    senha: str | None = Field(default=None, max_length=128)


class ControleLabPayload(BaseModel):
    acao: str = Field(..., pattern="^(iniciar|parar|reiniciar)$")
    forcar_troca: bool = False


class SubmeterFlagPayload(BaseModel):
    lab_id: str = Field(..., min_length=2, max_length=64)
    flag_id: str = Field(..., min_length=2, max_length=64)
    valor: str = Field(..., min_length=1, max_length=256)
    tempo_segundos: int | None = Field(default=None, ge=0, le=86400)


class RegistrarAjudaPayload(BaseModel):
    lab_id: str = Field(..., min_length=2, max_length=64)
    tipo: str = Field(..., pattern="^(dica|gabarito)$")
    indice: int | None = Field(default=None, ge=0, le=50)


class PreferenciasPayload(BaseModel):
    titulo_equipado: str | None = Field(default=None, max_length=48)
    modo_livre: bool | None = None
    som_ativo: bool | None = None
    modo_leitura_limpa: bool | None = None
    ultimo_lab_id: str | None = Field(default=None, max_length=80)


class WriteupPayload(BaseModel):
    conteudo: str = Field(default="", max_length=16000)


class ResponderQuizPayload(BaseModel):
    lab_id: str = Field(..., min_length=2, max_length=64)
    quiz_id: str = Field(..., min_length=2, max_length=64)
    opcao_indice: int = Field(..., ge=0, le=10)


class RestaurarBackupPayload(BaseModel):
    progresso: dict[str, Any]


class IniciarExamePayload(BaseModel):
    carreira_id: str = Field(..., min_length=2, max_length=64)
    qtd_questoes: int = Field(default=12, ge=5, le=20)


class SubmeterExamePayload(BaseModel):
    respostas: dict[str, int] = Field(default_factory=dict)


class RevisarFlashcardPayload(BaseModel):
    card_id: str = Field(..., min_length=3, max_length=160)
    qualidade: int = Field(..., ge=0, le=5)


_EXAMES_LOCK = threading.Lock()
_EXAMES_ATIVOS: dict[str, dict[str, Any]] = {}


def _checar_porta_local(porta: int, host: str = "127.0.0.1", timeout: float = 0.25) -> bool:
    try:
        with socket.create_connection((host, porta), timeout=timeout):
            return True
    except OSError:
        return False


# --- Rotas de Autenticação ---
@app.post("/api/auth/register", status_code=201)
def api_register(payload: RegisterPayload, request: Request) -> dict[str, Any]:
    _aplicar_rate_limit(request, "auth_register", limite=8, janela=60)
    try:
        res = repo_usuarios.criar(
            apelido=payload.apelido,
            nivel="Iniciante",
            email=payload.email,
            senha=payload.senha,
        )
        return res
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/auth/login")
def api_login(payload: LoginPayload, request: Request) -> dict[str, Any]:
    _aplicar_rate_limit(request, "auth_login", limite=10, janela=60, extra=payload.identificador.strip())
    res = repo_usuarios.autenticar(payload.identificador, payload.senha)
    if not res:
        raise HTTPException(status_code=401, detail="E-mail/nickname ou senha inválidos.")
    return res


@app.get("/api/auth/me")
def api_me(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    usuario = _extrair_usuario_autenticado(authorization)
    if not usuario:
        raise HTTPException(status_code=401, detail="Sessão inválida ou expirada.")
    token = authorization[7:].strip() if authorization else ""
    sessao = repo_usuarios.obter_info_sessao(token) if token else None
    return {"usuario": usuario, "sessao": sessao}


@app.post("/api/auth/logout")
def api_logout(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    if not authorization or not authorization.lower().startswith("bearer "):
        return {"ok": True, "revogada": False}
    token = authorization[7:].strip()
    revogada = repo_usuarios.revogar_sessao(token) if token else False
    return {"ok": True, "revogada": revogada}


@app.post("/api/auth/logout-all")
def api_logout_all(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    usuario = _extrair_usuario_autenticado(authorization)
    if not usuario:
        raise HTTPException(status_code=401, detail="Sessão inválida ou expirada.")
    total = repo_usuarios.revogar_todas_sessoes(usuario["id"])
    return {"ok": True, "sessoes_revogadas": total}


@app.post("/api/auth/forgot-password")
def api_forgot_password(payload: ForgotPasswordPayload, request: Request) -> dict[str, Any]:
    _aplicar_rate_limit(request, "auth_forgot", limite=6, janela=60, extra=payload.identificador.strip())
    info = repo_usuarios.gerar_codigo_recuperacao(payload.identificador)
    if not info:
        raise HTTPException(status_code=404, detail="Nenhuma conta encontrada com esse e-mail ou nickname.")
    return {
        "mensagem": "Código de recuperação gerado (modo laboratório local, válido por 15 minutos).",
        "codigo_local": info["codigo"],
        "expira_em": info["expira_em"],
    }


@app.post("/api/auth/reset-password")
def api_reset_password(payload: ResetPasswordPayload, request: Request) -> dict[str, Any]:
    _aplicar_rate_limit(request, "auth_reset", limite=6, janela=60, extra=payload.identificador.strip())
    ok = repo_usuarios.redefinir_senha(payload.identificador, payload.codigo, payload.nova_senha)
    if not ok:
        raise HTTPException(status_code=400, detail="Código inválido, expirado ou conta não encontrada.")
    return {"mensagem": "Senha redefinida com sucesso! Você já pode entrar com a nova senha."}


# --- Catálogo, Status e Analisador ---
@app.get("/api/catalogo")
def api_catalogo() -> dict[str, Any]:
    return carregar_catalogo()


@app.get("/api/status")
def api_status() -> dict[str, Any]:
    lab_ativo = obter_lab_ativo()
    containers_labs = listar_status_todos_containers()
    lab_obj = obter_lab_por_id(lab_ativo["lab_id"]) if lab_ativo.get("lab_id") else None

    if lab_obj:
        como_rodar = lab_obj.get("como_rodar", {})
        host_atual = _resolver_host_lab(como_rodar)
        servicos = _verificar_servicos_lab(como_rodar.get("portas", []), host_atual, True)
    else:
        host_atual = LAB_TARGET_HOST
        servicos = []

    return {
        "host": host_atual,
        "host_kali": HOST_KALI_IP,
        "modo_execucao": "docker" if os.path.exists("/.dockerenv") else "local",
        "lab_ativo": lab_ativo,
        "containers_labs": containers_labs,
        "servicos": servicos,
        "banco": repo_usuarios.status(),
    }


@app.get("/api/diagnostico-rede")
def api_diagnostico_rede() -> dict[str, Any]:
    """Diagnóstico 1-clique Kali <-> Host: sonda containers, portas dos alvos e gera comandos prontos."""
    containers_st = listar_status_todos_containers()
    mapa_st = {c["nome"]: c for c in containers_st}
    host_por_container = {
        "amanhecer-lab01-alvo": LAB_TARGET_HOST,
        "amanhecer-web-labs": WEB_LAB_HOST,
        "amanhecer-app-interativo": INTERACTIVE_LAB_HOST,
        "amanhecer-linux-box": LINUX_BOX_HOST,
        "amanhecer-siem-lab": SIEM_LAB_HOST,
        "amanhecer-cloud-api-lab": CLOUD_API_HOST,
    }
    alvos_diag: list[dict[str, Any]] = []
    for nome, spec in CONTAINER_SPECS.items():
        st = mapa_st.get(nome, {"status": "standby", "ativo": False})
        host_probe = host_por_container.get(nome, "127.0.0.1")
        portas_diag = []
        for proto_porta, bind in (spec.get("ports") or {}).items():
            if "/udp" in proto_porta:
                continue
            porta_num = int(bind[1]) if isinstance(bind, tuple) else int(proto_porta.split("/")[0])
            acessivel = bool(st.get("ativo")) and _checar_porta_local(porta_num, host=host_probe, timeout=0.2)
            portas_diag.append({"porta": porta_num, "protocolo": "tcp", "acessivel": acessivel})
        alvos_diag.append(
            {
                "container": nome,
                "hostname": spec.get("hostname", nome),
                "ip_interno": spec.get("ip", ""),
                "ativo": bool(st.get("ativo")),
                "status": st.get("status", "standby"),
                "portas": portas_diag,
            }
        )

    comando_kali = (
        f"export ALVO={HOST_KALI_IP}\n"
        "echo \"Testando conectividade com $ALVO...\"\n"
        "for p in 8080 8085 8086 8087 8089 2222; do "
        "nc -zv -w 1 \"$ALVO\" \"$p\" 2>&1 | sed 's/^/  /'; "
        "done"
    )
    checklist = [
        "1. Inicie um laboratório clicando em 'Iniciar Lab' (apenas 1 alvo fica ativo por vez para economizar RAM).",
        f"2. No Kali Linux, confirme se a interface Host-Only / Bridge alcança o IP {HOST_KALI_IP} com: ping -c 2 {HOST_KALI_IP}",
        "3. Se o ping falhar, verifique se o adaptador VirtualBox Host-Only está ativo no Windows e na VM Kali.",
        "4. Libere as portas locais no Firewall do Windows apenas na rede privada/Host-Only (8080, 8085, 8086, 8087, 8089, 2222).",
    ]
    return {
        "host_kali": HOST_KALI_IP,
        "modo_execucao": "docker" if os.path.exists("/.dockerenv") else "local",
        "lab_ativo": obter_lab_ativo(),
        "alvos": alvos_diag,
        "comando_kali": comando_kali,
        "checklist": checklist,
    }


@app.post("/api/labs/parar-ativo")
def api_parar_lab_ativo() -> dict[str, Any]:
    """Encerra imediatamente qualquer laboratório em execução e coloca todos os containers em standby."""
    containers = parar_todos_labs_standby()
    return {
        "ok": True,
        "lab_ativo": obter_lab_ativo(),
        "containers": containers,
    }


# --- Usuários, Ranking (Local / Google Sheets Online) & Flags ---
@app.get("/api/usuarios")
def api_listar_usuarios(forcar: bool = False) -> dict[str, Any]:
    online = ranking_online.buscar_ranking(forcar=forcar)
    if online is not None:
        return {
            "banco": repo_usuarios.status(),
            "ranking_online": ranking_online.status(),
            "fonte": "google_sheets",
            "usuarios": online,
        }
    return {
        "banco": repo_usuarios.status(),
        "ranking_online": ranking_online.status(),
        "fonte": "local",
        "usuarios": repo_usuarios.listar_ranking(),
    }


@app.post("/api/ranking/sincronizar")
def api_sincronizar_ranking() -> dict[str, Any]:
    """Força um GET atualizado diretamente na planilha online do Google Sheets (sem enviar POST)."""
    online = ranking_online.buscar_ranking(forcar=True)
    return {
        "ranking_online": ranking_online.status(),
        "fonte": "google_sheets" if online is not None else "local",
        "usuarios": online if online is not None else repo_usuarios.listar_ranking(),
    }


@app.post("/api/usuarios", status_code=201)
def api_criar_usuario(payload: UsuarioPayload) -> dict[str, Any]:
    try:
        res = repo_usuarios.criar(
            apelido=payload.apelido,
            nivel=payload.nivel,
            email=payload.email,
            senha=payload.senha or None,
        )
        return {"usuario": res["usuario"]}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.put("/api/usuarios/{user_id}")
def api_atualizar_usuario(user_id: str, payload: UsuarioPayload) -> dict[str, Any]:
    usuario = repo_usuarios.atualizar(user_id, payload.apelido, payload.nivel, payload.email)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return {"usuario": usuario}


@app.delete("/api/usuarios/{user_id}")
def api_excluir_usuario(user_id: str) -> dict[str, Any]:
    ok = repo_usuarios.excluir(user_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return {"removido": True, "id": user_id}


@app.get("/api/labs/{lab_id}/status")
def api_status_lab(lab_id: str) -> dict[str, Any]:
    lab = obter_lab_por_id(lab_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Laboratório não encontrado")
    como_rodar = lab.get("como_rodar", {})
    portas = como_rodar.get("portas", [])
    containers = como_rodar.get("containers", [])
    host_alvo = _resolver_host_lab(como_rodar)
    docker_st = status_containers(containers, lab_id=lab_id)
    servicos = _verificar_servicos_lab(portas, host_alvo, bool(docker_st.get("este_lab_ativo", False)))
    return {
        "lab_id": lab_id,
        "host": host_alvo,
        "host_kali": HOST_KALI_IP,
        "multi_container": len(containers) > 1,
        "modo_execucao": "docker" if os.path.exists("/.dockerenv") else "local",
        "docker": docker_st,
        "servicos": servicos,
    }


@app.post("/api/labs/{lab_id}/controle")
def api_controlar_lab(
    lab_id: str,
    payload: ControleLabPayload,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    lab = obter_lab_por_id(lab_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Laboratório não encontrado")
    if payload.acao in ("iniciar", "reiniciar"):
        usuario = _extrair_usuario_autenticado(authorization)
        labs_ok = usuario.get("labs_concluidos", []) if usuario else []
        modo_livre = bool(usuario.get("modo_livre")) if usuario else False
        permitido, motivo = verificar_acesso_lab(lab_id, labs_ok, modo_livre=modo_livre)
        if not permitido:
            raise HTTPException(status_code=403, detail=motivo)
    como_rodar = lab.get("como_rodar", {})
    containers = como_rodar.get("containers", [])
    host_alvo = _resolver_host_lab(como_rodar)
    try:
        resultado = controlar_lab_unico(
            lab_id=lab_id,
            titulo=lab.get("titulo", lab_id),
            nomes=containers,
            acao=payload.acao,
            forcar_troca=payload.forcar_troca,
        )
    except OutroLabAtivoError as exc:
        raise HTTPException(
            status_code=409,
            detail={
                "mensagem": str(exc),
                "lab_ativo_id": exc.lab_ativo_id,
                "lab_ativo_titulo": exc.lab_ativo_titulo,
            },
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Não foi possível controlar o Docker: {exc}")

    if payload.acao in ("iniciar", "reiniciar"):
        time.sleep(1.3 if len(containers) > 1 else 0.9)

    docker_st = status_containers(containers, lab_id=lab_id)
    servicos = _verificar_servicos_lab(
        como_rodar.get("portas", []),
        host_alvo,
        bool(docker_st.get("este_lab_ativo", False)),
    )
    return {
        "lab_id": lab_id,
        "acao": payload.acao,
        "host": host_alvo,
        "host_kali": HOST_KALI_IP,
        "multi_container": len(containers) > 1,
        "docker": docker_st,
        "servicos": servicos,
        "resultado": resultado,
    }


@app.post("/api/labs/{lab_id}/resetar")
def api_resetar_lab(
    lab_id: str,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    """Recria o container alvo a partir da imagem limpa (estado inicial garantido em 1 clique)."""
    lab = obter_lab_por_id(lab_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Laboratório não encontrado")
    usuario = _extrair_usuario_autenticado(authorization)
    labs_ok = usuario.get("labs_concluidos", []) if usuario else []
    modo_livre = bool(usuario.get("modo_livre")) if usuario else False
    permitido, motivo = verificar_acesso_lab(lab_id, labs_ok, modo_livre=modo_livre)
    if not permitido:
        raise HTTPException(status_code=403, detail=motivo)

    como_rodar = lab.get("como_rodar", {})
    containers = como_rodar.get("containers", [])
    host_alvo = _resolver_host_lab(como_rodar)
    try:
        resultado = resetar_lab_limpo(lab_id=lab_id, titulo=lab.get("titulo", lab_id), nomes=containers)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Não foi possível resetar o container alvo: {exc}")

    time.sleep(1.3 if len(containers) > 1 else 0.9)
    docker_st = status_containers(containers, lab_id=lab_id)
    servicos = _verificar_servicos_lab(
        como_rodar.get("portas", []),
        host_alvo,
        bool(docker_st.get("este_lab_ativo", False)),
    )
    return {
        "lab_id": lab_id,
        "acao": "resetar",
        "host": host_alvo,
        "host_kali": HOST_KALI_IP,
        "multi_container": len(containers) > 1,
        "docker": docker_st,
        "servicos": servicos,
        "resultado": resultado,
    }


@app.post("/api/usuarios/{user_id}/registrar-ajuda")
def api_registrar_ajuda(
    user_id: str,
    payload: RegistrarAjudaPayload,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    usuario = repo_usuarios.registrar_ajuda(user_id, payload.lab_id, payload.tipo, payload.indice)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return {"ok": True, "usuario": usuario}


@app.post("/api/usuarios/{user_id}/submeter-flag")
def api_submeter_flag(
    user_id: str,
    payload: SubmeterFlagPayload,
    request: Request,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    _aplicar_rate_limit(request, "submit_flag", limite=25, janela=60, extra=user_id)
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Não é permitido submeter flags em nome de outro usuário.")
    usuario_atual = repo_usuarios.obter(user_id)
    if not usuario_atual:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    permitido, motivo = verificar_acesso_lab(
        payload.lab_id,
        usuario_atual.get("labs_concluidos", []),
        modo_livre=bool(usuario_atual.get("modo_livre")),
    )
    if not permitido:
        raise HTTPException(status_code=403, detail=motivo)

    mapa_flags = mapa_flags_todos_labs()
    defs_lab = mapa_flags.get(payload.lab_id)
    if defs_lab is None:
        raise HTTPException(status_code=404, detail="Laboratório não encontrado no catálogo")

    flag_def = next((f for f in defs_lab if f["id"] == payload.flag_id), None)
    if not flag_def:
        raise HTTPException(status_code=404, detail="Flag não configurada para este laboratório")

    enviada_hash = hashlib.sha256(payload.valor.strip().encode("utf-8")).hexdigest()
    esperada_hash = str(flag_def["sha256"]).strip().lower()

    if not hmac.compare_digest(enviada_hash, esperada_hash):
        usuario_pos_erro = repo_usuarios.resetar_combo(user_id)
        return {
            "correta": False,
            "ja_capturada": False,
            "lab_concluido": False,
            "pontos_ganhos": 0,
            "combo_atual": 0,
            "usuario": usuario_pos_erro or usuario_atual,
            "mensagem": "Flag incorreta. Confira o formato exato e tente novamente (combo resetado).",
        }

    missao = obter_missao_diaria()
    semanal = obter_desafio_semanal()
    boss_ids = {b["id"] for b in listar_labs_boss()}
    res = repo_usuarios.registrar_flag(
        user_id,
        payload.lab_id,
        payload.flag_id,
        mapa_flags,
        mapa_trilhas=mapa_trilhas_labs(),
        tempo_segundos=payload.tempo_segundos,
        missao_diaria_lab_id=missao["lab_id"] if missao else None,
        desafio_semanal=semanal,
        is_boss_lab=payload.lab_id in boss_ids,
    )
    if not res:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    # Lança na planilha online SOMENTE ao finalizar um CTF/lab completo
    post_planilha = False
    if ranking_online.habilitado and res.get("acabou_de_concluir") and res.get("usuario"):
        ranking_online.enviar_progresso(res["usuario"], assincrono=True)
        post_planilha = True

    pontos_flag = int(res.get("pontos_flag", 0))
    bonus = int(res.get("bonus_sem_spoiler", 0))
    bonus_diario = int(res.get("bonus_missao_diaria", 0))
    bonus_combo = int(res.get("bonus_combo", 0))
    bonus_semanal = int(res.get("bonus_semanal", 0))
    bonus_fb = int(res.get("bonus_first_blood", 0))
    pontos_totais_ganhos = (
        0
        if res["ja_capturada"]
        else (pontos_flag + bonus + bonus_diario + bonus_combo + bonus_semanal + bonus_fb)
    )
    if res["ja_capturada"]:
        msg = "Flag válida! Você já havia capturado esta flag anteriormente."
    elif res["acabou_de_concluir"]:
        extras = []
        if bonus > 0:
            label_b = "Bônus Sem Spoiler (+20%)" if res.get("sem_spoiler") else "Bônus 1 Dica (+10%)"
            extras.append(f"+{bonus} pts ({label_b})")
        if bonus_combo > 0:
            extras.append(f"+{bonus_combo} pts (Combo {res.get('combo_atual')}x)")
        if bonus_fb > 0:
            extras.append(f"+{bonus_fb} pts (FIRST BLOOD!)")
        if bonus_diario > 0:
            extras.append(f"+{bonus_diario} pts (Missão do Dia 2×!)")
        if bonus_semanal > 0:
            extras.append(f"+{bonus_semanal} pts (Desafio Semanal!)")
        extra_str = f" {' · '.join(extras)}" if extras else ""
        msg = (
            f"Flag correta (+{pontos_flag} pts{extra_str})! Lab concluído — pontuação enviada para o ranking online!"
            if post_planilha
            else f"Flag correta (+{pontos_flag} pts{extra_str})! Todas as flags capturadas — laboratório concluído!"
        )
    else:
        combo_txt = f" · COMBO {res.get('combo_atual')}x (+{bonus_combo} pts)!" if bonus_combo > 0 else ""
        msg = f"Flag correta! +{pontos_flag} pontos adicionados ao seu perfil.{combo_txt}"

    return {
        "correta": True,
        "ja_capturada": res["ja_capturada"],
        "lab_concluido": res["lab_concluido"],
        "acabou_de_concluir": res.get("acabou_de_concluir", False),
        "enviado_ranking_online": post_planilha,
        "pontos_ganhos": pontos_totais_ganhos,
        "bonus_sem_spoiler": bonus,
        "bonus_missao_diaria": bonus_diario,
        "bonus_combo": bonus_combo,
        "bonus_semanal": bonus_semanal,
        "bonus_first_blood": bonus_fb,
        "first_blood": res.get("first_blood", False),
        "combo_atual": res.get("combo_atual", 0),
        "debriefing": res.get("debriefing"),
        "sem_spoiler": res.get("sem_spoiler", False),
        "mensagem": msg,
        "usuario": res["usuario"],
    }


@app.put("/api/usuarios/{user_id}/preferencias")
def api_atualizar_preferencias(
    user_id: str,
    payload: PreferenciasPayload,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    usuario = repo_usuarios.atualizar_preferencias(
        user_id,
        titulo_equipado=payload.titulo_equipado,
        modo_livre=payload.modo_livre,
        som_ativo=payload.som_ativo,
        modo_leitura_limpa=payload.modo_leitura_limpa,
        ultimo_lab_id=payload.ultimo_lab_id,
    )
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return {"ok": True, "usuario": usuario}


@app.post("/api/usuarios/{user_id}/favoritos/{lab_id}")
def api_alternar_favorito(
    user_id: str,
    lab_id: str,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    if not obter_lab_por_id(lab_id):
        raise HTTPException(status_code=404, detail="Laboratório não encontrado no catálogo.")
    res = repo_usuarios.alternar_favorito(user_id, lab_id)
    if not res:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return {"ok": True, "favorito": res["favorito"], "usuario": res["usuario"]}


@app.put("/api/usuarios/{user_id}/writeup/{lab_id}")
def api_salvar_writeup(
    user_id: str,
    lab_id: str,
    payload: WriteupPayload,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    usuario = repo_usuarios.salvar_writeup(user_id, lab_id, payload.conteudo)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return {"ok": True, "usuario": usuario}


@app.post("/api/usuarios/{user_id}/responder-quiz")
def api_responder_quiz(
    user_id: str,
    payload: ResponderQuizPayload,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    quizzes = obter_quiz_lab(payload.lab_id)
    questao = next((q for q in quizzes if q["id"] == payload.quiz_id), None)
    if not questao:
        raise HTTPException(status_code=404, detail="Questão de quiz não encontrada para este laboratório.")
    correta = int(questao.get("resposta_correta", -1)) == int(payload.opcao_indice)
    if not correta:
        usuario_srs = repo_usuarios.registrar_erro_quiz(user_id, payload.lab_id, payload.quiz_id)
        return {
            "correta": False,
            "pontos_ganhos": 0,
            "usuario": usuario_srs,
            "explicacao": "Resposta incorreta. Revise o conceito defensivo do roteiro — esta questão foi adicionada à sua fila de Flashcards SRS.",
        }
    res = repo_usuarios.registrar_quiz(
        user_id,
        payload.lab_id,
        payload.quiz_id,
        mapa_flags_todos_labs(),
        mapa_trilhas=mapa_trilhas_labs(),
    )
    if not res:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return {
        "correta": True,
        "ja_respondido": res["ja_respondido"],
        "pontos_ganhos": res["pontos_ganhos"],
        "explicacao": questao.get("explicacao", "Correto! Conceito consolidado."),
        "usuario": res["usuario"],
    }


@app.get("/api/usuarios/{user_id}/backup")
def api_exportar_backup(
    user_id: str,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    backup = repo_usuarios.exportar_backup(user_id)
    if not backup:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return backup


@app.post("/api/usuarios/{user_id}/restaurar-backup")
def api_restaurar_backup(
    user_id: str,
    payload: RestaurarBackupPayload,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    try:
        usuario = repo_usuarios.restaurar_backup(
            user_id,
            payload.progresso,
            mapa_flags_todos_labs(),
            mapa_trilhas=mapa_trilhas_labs(),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return {"ok": True, "mensagem": "Progresso restaurado e recalculado com sucesso!", "usuario": usuario}


@app.get("/api/ranking/speedrun")
def api_ranking_speedrun() -> dict[str, Any]:
    return {"bosses": repo_usuarios.listar_speedrun_bosses(listar_labs_boss())}


# --- Exames de Certificação Cronometrados & Flashcards SRS (Onda B) ---
@app.post("/api/usuarios/{user_id}/exames/iniciar")
def api_iniciar_exame(
    user_id: str,
    payload: IniciarExamePayload,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    if not repo_usuarios.obter(user_id):
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    exame = gerar_exame_carreira(payload.carreira_id, qtd_questoes=payload.qtd_questoes)
    if not exame:
        raise HTTPException(status_code=404, detail="Carreira não encontrada ou sem questões disponíveis.")

    agora = time.time()
    duracao = int(exame["duracao_segundos"])
    with _EXAMES_LOCK:
        # Limpa sessões antigas (> 2h)
        expirados = [eid for eid, sess in _EXAMES_ATIVOS.items() if agora - sess["iniciado_em"] > 7200]
        for eid in expirados:
            _EXAMES_ATIVOS.pop(eid, None)
        _EXAMES_ATIVOS[exame["exam_id"]] = {
            "user_id": user_id,
            "carreira_id": exame["carreira_id"],
            "carreira_titulo": exame["carreira_titulo"],
            "badge": exame["badge"],
            "cor": exame["cor"],
            "nota_minima": exame["nota_minima"],
            "duracao_segundos": duracao,
            "iniciado_em": agora,
            "expira_em": agora + duracao + 30,
            "gabarito_interno": exame["gabarito_interno"],
        }

    return {
        "exam_id": exame["exam_id"],
        "carreira_id": exame["carreira_id"],
        "carreira_titulo": exame["carreira_titulo"],
        "badge": exame["badge"],
        "cor": exame["cor"],
        "duracao_segundos": duracao,
        "nota_minima": exame["nota_minima"],
        "total_questoes": exame["total_questoes"],
        "questoes": exame["questoes"],
    }


@app.post("/api/usuarios/{user_id}/exames/{exam_id}/submeter")
def api_submeter_exame(
    user_id: str,
    exam_id: str,
    payload: SubmeterExamePayload,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")

    with _EXAMES_LOCK:
        sess = _EXAMES_ATIVOS.pop(exam_id, None)
    if not sess or sess["user_id"] != user_id:
        raise HTTPException(status_code=404, detail="Sessão de exame não encontrada ou já encerrada.")

    agora = time.time()
    tempo_gasto = max(1, int(agora - sess["iniciado_em"]))
    tempo_estourado = agora > sess["expira_em"]

    gabarito = sess["gabarito_interno"]
    acertos = 0
    revisao: list[dict[str, Any]] = []
    for q in gabarito:
        cid = q["card_id"]
        escolhida = payload.respostas.get(cid)
        correta_idx = int(q["resposta_correta"])
        acertou = (escolhida is not None) and (int(escolhida) == correta_idx)
        if acertou:
            acertos += 1
        else:
            repo_usuarios.registrar_erro_quiz(user_id, q["lab_id"], q["quiz_id"])
        revisao.append(
            {
                "card_id": cid,
                "lab_titulo": q["lab_titulo"],
                "pergunta": q["pergunta"],
                "escolhida": escolhida,
                "resposta_correta": correta_idx,
                "resposta_texto": q["resposta_texto"],
                "acertou": acertou,
                "explicacao": q["explicacao"],
            }
        )

    total = max(1, len(gabarito))
    nota_pct = round((acertos / total) * 100)
    aprovado = (not tempo_estourado) and (nota_pct >= int(sess["nota_minima"]))

    res = repo_usuarios.registrar_resultado_exame(
        user_id=user_id,
        carreira=sess,
        acertos=acertos,
        total_questoes=total,
        nota_percentual=nota_pct,
        aprovado=aprovado,
        tempo_segundos=tempo_gasto,
        mapa_flags=mapa_flags_todos_labs(),
        mapa_trilhas=mapa_trilhas_labs(),
    )
    if not res:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    return {
        "aprovado": aprovado,
        "tempo_estourado": tempo_estourado,
        "nota_percentual": nota_pct,
        "nota_minima": sess["nota_minima"],
        "acertos": acertos,
        "total_questoes": total,
        "tempo_segundos": tempo_gasto,
        "pontos_ganhos": res["pontos_ganhos"],
        "certificado": res["certificado"],
        "revisao": revisao,
        "usuario": res["usuario"],
    }


@app.get("/api/certificados/verificar/{codigo}")
def api_verificar_certificado(codigo: str) -> dict[str, Any]:
    res = repo_usuarios.verificar_certificado_por_codigo(codigo)
    if not res:
        raise HTTPException(status_code=404, detail="Código de certificado não encontrado neste servidor.")
    return res


@app.get("/api/usuarios/{user_id}/flashcards")
def api_obter_flashcards(
    user_id: str,
    equipe: str | None = None,
    limite: int = 20,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    usuario = repo_usuarios.obter(user_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    hoje = time.strftime("%Y-%m-%d", time.gmtime())
    srs_map = usuario.get("srs_cards") or {}
    banco = listar_todas_questoes_quiz()
    if equipe and equipe != "todas":
        banco = [q for q in banco if q["equipe"] == equipe]

    devidos: list[dict[str, Any]] = []
    novos: list[dict[str, Any]] = []
    dominados = 0
    for q in banco:
        estado = srs_map.get(q["card_id"])
        item = {
            "card_id": q["card_id"],
            "lab_id": q["lab_id"],
            "lab_titulo": q["lab_titulo"],
            "equipe": q["equipe"],
            "frameworks": q["frameworks"],
            "pergunta": q["pergunta"],
            "resposta_texto": q["resposta_texto"],
            "explicacao": q["explicacao"],
            "estado_srs": estado,
        }
        if estado:
            if int(estado.get("repeticoes", 0)) >= 2 and str(estado.get("proxima_revisao", "")) > hoje:
                dominados += 1
            if str(estado.get("proxima_revisao", "")) <= hoje:
                item["prioridade"] = "revisao_urgente" if int(estado.get("erros", 0)) > 0 else "revisao_devida"
                devidos.append(item)
        else:
            item["prioridade"] = "novo"
            novos.append(item)

    # Erros recentes primeiro, depois devidos, depois novos
    devidos.sort(key=lambda c: (-(int((c["estado_srs"] or {}).get("erros", 0))), str((c["estado_srs"] or {}).get("proxima_revisao", ""))))
    deck = (devidos + novos)[: max(1, min(50, limite))]

    return {
        "total_banco": len(banco),
        "devidos_hoje": len(devidos),
        "dominados": dominados,
        "cards": deck,
    }


@app.post("/api/usuarios/{user_id}/flashcards/revisar")
def api_revisar_flashcard(
    user_id: str,
    payload: RevisarFlashcardPayload,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    res = repo_usuarios.registrar_revisao_srs(
        user_id,
        payload.card_id,
        payload.qualidade,
        mapa_flags_todos_labs(),
        mapa_trilhas=mapa_trilhas_labs(),
    )
    if not res:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return {
        "ok": True,
        "card": res["card"],
        "pontos_ganhos": res["pontos_ganhos"],
        "usuario": res["usuario"],
    }


@app.get("/api/usuarios/{user_id}/plano-estudo")
def api_plano_estudo(
    user_id: str,
    certificacao: str | None = None,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if authorization:
        usuario_token = _extrair_usuario_autenticado(authorization)
        if not usuario_token or usuario_token.get("id") != user_id:
            raise HTTPException(status_code=403, detail="Ação não permitida para este perfil.")
    usuario = repo_usuarios.obter(user_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return gerar_plano_estudo_adaptativo(usuario, certificacao_alvo=certificacao)


# --- Frontend React SPA ---
@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa(full_path: str) -> FileResponse:
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="Rota de API não encontrada")
    static_root = STATIC_DIR.resolve()
    if full_path:
        try:
            candidate = (static_root / full_path).resolve()
            if candidate.is_relative_to(static_root) and candidate.exists() and candidate.is_file():
                return FileResponse(candidate)
        except (OSError, ValueError):
            pass
    index_path = static_root / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend React ainda não compilado (execute npm run build).")
    return FileResponse(index_path, media_type="text/html; charset=utf-8")
