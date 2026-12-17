"""
main.py — Backend FastAPI da plataforma Amanhecer Labs.

Centraliza:
- Autenticação (registro, login, recuperação/redefinição de senha, sessão Bearer)
- Catálogo modular por laboratório (roteiro, como rodar, dicas, gabarito e flags SHA-256)
- CRUD de usuários, validação de flags e conclusão automática (MongoDB com fallback JSON local)
- Analisador educacional de formatos de hashes (100% local, sem execução de shell)
- Verificação de status das portas do laboratório no Docker
- Entrega do frontend React compilado (static/)
"""

from __future__ import annotations

import hashlib
import hmac
import os
import re
import socket
import sys
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.db import UserRepository
from app.docker_control import controlar_containers, status_containers
from app.labs_catalog import carregar_catalogo, mapa_flags_todos_labs, obter_lab_por_id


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

app = FastAPI(
    title="Amanhecer Labs — Plataforma Local",
    version="2.0.0",
    description="Plataforma local de trilhas de cibersegurança, autenticação, CRUD de usuários em MongoDB e análise educacional de hashes.",
)

ASSETS_DIR = STATIC_DIR / "assets"
if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")

PORTAS_LAB = [
    {"porta": 2121, "nome": "Banner / Descoberta (TCP)"},
    {"porta": 8080, "nome": "Servidor HTTP do Lab (TCP)"},
    {"porta": 9001, "nome": "Portão de PIN (TCP)"},
    {"porta": 9002, "nome": "Entrega de Artefato ZIP (TCP)"},
    {"porta": 4444, "nome": "Console de Auditoria (TCP)"},
]

LAB_TARGET_HOST = os.getenv("LAB_TARGET_HOST", "127.0.0.1")

HEX_RE = re.compile(r"^[0-9a-fA-F]+$")


# --- Schemas ---
class RegisterPayload(BaseModel):
    nome: str = Field(..., min_length=2, max_length=60)
    apelido: str = Field(..., min_length=2, max_length=32)
    email: str = Field(..., min_length=5, max_length=120)
    senha: str = Field(..., min_length=6, max_length=128)
    nivel: str = Field(default="Iniciante", max_length=24)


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
    nome: str = Field(..., min_length=2, max_length=60)
    apelido: str = Field(..., min_length=2, max_length=32)
    email: str = Field(default="", max_length=120)
    nivel: str = Field(default="Iniciante", max_length=24)
    senha: str | None = Field(default=None, max_length=128)


class ControleLabPayload(BaseModel):
    acao: str = Field(..., pattern="^(iniciar|parar|reiniciar)$")


class SubmeterFlagPayload(BaseModel):
    lab_id: str = Field(..., min_length=2, max_length=64)
    flag_id: str = Field(..., min_length=2, max_length=64)
    valor: str = Field(..., min_length=1, max_length=256)


class AnaliseHashPayload(BaseModel):
    texto: str = Field(..., min_length=1, max_length=512000)


def _checar_porta_local(porta: int, host: str = "127.0.0.1", timeout: float = 0.25) -> bool:
    try:
        with socket.create_connection((host, porta), timeout=timeout):
            return True
    except OSError:
        return False


def _identificar_hash(linha: str) -> dict[str, str]:
    raw = linha.strip()
    usuario = ""
    valor = raw

    if ":" in raw and not raw.startswith("$"):
        partes = raw.split(":", 1)
        if len(partes[0]) <= 64 and not partes[0].startswith("$"):
            usuario = partes[0].strip()
            valor = partes[1].strip()

    if valor.startswith("$argon2"):
        return {
            "usuario": usuario,
            "hash": valor,
            "formato": "Argon2 (KDF moderno)",
            "nivel": "forte",
            "explicacao": "Algoritmo recomendado com sal único e custo ajustável de memória e CPU.",
        }
    if valor.startswith(("$2a$", "$2b$", "$2y$")):
        return {
            "usuario": usuario,
            "hash": valor,
            "formato": "bcrypt",
            "nivel": "forte",
            "explicacao": "KDF lento com sal embutido; boa resistência contra tentativas offline.",
        }
    if valor.startswith("$6$"):
        return {
            "usuario": usuario,
            "hash": valor,
            "formato": "sha512crypt ($6$ / Linux shadow)",
            "nivel": "medio",
            "explicacao": "Usa sal e múltiplas rodadas de SHA-512; mais seguro que hashes puros, mas inferior a Argon2id.",
        }
    if valor.startswith("$5$"):
        return {
            "usuario": usuario,
            "hash": valor,
            "formato": "sha256crypt ($5$)",
            "nivel": "medio",
            "explicacao": "Hash com sal e iterações; recomenda-se migrar para Argon2id ou yescrypt em sistemas novos.",
        }
    if valor.startswith(("$pkzip$", "$zip2$", "$zip3$")):
        return {
            "usuario": usuario,
            "hash": valor,
            "formato": "Hash de arquivo ZIP (PKZIP/WinZip)",
            "nivel": "atencao",
            "explicacao": "A proteção de arquivos compactados depende diretamente da entropia da frase-senha e do uso de AES-256.",
        }
    if HEX_RE.match(valor):
        tamanho = len(valor)
        if tamanho == 32:
            return {
                "usuario": usuario,
                "hash": valor,
                "formato": "MD5 ou NTLM (32 hex)",
                "nivel": "fraco",
                "explicacao": "Hash rápido e sem sal; inadequado para armazenar senhas. Substituir por Argon2id ou bcrypt.",
            }
        if tamanho == 40:
            return {
                "usuario": usuario,
                "hash": valor,
                "formato": "SHA-1 (40 hex)",
                "nivel": "fraco",
                "explicacao": "Algoritmo legado e rápido sem sal; não deve ser usado para armazenamento de senhas.",
            }
        if tamanho == 64:
            return {
                "usuario": usuario,
                "hash": valor,
                "formato": "SHA-256 puro (64 hex)",
                "nivel": "fraco",
                "explicacao": "Bom para integridade de arquivos, mas inadequado para senhas sem sal e sem KDF lento.",
            }
        if tamanho == 128:
            return {
                "usuario": usuario,
                "hash": valor,
                "formato": "SHA-512 puro (128 hex)",
                "nivel": "fraco",
                "explicacao": "Rápido demais para senhas quando usado sem sal e sem múltiplas iterações.",
            }

    return {
        "usuario": usuario,
        "hash": valor,
        "formato": "Formato não reconhecido",
        "nivel": "info",
        "explicacao": "Verifique se a linha contém cabeçalhos, espaços extras ou um formato proprietário.",
    }


# --- Rotas de Autenticação ---
@app.post("/api/auth/register", status_code=201)
def api_register(payload: RegisterPayload) -> dict[str, Any]:
    try:
        res = repo_usuarios.criar(
            nome=payload.nome,
            apelido=payload.apelido,
            nivel=payload.nivel,
            email=payload.email,
            senha=payload.senha,
        )
        return res
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/auth/login")
def api_login(payload: LoginPayload) -> dict[str, Any]:
    res = repo_usuarios.autenticar(payload.identificador, payload.senha)
    if not res:
        raise HTTPException(status_code=401, detail="E-mail/apelido ou senha inválidos.")
    return res


@app.get("/api/auth/me")
def api_me(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    token = ""
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
    usuario = repo_usuarios.obter_por_token(token)
    if not usuario:
        raise HTTPException(status_code=401, detail="Sessão inválida ou expirada.")
    return {"usuario": usuario}


@app.post("/api/auth/forgot-password")
def api_forgot_password(payload: ForgotPasswordPayload) -> dict[str, Any]:
    info = repo_usuarios.gerar_codigo_recuperacao(payload.identificador)
    if not info:
        raise HTTPException(status_code=404, detail="Nenhuma conta encontrada com esse e-mail ou apelido.")
    return {
        "mensagem": "Código de recuperação gerado (modo laboratório local, válido por 15 minutos).",
        "codigo_local": info["codigo"],
        "expira_em": info["expira_em"],
    }


@app.post("/api/auth/reset-password")
def api_reset_password(payload: ResetPasswordPayload) -> dict[str, Any]:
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
    servicos = [
        {
            "porta": item["porta"],
            "nome": item["nome"],
            "ativo": _checar_porta_local(item["porta"], host=LAB_TARGET_HOST),
        }
        for item in PORTAS_LAB
    ]
    return {
        "host": LAB_TARGET_HOST,
        "modo_execucao": "docker" if os.path.exists("/.dockerenv") else "local",
        "servicos": servicos,
        "banco": repo_usuarios.status(),
    }


@app.post("/api/analisar-hashes")
def api_analisar_hashes(payload: AnaliseHashPayload) -> dict[str, Any]:
    linhas = [
        ln.strip()
        for ln in payload.texto.splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    resultados = [_identificar_hash(ln) for ln in linhas[:200]]
    return {"total": len(resultados), "resultados": resultados}


# --- CRUD de Usuários & Pontuação ---
@app.get("/api/usuarios")
def api_listar_usuarios() -> dict[str, Any]:
    return {
        "banco": repo_usuarios.status(),
        "usuarios": repo_usuarios.listar(),
    }


@app.post("/api/usuarios", status_code=201)
def api_criar_usuario(payload: UsuarioPayload) -> dict[str, Any]:
    try:
        res = repo_usuarios.criar(
            nome=payload.nome,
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
    usuario = repo_usuarios.atualizar(user_id, payload.nome, payload.apelido, payload.nivel, payload.email)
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
    servicos = [
        {
            "porta": item["porta"],
            "nome": item["nome"],
            "ativo": _checar_porta_local(item["porta"], host=LAB_TARGET_HOST),
        }
        for item in portas
    ]
    return {
        "lab_id": lab_id,
        "host": LAB_TARGET_HOST,
        "modo_execucao": "docker" if os.path.exists("/.dockerenv") else "local",
        "docker": status_containers(containers),
        "servicos": servicos,
    }


@app.post("/api/labs/{lab_id}/controle")
def api_controlar_lab(lab_id: str, payload: ControleLabPayload) -> dict[str, Any]:
    lab = obter_lab_por_id(lab_id)
    if not lab:
        raise HTTPException(status_code=404, detail="Laboratório não encontrado")
    como_rodar = lab.get("como_rodar", {})
    containers = como_rodar.get("containers", [])
    try:
        resultado = controlar_containers(containers, payload.acao)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Não foi possível controlar o Docker: {exc}")

    if payload.acao in ("iniciar", "reiniciar"):
        time.sleep(0.9)

    portas = como_rodar.get("portas", [])
    servicos = [
        {
            "porta": item["porta"],
            "nome": item["nome"],
            "ativo": _checar_porta_local(item["porta"], host=LAB_TARGET_HOST),
        }
        for item in portas
    ]
    return {
        "lab_id": lab_id,
        "acao": payload.acao,
        "host": LAB_TARGET_HOST,
        "docker": status_containers(containers),
        "servicos": servicos,
        "resultado": resultado,
    }


@app.post("/api/usuarios/{user_id}/submeter-flag")
def api_submeter_flag(user_id: str, payload: SubmeterFlagPayload) -> dict[str, Any]:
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
        return {
            "correta": False,
            "ja_capturada": False,
            "lab_concluido": False,
            "pontos_ganhos": 0,
            "mensagem": "Flag incorreta. Confira o formato exato e tente novamente.",
        }

    res = repo_usuarios.registrar_flag(user_id, payload.lab_id, payload.flag_id, mapa_flags)
    if not res:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    pontos = 0 if res["ja_capturada"] else int(flag_def.get("pontos", 0))
    if res["ja_capturada"]:
        msg = "Flag válida! Você já havia capturado esta flag anteriormente."
    elif res["lab_concluido"]:
        msg = f"Flag correta (+{pontos} pts)! Todas as flags capturadas — laboratório concluído!"
    else:
        msg = f"Flag correta! +{pontos} pontos adicionados ao seu perfil."

    return {
        "correta": True,
        "ja_capturada": res["ja_capturada"],
        "lab_concluido": res["lab_concluido"],
        "pontos_ganhos": pontos,
        "mensagem": msg,
        "usuario": res["usuario"],
    }


# --- Frontend React SPA ---
@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa(full_path: str) -> FileResponse:
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="Rota de API não encontrada")
    candidate = STATIC_DIR / full_path
    if full_path and candidate.exists() and candidate.is_file():
        return FileResponse(candidate)
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend React ainda não compilado (execute npm run build).")
    return FileResponse(index_path, media_type="text/html; charset=utf-8")
