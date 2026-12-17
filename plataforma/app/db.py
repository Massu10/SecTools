"""
db.py — Camada de persistência com MongoDB (pymongo) e fallback automático para
JSON local quando o MongoDB não estiver ativo, incluindo autenticação segura
com scrypt + sal aleatório, sessões e recuperação de senha.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

try:
    from pymongo import MongoClient
    from pymongo.errors import PyMongoError
except ImportError:  # pragma: no cover
    MongoClient = None
    PyMongoError = Exception


def _agora() -> datetime:
    return datetime.now(timezone.utc)


def _agora_iso() -> str:
    return _agora().isoformat()


def hash_senha(senha: str) -> str:
    """Deriva hash seguro usando scrypt com sal aleatório de 16 bytes."""
    sal = secrets.token_hex(16)
    dk = hashlib.scrypt(senha.encode("utf-8"), salt=sal.encode("ascii"), n=16384, r=8, p=1, dklen=32)
    return f"scrypt${sal}${dk.hex()}"


def verificar_senha(senha: str, armazenado: str) -> bool:
    if not armazenado or not armazenado.startswith("scrypt$"):
        return False
    partes = armazenado.split("$")
    if len(partes) != 3:
        return False
    _, sal, esperado_hex = partes
    dk = hashlib.scrypt(senha.encode("utf-8"), salt=sal.encode("ascii"), n=16384, r=8, p=1, dklen=32)
    return hmac.compare_digest(dk.hex(), esperado_hex)


class UserRepository:
    def __init__(self, data_dir: Path, mongo_uri: str | None = None, db_name: str = "amanhecer_labs") -> None:
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.json_path = self.data_dir / "usuarios_local.json"
        self.mongo_uri = mongo_uri or os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017")
        self.db_name = os.getenv("MONGO_DB", db_name)
        self._lock = threading.Lock()
        self._client = None
        self._col = None
        self.modo = "json_local"
        self.erro_mongo = ""
        self._conectar_mongo()

    def _conectar_mongo(self) -> None:
        if MongoClient is None:
            self.modo = "json_local"
            self.erro_mongo = "Biblioteca pymongo não instalada."
            return
        try:
            client = MongoClient(self.mongo_uri, serverSelectionTimeoutMS=1200)
            client.admin.command("ping")
            self._client = client
            self._col = client[self.db_name]["usuarios"]
            # Índices leves para acelerar login, sessão Bearer e ranking
            self._col.create_index("id", background=True)
            self._col.create_index("apelido_lower", background=True)
            self._col.create_index("session_token", background=True)
            self.modo = "mongodb"
            self.erro_mongo = ""
        except Exception as exc:
            self._client = None
            self._col = None
            self.modo = "json_local"
            self.erro_mongo = str(exc)

    def status(self) -> dict[str, Any]:
        return {
            "modo": self.modo,
            "mongo_uri": self.mongo_uri,
            "banco": self.db_name,
            "conectado_mongodb": self.modo == "mongodb",
            "detalhe": (
                "Conectado ao MongoDB."
                if self.modo == "mongodb"
                else "MongoDB indisponível no momento — usando armazenamento local em JSON automaticamente."
            ),
        }

    # --- Helpers JSON local ---
    def _ler_json(self) -> list[dict[str, Any]]:
        if not self.json_path.exists():
            return []
        try:
            return json.loads(self.json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []

    def _salvar_json(self, usuarios: list[dict[str, Any]]) -> None:
        self.json_path.write_text(
            json.dumps(usuarios, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @staticmethod
    def _sanitizar(doc: dict[str, Any] | None) -> dict[str, Any] | None:
        if not doc:
            return None
        out = dict(doc)
        out.pop("_id", None)
        out.pop("nome", None)
        out.pop("senha_hash", None)
        out.pop("reset_code", None)
        out.pop("reset_expira_em", None)
        out.pop("session_token", None)
        return out

    def _obter_bruto_por_id(self, user_id: str) -> dict[str, Any] | None:
        if self._col is not None:
            try:
                return self._col.find_one({"id": user_id})
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            for u in self._ler_json():
                if u.get("id") == user_id:
                    return dict(u)
        return None

    def _obter_bruto_por_identificador(self, identificador: str) -> dict[str, Any] | None:
        alvo = identificador.strip().lower()
        if not alvo:
            return None
        if self._col is not None:
            try:
                return self._col.find_one({"$or": [{"email": alvo}, {"apelido_lower": alvo}]})
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            for u in self._ler_json():
                if str(u.get("email", "")).lower() == alvo or str(u.get("apelido", "")).lower() == alvo:
                    return dict(u)
        return None

    def _atualizar_campos(self, user_id: str, campos: dict[str, Any]) -> dict[str, Any] | None:
        campos = {**campos, "atualizado_em": _agora_iso()}
        if self._col is not None:
            try:
                res = self._col.find_one_and_update(
                    {"id": user_id},
                    {"$set": campos},
                    return_document=True,
                )
                return dict(res) if res else None
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            usuarios = self._ler_json()
            for u in usuarios:
                if u.get("id") == user_id:
                    u.update(campos)
                    self._salvar_json(usuarios)
                    return dict(u)
        return None

    # --- CRUD público ---
    def listar(self) -> list[dict[str, Any]]:
        if self._col is not None:
            try:
                docs = list(self._col.find({}).sort([("pontos", -1), ("apelido_lower", 1)]))
                return [self._sanitizar(d) for d in docs if d]
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            usuarios = self._ler_json()
        usuarios.sort(key=lambda u: (-int(u.get("pontos", 0)), str(u.get("apelido", "")).lower()))
        return [self._sanitizar(u) for u in usuarios if u]

    def listar_ranking(self) -> list[dict[str, Any]]:
        """Retorna dados públicos do ranking: apenas nick (apelido), nível e pontuação (sem e-mail nem nome)."""
        brutos = self.listar()
        saida: list[dict[str, Any]] = []
        for u in brutos:
            flags_map = u.get("flags_capturadas", {})
            total_flags = sum(len(v) for v in flags_map.values() if isinstance(v, list))
            saida.append(
                {
                    "id": u.get("id", ""),
                    "apelido": u.get("apelido", ""),
                    "nivel": u.get("nivel", "Iniciante"),
                    "pontos": int(u.get("pontos", 0)),
                    "total_flags": total_flags,
                    "labs_concluidos": u.get("labs_concluidos", []),
                    "trilhas_concluidas": u.get("trilhas_concluidas", []),
                }
            )
        return saida

    def obter(self, user_id: str) -> dict[str, Any] | None:
        return self._sanitizar(self._obter_bruto_por_id(user_id))

    def criar(
        self,
        apelido: str,
        nivel: str = "Iniciante",
        email: str = "",
        senha: str | None = None,
    ) -> dict[str, Any]:
        email_norm = email.strip().lower()
        apelido_clean = apelido.strip()

        if email_norm and self._obter_bruto_por_identificador(email_norm):
            raise ValueError("Já existe uma conta cadastrada com este e-mail.")
        if self._obter_bruto_por_identificador(apelido_clean):
            raise ValueError("Este nickname já está em uso.")

        token = secrets.token_urlsafe(32) if senha else ""
        novo = {
            "id": uuid.uuid4().hex[:12],
            "apelido": apelido_clean,
            "apelido_lower": apelido_clean.lower(),
            "email": email_norm,
            "nivel": "Iniciante",
            "pontos": 0,
            "flags_capturadas": {},
            "flags_com_gabarito": {},
            "dicas_usadas": {},
            "gabaritos_abertos": [],
            "labs_sem_spoiler": [],
            "tempos_labs": {},
            "labs_concluidos": [],
            "trilhas_concluidas": [],
            "senha_hash": hash_senha(senha) if senha else "",
            "session_token": token,
            "reset_code": "",
            "reset_expira_em": "",
            "criado_em": _agora_iso(),
            "atualizado_em": _agora_iso(),
        }
        if self._col is not None:
            try:
                self._col.insert_one(dict(novo))
                return {"usuario": self._sanitizar(novo), "token": token}
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            usuarios = self._ler_json()
            usuarios.append(novo)
            self._salvar_json(usuarios)
        return {"usuario": self._sanitizar(novo), "token": token}

    def atualizar(self, user_id: str, apelido: str, nivel: str, email: str | None = None) -> dict[str, Any] | None:
        campos: dict[str, Any] = {
            "apelido": apelido.strip(),
            "apelido_lower": apelido.strip().lower(),
            "nivel": nivel.strip() or "Iniciante",
        }
        if email is not None:
            campos["email"] = email.strip().lower()
        atualizado = self._atualizar_campos(user_id, campos)
        return self._sanitizar(atualizado)

    def excluir(self, user_id: str) -> bool:
        if self._col is not None:
            try:
                res = self._col.delete_one({"id": user_id})
                return res.deleted_count > 0
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            usuarios = self._ler_json()
            novos = [u for u in usuarios if u.get("id") != user_id]
            if len(novos) == len(usuarios):
                return False
            self._salvar_json(novos)
            return True

    # --- Autenticação & Recuperação de Senha ---
    def autenticar(self, identificador: str, senha: str) -> dict[str, Any] | None:
        doc = self._obter_bruto_por_identificador(identificador)
        if not doc or not verificar_senha(senha, str(doc.get("senha_hash", ""))):
            return None
        token = secrets.token_urlsafe(32)
        atualizado = self._atualizar_campos(doc["id"], {"session_token": token})
        return {"usuario": self._sanitizar(atualizado), "token": token}

    def obter_por_token(self, token: str) -> dict[str, Any] | None:
        if not token:
            return None
        if self._col is not None:
            try:
                doc = self._col.find_one({"session_token": token})
                return self._sanitizar(doc)
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            for u in self._ler_json():
                if u.get("session_token") == token:
                    return self._sanitizar(u)
        return None

    def gerar_codigo_recuperacao(self, identificador: str) -> dict[str, str] | None:
        doc = self._obter_bruto_por_identificador(identificador)
        if not doc:
            return None
        codigo = f"{secrets.randbelow(1_000_000):06d}"
        expira = (_agora() + timedelta(minutes=15)).isoformat()
        self._atualizar_campos(doc["id"], {"reset_code": codigo, "reset_expira_em": expira})
        return {"codigo": codigo, "expira_em": expira, "email": doc.get("email") or doc.get("apelido")}

    def redefinir_senha(self, identificador: str, codigo: str, nova_senha: str) -> bool:
        doc = self._obter_bruto_por_identificador(identificador)
        if not doc:
            return False
        armazenado = str(doc.get("reset_code", ""))
        expira_str = str(doc.get("reset_expira_em", ""))
        if not armazenado or not hmac.compare_digest(armazenado, codigo.strip()):
            return False
        try:
            expira = datetime.fromisoformat(expira_str)
            if _agora() > expira:
                return False
        except ValueError:
            return False

        self._atualizar_campos(
            doc["id"],
            {
                "senha_hash": hash_senha(nova_senha),
                "reset_code": "",
                "reset_expira_em": "",
                "session_token": "",
            },
        )
        return True

    @staticmethod
    def _calcular_nivel_por_trilhas(qtd_concluidas: int, total_trilhas: int) -> str:
        if total_trilhas > 0 and qtd_concluidas >= total_trilhas:
            return "Mestre Amanhecer"
        if qtd_concluidas >= 18:
            return "Especialista"
        if qtd_concluidas >= 13:
            return "Avançado"
        if qtd_concluidas >= 8:
            return "Intermediário+"
        if qtd_concluidas >= 4:
            return "Intermediário"
        if qtd_concluidas >= 1:
            return "Básico"
        return "Iniciante"

    # --- Ajuda (Dicas / Gabarito), Flags, Trilhas & Nível Automático ---
    def registrar_ajuda(
        self,
        user_id: str,
        lab_id: str,
        tipo: str,
        indice: int | None = None,
    ) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None

        # Se o lab já foi concluído anteriormente, consultar dicas/gabarito em revisão não altera bônus nem pontuação
        if lab_id in set(usuario.get("labs_concluidos", [])):
            return self._sanitizar(usuario)

        dicas_usadas = dict(usuario.get("dicas_usadas", {}))
        gabaritos_abertos = set(usuario.get("gabaritos_abertos", []))

        if tipo == "dica":
            lista = set(dicas_usadas.get(lab_id, []))
            lista.add(int(indice or 0))
            dicas_usadas[lab_id] = sorted(lista)
        elif tipo == "gabarito":
            gabaritos_abertos.add(lab_id)

        atualizado = self._atualizar_campos(
            user_id,
            {
                "dicas_usadas": dicas_usadas,
                "gabaritos_abertos": sorted(gabaritos_abertos),
            },
        )
        return self._sanitizar(atualizado)

    def registrar_flag(
        self,
        user_id: str,
        lab_id: str,
        flag_id: str,
        mapa_flags: dict[str, list[dict[str, Any]]],
        mapa_trilhas: dict[str, list[str]] | None = None,
        tempo_segundos: int | None = None,
    ) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None

        capturadas = dict(usuario.get("flags_capturadas", {}))
        flags_com_gabarito = dict(usuario.get("flags_com_gabarito", {}))
        dicas_usadas = dict(usuario.get("dicas_usadas", {}))
        gabaritos_abertos = set(usuario.get("gabaritos_abertos", []))
        labs_sem_spoiler = set(usuario.get("labs_sem_spoiler", []))
        tempos_labs = dict(usuario.get("tempos_labs", {}))
        concluidos_antes = set(usuario.get("labs_concluidos", []))

        lista_lab = set(capturadas.get(lab_id, []))
        ja_capturada = flag_id in lista_lab
        lista_lab.add(flag_id)
        capturadas[lab_id] = sorted(lista_lab)

        # Marca a flag se ela foi capturada depois de abrir o gabarito (recebe 70% dos pontos)
        if not ja_capturada and lab_id in gabaritos_abertos:
            gab_set = set(flags_com_gabarito.get(lab_id, []))
            gab_set.add(flag_id)
            flags_com_gabarito[lab_id] = sorted(gab_set)

        total_pontos = 0
        labs_concluidos: list[str] = []
        bonus_lab_atual = 0
        pontos_flag_atual = 0

        for lid, defs in mapa_flags.items():
            if not defs:
                continue
            obtidas = set(capturadas.get(lid, []))
            gab_flags_lid = set(flags_com_gabarito.get(lid, []))
            pontos_base_lab = 0

            for d in defs:
                if d["id"] in obtidas:
                    pts_orig = int(d.get("pontos", 0))
                    pts_efetivo = round(pts_orig * 0.7) if d["id"] in gab_flags_lid else pts_orig
                    pontos_base_lab += pts_efetivo
                    if lid == lab_id and d["id"] == flag_id and not ja_capturada:
                        pontos_flag_atual = pts_efetivo

            total_pontos += pontos_base_lab

            if all(d["id"] in obtidas for d in defs):
                labs_concluidos.append(lid)
                usou_dica = bool(dicas_usadas.get(lid))
                abriu_gab = lid in gabaritos_abertos
                if lid not in concluidos_antes and not usou_dica and not abriu_gab:
                    labs_sem_spoiler.add(lid)
                if lid in labs_sem_spoiler:
                    bonus = round(pontos_base_lab * 0.2)
                    total_pontos += bonus
                    if lid == lab_id and lid not in concluidos_antes:
                        bonus_lab_atual = bonus

        labs_ok_set = set(labs_concluidos)
        acabou_de_concluir = (lab_id in labs_ok_set) and (lab_id not in concluidos_antes)

        if acabou_de_concluir and tempo_segundos and tempo_segundos > 0:
            anterior = tempos_labs.get(lab_id)
            if anterior is None or tempo_segundos < int(anterior):
                tempos_labs[lab_id] = int(tempo_segundos)

        trilhas_concluidas: list[str] = []
        if mapa_trilhas:
            for tid, lab_ids in mapa_trilhas.items():
                if lab_ids and all(lid in labs_ok_set for lid in lab_ids):
                    trilhas_concluidas.append(tid)

        total_trilhas = len(mapa_trilhas) if mapa_trilhas else 0
        novo_nivel = self._calcular_nivel_por_trilhas(len(trilhas_concluidas), total_trilhas)

        atualizado = self._atualizar_campos(
            user_id,
            {
                "flags_capturadas": capturadas,
                "flags_com_gabarito": flags_com_gabarito,
                "labs_sem_spoiler": sorted(labs_sem_spoiler),
                "tempos_labs": tempos_labs,
                "labs_concluidos": sorted(labs_concluidos),
                "trilhas_concluidas": sorted(trilhas_concluidas),
                "nivel": novo_nivel,
                "pontos": total_pontos,
            },
        )
        return {
            "usuario": self._sanitizar(atualizado),
            "ja_capturada": ja_capturada,
            "lab_concluido": lab_id in labs_ok_set,
            "acabou_de_concluir": acabou_de_concluir,
            "pontos_flag": pontos_flag_atual,
            "bonus_sem_spoiler": bonus_lab_atual,
            "sem_spoiler": lab_id in labs_sem_spoiler,
            "nivel_atual": novo_nivel,
        }
