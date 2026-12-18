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


MAX_SESSOES_POR_USUARIO = 10


def _session_ttl_horas() -> int:
    try:
        return max(1, min(720, int(os.getenv("SESSION_TTL_HORAS", "72"))))
    except ValueError:
        return 72


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _limpar_sessoes_expiradas(sessoes: Any) -> list[dict[str, str]]:
    if not isinstance(sessoes, list):
        return []
    agora = _agora()
    validas: list[dict[str, str]] = []
    for item in sessoes:
        if not isinstance(item, dict):
            continue
        th = str(item.get("token_hash", "")).strip()
        exp_str = str(item.get("expira_em", "")).strip()
        if not th or not exp_str:
            continue
        try:
            if agora < datetime.fromisoformat(exp_str):
                validas.append(
                    {
                        "token_hash": th,
                        "criada_em": str(item.get("criada_em", "")),
                        "expira_em": exp_str,
                    }
                )
        except ValueError:
            continue
    return validas


def _nova_sessao(token: str) -> dict[str, str]:
    agora = _agora()
    return {
        "token_hash": _hash_token(token),
        "criada_em": agora.isoformat(),
        "expira_em": (agora + timedelta(hours=_session_ttl_horas())).isoformat(),
    }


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
            self._col.create_index("sessoes.token_hash", background=True)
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
        out.pop("sessoes", None)
        out.setdefault("streak_atual", 0)
        out.setdefault("melhor_streak", 0)
        out.setdefault("ultimo_dia_ativo", "")
        out.setdefault("atividade_diaria", {})
        out.setdefault("missao_diaria_concluida", [])
        out.setdefault("bonus_diario_total", 0)
        out.setdefault("titulo_equipado", "")
        out.setdefault("modo_livre", False)
        out.setdefault("som_ativo", True)
        out.setdefault("ultimo_lab_id", "")
        out.setdefault("writeups", {})
        out.setdefault("quizzes_concluidos", {})
        out.setdefault("labs_dica_parcial", [])
        out.setdefault("modo_leitura_limpa", False)
        out.setdefault("favoritos", [])
        out.setdefault("combo_atual", 0)
        out.setdefault("melhor_combo", 0)
        out.setdefault("bonus_combo_total", 0)
        out.setdefault("desafio_semanal_concluido", [])
        out.setdefault("progresso_semanal", {})
        out.setdefault("bonus_semanal_total", 0)
        out.setdefault("first_bloods", [])
        out.setdefault("bonus_first_blood_total", 0)
        out.setdefault("notas_debriefing", {})
        out.setdefault("certificados", [])
        out.setdefault("exames_historico", [])
        out.setdefault("srs_cards", {})
        out.setdefault("bonus_exames_total", 0)
        out.setdefault("bonus_srs_total", 0)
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
                    "titulo_equipado": u.get("titulo_equipado", ""),
                    "streak_atual": int(u.get("streak_atual", 0)),
                    "melhor_combo": int(u.get("melhor_combo", 0)),
                    "first_bloods": len(u.get("first_bloods", []) or []),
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
        sessao_inicial = _nova_sessao(token) if token else None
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
            "labs_dica_parcial": [],
            "tempos_labs": {},
            "labs_concluidos": [],
            "trilhas_concluidas": [],
            "streak_atual": 0,
            "melhor_streak": 0,
            "ultimo_dia_ativo": "",
            "atividade_diaria": {},
            "missao_diaria_concluida": [],
            "bonus_diario_total": 0,
            "titulo_equipado": "",
            "modo_livre": False,
            "som_ativo": True,
            "modo_leitura_limpa": False,
            "favoritos": [],
            "combo_atual": 0,
            "melhor_combo": 0,
            "bonus_combo_total": 0,
            "desafio_semanal_concluido": [],
            "progresso_semanal": {},
            "bonus_semanal_total": 0,
            "first_bloods": [],
            "bonus_first_blood_total": 0,
            "notas_debriefing": {},
            "certificados": [],
            "exames_historico": [],
            "srs_cards": {},
            "bonus_exames_total": 0,
            "bonus_srs_total": 0,
            "ultimo_lab_id": "",
            "writeups": {},
            "quizzes_concluidos": {},
            "senha_hash": hash_senha(senha) if senha else "",
            "session_token": "",
            "sessoes": [sessao_inicial] if sessao_inicial else [],
            "reset_code": "",
            "reset_expira_em": "",
            "criado_em": _agora_iso(),
            "atualizado_em": _agora_iso(),
        }
        if self._col is not None:
            try:
                self._col.insert_one(dict(novo))
                return {
                    "usuario": self._sanitizar(novo),
                    "token": token,
                    "expira_em": sessao_inicial["expira_em"] if sessao_inicial else "",
                }
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            usuarios = self._ler_json()
            usuarios.append(novo)
            self._salvar_json(usuarios)
        return {
            "usuario": self._sanitizar(novo),
            "token": token,
            "expira_em": sessao_inicial["expira_em"] if sessao_inicial else "",
        }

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

    # --- Autenticação, Sessões com TTL & Recuperação de Senha ---
    def _buscar_bruto_por_token(self, token: str) -> dict[str, Any] | None:
        if not token:
            return None
        th = _hash_token(token)
        if self._col is not None:
            try:
                doc = self._col.find_one({"$or": [{"sessoes.token_hash": th}, {"session_token": token}]})
                return dict(doc) if doc else None
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            for u in self._ler_json():
                if any(
                    isinstance(s, dict) and hmac.compare_digest(str(s.get("token_hash", "")), th)
                    for s in (u.get("sessoes") or [])
                ):
                    return dict(u)
                legado = str(u.get("session_token", ""))
                if legado and hmac.compare_digest(legado, token):
                    return dict(u)
        return None

    def autenticar(self, identificador: str, senha: str) -> dict[str, Any] | None:
        doc = self._obter_bruto_por_identificador(identificador)
        if not doc or not verificar_senha(senha, str(doc.get("senha_hash", ""))):
            return None
        token = secrets.token_urlsafe(32)
        sessao = _nova_sessao(token)
        ativas = _limpar_sessoes_expiradas(doc.get("sessoes"))
        ativas.append(sessao)
        if len(ativas) > MAX_SESSOES_POR_USUARIO:
            ativas = ativas[-MAX_SESSOES_POR_USUARIO:]
        atualizado = self._atualizar_campos(
            doc["id"],
            {"sessoes": ativas, "session_token": ""},
        )
        return {
            "usuario": self._sanitizar(atualizado),
            "token": token,
            "expira_em": sessao["expira_em"],
        }

    def obter_por_token(self, token: str) -> dict[str, Any] | None:
        doc = self._buscar_bruto_por_token(token)
        if not doc:
            return None
        th = _hash_token(token)
        brutas = doc.get("sessoes") if isinstance(doc.get("sessoes"), list) else []
        ativas = _limpar_sessoes_expiradas(brutas)
        if len(ativas) != len(brutas):
            self._atualizar_campos(doc["id"], {"sessoes": ativas})
        if any(hmac.compare_digest(s["token_hash"], th) for s in ativas):
            return self._sanitizar(doc)
        legado = str(doc.get("session_token", ""))
        if legado and hmac.compare_digest(legado, token):
            return self._sanitizar(doc)
        return None

    def obter_info_sessao(self, token: str) -> dict[str, Any] | None:
        doc = self._buscar_bruto_por_token(token)
        if not doc:
            return None
        th = _hash_token(token)
        ativas = _limpar_sessoes_expiradas(doc.get("sessoes"))
        match = next((s for s in ativas if hmac.compare_digest(s["token_hash"], th)), None)
        if match:
            return {
                "expira_em": match["expira_em"],
                "criada_em": match.get("criada_em", ""),
                "sessoes_ativas": len(ativas),
                "ttl_horas": _session_ttl_horas(),
            }
        legado = str(doc.get("session_token", ""))
        if legado and hmac.compare_digest(legado, token):
            return {
                "expira_em": "",
                "criada_em": "",
                "sessoes_ativas": max(1, len(ativas)),
                "ttl_horas": _session_ttl_horas(),
                "legada": True,
            }
        return None

    def revogar_sessao(self, token: str) -> bool:
        doc = self._buscar_bruto_por_token(token)
        if not doc:
            return False
        th = _hash_token(token)
        ativas = _limpar_sessoes_expiradas(doc.get("sessoes"))
        novas = [s for s in ativas if not hmac.compare_digest(s["token_hash"], th)]
        legado = str(doc.get("session_token", ""))
        limpar_legado = bool(legado and hmac.compare_digest(legado, token))
        campos: dict[str, Any] = {"sessoes": novas}
        if limpar_legado:
            campos["session_token"] = ""
        self._atualizar_campos(doc["id"], campos)
        return (len(novas) != len(ativas)) or limpar_legado

    def revogar_todas_sessoes(self, user_id: str) -> int:
        doc = self._obter_bruto_por_id(user_id)
        if not doc:
            return 0
        ativas = _limpar_sessoes_expiradas(doc.get("sessoes"))
        total = len(ativas) + (1 if doc.get("session_token") else 0)
        self._atualizar_campos(user_id, {"sessoes": [], "session_token": ""})
        return total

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
                "sessoes": [],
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

    @staticmethod
    def _registrar_atividade_diaria(usuario: dict[str, Any]) -> dict[str, Any]:
        hoje_dt = _agora().date()
        hoje = hoje_dt.isoformat()
        ontem = (hoje_dt - timedelta(days=1)).isoformat()

        atividade = dict(usuario.get("atividade_diaria", {}))
        atividade[hoje] = int(atividade.get(hoje, 0)) + 1

        ultimo = str(usuario.get("ultimo_dia_ativo", ""))
        streak = int(usuario.get("streak_atual", 0))
        melhor = int(usuario.get("melhor_streak", 0))

        if ultimo == hoje:
            streak = max(1, streak)
        elif ultimo == ontem:
            streak += 1
        else:
            streak = 1

        melhor = max(melhor, streak)
        return {
            "streak_atual": streak,
            "melhor_streak": melhor,
            "ultimo_dia_ativo": hoje,
            "atividade_diaria": atividade,
        }

    def _recalcular_progresso(
        self,
        usuario: dict[str, Any],
        mapa_flags: dict[str, list[dict[str, Any]]],
        mapa_trilhas: dict[str, list[str]] | None,
        lab_id_alvo: str = "",
        flag_id_alvo: str = "",
        ja_capturada: bool = False,
        concluidos_antes: set[str] | None = None,
    ) -> dict[str, Any]:
        capturadas = dict(usuario.get("flags_capturadas", {}))
        flags_com_gabarito = dict(usuario.get("flags_com_gabarito", {}))
        dicas_usadas = dict(usuario.get("dicas_usadas", {}))
        gabaritos_abertos = set(usuario.get("gabaritos_abertos", []))
        labs_sem_spoiler = set(usuario.get("labs_sem_spoiler", []))
        labs_dica_parcial = set(usuario.get("labs_dica_parcial", []))
        quizzes_ok = dict(usuario.get("quizzes_concluidos", {}))
        bonus_diario_total = int(usuario.get("bonus_diario_total", 0))
        bonus_combo_total = int(usuario.get("bonus_combo_total", 0))
        bonus_semanal_total = int(usuario.get("bonus_semanal_total", 0))
        bonus_first_blood_total = int(usuario.get("bonus_first_blood_total", 0))
        bonus_exames_total = int(usuario.get("bonus_exames_total", 0))
        bonus_srs_total = int(usuario.get("bonus_srs_total", 0))
        antes = concluidos_antes if concluidos_antes is not None else set(usuario.get("labs_concluidos", []))

        total_pontos = (
            bonus_diario_total
            + bonus_combo_total
            + bonus_semanal_total
            + bonus_first_blood_total
            + bonus_exames_total
            + bonus_srs_total
        )
        for q_list in quizzes_ok.values():
            if isinstance(q_list, list):
                total_pontos += len(set(q_list)) * 25

        labs_concluidos: list[str] = []
        bonus_lab_atual = 0
        pontos_flag_atual = 0
        pontos_base_lab_atual = 0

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
                    if lid == lab_id_alvo and d["id"] == flag_id_alvo and not ja_capturada:
                        pontos_flag_atual = pts_efetivo

            total_pontos += pontos_base_lab
            if lid == lab_id_alvo:
                pontos_base_lab_atual = pontos_base_lab

            if all(d["id"] in obtidas for d in defs):
                labs_concluidos.append(lid)
                qtd_dicas = len(dicas_usadas.get(lid) or [])
                abriu_gab = lid in gabaritos_abertos
                if lid not in antes and not abriu_gab:
                    if qtd_dicas == 0:
                        labs_sem_spoiler.add(lid)
                        labs_dica_parcial.discard(lid)
                    elif qtd_dicas == 1:
                        labs_dica_parcial.add(lid)
                if lid in labs_sem_spoiler:
                    bonus = round(pontos_base_lab * 0.2)
                    total_pontos += bonus
                    if lid == lab_id_alvo and lid not in antes:
                        bonus_lab_atual = bonus
                elif lid in labs_dica_parcial:
                    bonus = round(pontos_base_lab * 0.1)
                    total_pontos += bonus
                    if lid == lab_id_alvo and lid not in antes:
                        bonus_lab_atual = bonus

        labs_ok_set = set(labs_concluidos)
        trilhas_concluidas: list[str] = []
        if mapa_trilhas:
            for tid, lab_ids in mapa_trilhas.items():
                if lab_ids and all(lid in labs_ok_set for lid in lab_ids):
                    trilhas_concluidas.append(tid)

        total_trilhas = len(mapa_trilhas) if mapa_trilhas else 0
        novo_nivel = self._calcular_nivel_por_trilhas(len(trilhas_concluidas), total_trilhas)
        return {
            "total_pontos": total_pontos,
            "labs_concluidos": sorted(labs_concluidos),
            "trilhas_concluidas": sorted(trilhas_concluidas),
            "labs_sem_spoiler": sorted(labs_sem_spoiler),
            "labs_dica_parcial": sorted(labs_dica_parcial),
            "nivel": novo_nivel,
            "bonus_lab_atual": bonus_lab_atual,
            "pontos_flag_atual": pontos_flag_atual,
            "pontos_base_lab_atual": pontos_base_lab_atual,
        }

    def _outro_usuario_concluiu_lab(self, lab_id: str, user_id: str) -> bool:
        if self._col is not None:
            try:
                return self._col.find_one({"id": {"$ne": user_id}, "labs_concluidos": lab_id}) is not None
            except PyMongoError:
                self._conectar_mongo()
        with self._lock:
            for u in self._ler_json():
                if u.get("id") != user_id and lab_id in (u.get("labs_concluidos") or []):
                    return True
        return False

    def resetar_combo(self, user_id: str) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None
        if int(usuario.get("combo_atual", 0)) == 0:
            return self._sanitizar(usuario)
        return self._sanitizar(self._atualizar_campos(user_id, {"combo_atual": 0}))

    def registrar_flag(
        self,
        user_id: str,
        lab_id: str,
        flag_id: str,
        mapa_flags: dict[str, list[dict[str, Any]]],
        mapa_trilhas: dict[str, list[str]] | None = None,
        tempo_segundos: int | None = None,
        missao_diaria_lab_id: str | None = None,
        desafio_semanal: dict[str, Any] | None = None,
        is_boss_lab: bool = False,
    ) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None

        capturadas = dict(usuario.get("flags_capturadas", {}))
        flags_com_gabarito = dict(usuario.get("flags_com_gabarito", {}))
        gabaritos_abertos = set(usuario.get("gabaritos_abertos", []))
        dicas_usadas = dict(usuario.get("dicas_usadas", {}))
        tempos_labs = dict(usuario.get("tempos_labs", {}))
        concluidos_antes = set(usuario.get("labs_concluidos", []))

        lista_lab = set(capturadas.get(lab_id, []))
        ja_capturada = flag_id in lista_lab
        lista_lab.add(flag_id)
        capturadas[lab_id] = sorted(lista_lab)

        if not ja_capturada and lab_id in gabaritos_abertos:
            gab_set = set(flags_com_gabarito.get(lab_id, []))
            gab_set.add(flag_id)
            flags_com_gabarito[lab_id] = sorted(gab_set)

        # Combo arcade: acertos seguidos sem erro
        combo_atual = int(usuario.get("combo_atual", 0))
        melhor_combo = int(usuario.get("melhor_combo", 0))
        bonus_combo_total = int(usuario.get("bonus_combo_total", 0))
        bonus_combo_agora = 0
        if not ja_capturada:
            combo_atual += 1
            melhor_combo = max(melhor_combo, combo_atual)
            if combo_atual >= 5:
                bonus_combo_agora = 30
            elif combo_atual >= 3:
                bonus_combo_agora = 15
            bonus_combo_total += bonus_combo_agora

        usuario_tmp = dict(usuario)
        usuario_tmp["flags_capturadas"] = capturadas
        usuario_tmp["flags_com_gabarito"] = flags_com_gabarito
        usuario_tmp["bonus_combo_total"] = bonus_combo_total

        calc = self._recalcular_progresso(
            usuario_tmp,
            mapa_flags,
            mapa_trilhas,
            lab_id_alvo=lab_id,
            flag_id_alvo=flag_id,
            ja_capturada=ja_capturada,
            concluidos_antes=concluidos_antes,
        )

        labs_ok_set = set(calc["labs_concluidos"])
        acabou_de_concluir = (lab_id in labs_ok_set) and (lab_id not in concluidos_antes)

        if acabou_de_concluir and tempo_segundos and tempo_segundos > 0:
            anterior = tempos_labs.get(lab_id)
            if anterior is None or tempo_segundos < int(anterior):
                tempos_labs[lab_id] = int(tempo_segundos)

        # Missão do Dia (2× XP ao concluir o lab sorteado no dia)
        hoje = _agora().date().isoformat()
        missoes_ok = list(usuario.get("missao_diaria_concluida", []))
        bonus_diario_total = int(usuario.get("bonus_diario_total", 0))
        bonus_missao_hoje = 0
        if acabou_de_concluir and missao_diaria_lab_id and lab_id == missao_diaria_lab_id and hoje not in missoes_ok:
            missoes_ok.append(hoje)
            bonus_missao_hoje = int(calc["pontos_base_lab_atual"])
            bonus_diario_total += bonus_missao_hoje

        # First Blood (+50 XP para o 1º operador a concluir o lab no servidor)
        first_bloods = list(usuario.get("first_bloods", []))
        bonus_first_blood_total = int(usuario.get("bonus_first_blood_total", 0))
        eh_first_blood = False
        bonus_fb_agora = 0
        if acabou_de_concluir and lab_id not in first_bloods and not self._outro_usuario_concluiu_lab(lab_id, user_id):
            first_bloods.append(lab_id)
            eh_first_blood = True
            bonus_fb_agora = 50
            bonus_first_blood_total += bonus_fb_agora

        # Desafio Semanal
        semanais_ok = list(usuario.get("desafio_semanal_concluido", []))
        progresso_semanal = dict(usuario.get("progresso_semanal", {}))
        bonus_semanal_total = int(usuario.get("bonus_semanal_total", 0))
        bonus_semanal_agora = 0
        if acabou_de_concluir and desafio_semanal and desafio_semanal.get("semana"):
            chave_sem = str(desafio_semanal["semana"])
            abriu_gab_atual = lab_id in gabaritos_abertos
            conta_sem = True
            if desafio_semanal.get("somente_boss") and not is_boss_lab:
                conta_sem = False
            if desafio_semanal.get("sem_gabarito") and abriu_gab_atual:
                conta_sem = False
            if conta_sem:
                progresso_semanal[chave_sem] = int(progresso_semanal.get(chave_sem, 0)) + 1
                meta_sem = int(desafio_semanal.get("meta", 3))
                if progresso_semanal[chave_sem] >= meta_sem and chave_sem not in semanais_ok:
                    semanais_ok.append(chave_sem)
                    bonus_semanal_agora = int(desafio_semanal.get("bonus_xp", 200))
                    bonus_semanal_total += bonus_semanal_agora

        # Mission Debriefing Rank (S / A / B / C)
        notas_debriefing = dict(usuario.get("notas_debriefing", {}))
        debriefing: dict[str, Any] | None = None
        if acabou_de_concluir:
            abriu_gab_atual = lab_id in gabaritos_abertos
            qtd_dicas_atual = len(dicas_usadas.get(lab_id) or [])
            if abriu_gab_atual:
                rank = "C"
            elif qtd_dicas_atual >= 2:
                rank = "B"
            elif qtd_dicas_atual == 1:
                rank = "A"
            else:
                rank = "S"
            notas_debriefing[lab_id] = rank
            debriefing = {
                "rank": rank,
                "lab_id": lab_id,
                "tempo_segundos": int(tempo_segundos or 0),
                "dicas_usadas": qtd_dicas_atual,
                "abriu_gabarito": abriu_gab_atual,
                "pontos_base": int(calc["pontos_base_lab_atual"]),
                "pontos_flag": int(calc["pontos_flag_atual"]),
                "bonus_sem_spoiler": int(calc["bonus_lab_atual"]),
                "bonus_combo": bonus_combo_agora,
                "bonus_missao_diaria": bonus_missao_hoje,
                "bonus_semanal": bonus_semanal_agora,
                "bonus_first_blood": bonus_fb_agora,
                "first_blood": eh_first_blood,
                "combo_atual": combo_atual,
                "total_xp_lab": int(calc["pontos_base_lab_atual"])
                + int(calc["bonus_lab_atual"])
                + bonus_missao_hoje
                + bonus_semanal_agora
                + bonus_fb_agora
                + bonus_combo_agora,
            }

        campos_update: dict[str, Any] = {
            "flags_capturadas": capturadas,
            "flags_com_gabarito": flags_com_gabarito,
            "labs_sem_spoiler": calc["labs_sem_spoiler"],
            "labs_dica_parcial": calc["labs_dica_parcial"],
            "tempos_labs": tempos_labs,
            "labs_concluidos": calc["labs_concluidos"],
            "trilhas_concluidas": calc["trilhas_concluidas"],
            "nivel": calc["nivel"],
            "pontos": calc["total_pontos"] + bonus_missao_hoje + bonus_fb_agora + bonus_semanal_agora,
            "missao_diaria_concluida": missoes_ok,
            "bonus_diario_total": bonus_diario_total,
            "combo_atual": combo_atual,
            "melhor_combo": melhor_combo,
            "bonus_combo_total": bonus_combo_total,
            "first_bloods": first_bloods,
            "bonus_first_blood_total": bonus_first_blood_total,
            "desafio_semanal_concluido": semanais_ok,
            "progresso_semanal": progresso_semanal,
            "bonus_semanal_total": bonus_semanal_total,
            "notas_debriefing": notas_debriefing,
            "ultimo_lab_id": lab_id,
        }
        if not ja_capturada:
            campos_update.update(self._registrar_atividade_diaria(usuario))

        atualizado = self._atualizar_campos(user_id, campos_update)
        return {
            "usuario": self._sanitizar(atualizado),
            "ja_capturada": ja_capturada,
            "lab_concluido": lab_id in labs_ok_set,
            "acabou_de_concluir": acabou_de_concluir,
            "pontos_flag": calc["pontos_flag_atual"],
            "bonus_sem_spoiler": calc["bonus_lab_atual"],
            "bonus_missao_diaria": bonus_missao_hoje,
            "bonus_combo": bonus_combo_agora,
            "bonus_semanal": bonus_semanal_agora,
            "bonus_first_blood": bonus_fb_agora,
            "first_blood": eh_first_blood,
            "combo_atual": combo_atual,
            "debriefing": debriefing,
            "sem_spoiler": lab_id in set(calc["labs_sem_spoiler"]),
            "dica_parcial": lab_id in set(calc["labs_dica_parcial"]),
            "nivel_atual": calc["nivel"],
        }

    # --- Preferências, Favoritos, Write-ups, Quiz, Backup & Speedrun ---
    def atualizar_preferencias(
        self,
        user_id: str,
        titulo_equipado: str | None = None,
        modo_livre: bool | None = None,
        som_ativo: bool | None = None,
        modo_leitura_limpa: bool | None = None,
        ultimo_lab_id: str | None = None,
    ) -> dict[str, Any] | None:
        campos: dict[str, Any] = {}
        if titulo_equipado is not None:
            campos["titulo_equipado"] = titulo_equipado.strip()[:48]
        if modo_livre is not None:
            campos["modo_livre"] = bool(modo_livre)
        if som_ativo is not None:
            campos["som_ativo"] = bool(som_ativo)
        if modo_leitura_limpa is not None:
            campos["modo_leitura_limpa"] = bool(modo_leitura_limpa)
        if ultimo_lab_id is not None:
            campos["ultimo_lab_id"] = ultimo_lab_id.strip()[:80]
        if not campos:
            return self.obter(user_id)
        return self._sanitizar(self._atualizar_campos(user_id, campos))

    def alternar_favorito(self, user_id: str, lab_id: str) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None
        favs = list(usuario.get("favoritos", []))
        if lab_id in favs:
            favs = [f for f in favs if f != lab_id]
            adicionado = False
        else:
            if len(favs) < 200:
                favs.append(lab_id)
            adicionado = True
        atualizado = self._atualizar_campos(user_id, {"favoritos": favs})
        return {"usuario": self._sanitizar(atualizado), "favorito": adicionado}

    def salvar_writeup(self, user_id: str, lab_id: str, conteudo: str) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None
        writeups = dict(usuario.get("writeups", {}))
        texto = conteudo.strip()[:16000]
        if texto:
            writeups[lab_id] = texto
        else:
            writeups.pop(lab_id, None)
        return self._sanitizar(self._atualizar_campos(user_id, {"writeups": writeups}))

    def registrar_quiz(
        self,
        user_id: str,
        lab_id: str,
        quiz_id: str,
        mapa_flags: dict[str, list[dict[str, Any]]],
        mapa_trilhas: dict[str, list[str]] | None = None,
    ) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None
        quizzes_ok = dict(usuario.get("quizzes_concluidos", {}))
        atuais = set(quizzes_ok.get(lab_id, []))
        ja_respondido = quiz_id in atuais
        atuais.add(quiz_id)
        quizzes_ok[lab_id] = sorted(atuais)

        usuario_tmp = dict(usuario)
        usuario_tmp["quizzes_concluidos"] = quizzes_ok
        calc = self._recalcular_progresso(usuario_tmp, mapa_flags, mapa_trilhas)

        campos: dict[str, Any] = {
            "quizzes_concluidos": quizzes_ok,
            "pontos": calc["total_pontos"],
        }
        if not ja_respondido:
            campos.update(self._registrar_atividade_diaria(usuario))
        atualizado = self._atualizar_campos(user_id, campos)
        return {
            "usuario": self._sanitizar(atualizado),
            "ja_respondido": ja_respondido,
            "pontos_ganhos": 0 if ja_respondido else 25,
        }

    # --- Revisão Espaçada (SRS SM-2) & Exames / Certificados ---
    def registrar_erro_quiz(self, user_id: str, lab_id: str, quiz_id: str) -> dict[str, Any] | None:
        """Coloca automaticamente uma questão errada na fila prioritária de Flashcards SRS."""
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None
        card_id = f"{lab_id}::{quiz_id}"
        srs = dict(usuario.get("srs_cards", {}))
        atual = dict(
            srs.get(
                card_id,
                {"repeticoes": 0, "intervalo_dias": 0, "facilidade": 2.5, "erros": 0, "acertos": 0},
            )
        )
        atual["repeticoes"] = 0
        atual["intervalo_dias"] = 0
        atual["erros"] = int(atual.get("erros", 0)) + 1
        atual["proxima_revisao"] = _agora().date().isoformat()
        srs[card_id] = atual
        return self._sanitizar(self._atualizar_campos(user_id, {"srs_cards": srs}))

    def registrar_revisao_srs(
        self,
        user_id: str,
        card_id: str,
        qualidade: int,
        mapa_flags: dict[str, list[dict[str, Any]]],
        mapa_trilhas: dict[str, list[str]] | None = None,
    ) -> dict[str, Any] | None:
        """Aplica o algoritmo SM-2 (qualidade 0=Errei, 3=Difícil, 4=Bom, 5=Fácil) e concede +5 XP."""
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None
        q = max(0, min(5, int(qualidade)))
        srs = dict(usuario.get("srs_cards", {}))
        card = dict(
            srs.get(
                card_id,
                {"repeticoes": 0, "intervalo_dias": 0, "facilidade": 2.5, "erros": 0, "acertos": 0},
            )
        )
        reps = int(card.get("repeticoes", 0))
        intervalo = int(card.get("intervalo_dias", 0))
        ef = float(card.get("facilidade", 2.5))

        if q < 3:
            reps = 0
            intervalo = 1
            card["erros"] = int(card.get("erros", 0)) + 1
        else:
            if reps == 0:
                intervalo = 1
            elif reps == 1:
                intervalo = 6
            else:
                intervalo = max(1, round(intervalo * ef))
            reps += 1
            card["acertos"] = int(card.get("acertos", 0)) + 1

        ef = max(1.3, round(ef + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)), 2))
        hoje_dt = _agora().date()
        card["repeticoes"] = reps
        card["intervalo_dias"] = intervalo
        card["facilidade"] = ef
        card["ultima_revisao"] = hoje_dt.isoformat()
        card["proxima_revisao"] = (hoje_dt + timedelta(days=intervalo)).isoformat()
        srs[card_id] = card

        bonus_srs = int(usuario.get("bonus_srs_total", 0))
        ganho = 5 if q >= 3 else 0
        bonus_srs = min(bonus_srs + ganho, 5000)

        usuario_tmp = dict(usuario)
        usuario_tmp["bonus_srs_total"] = bonus_srs
        calc = self._recalcular_progresso(usuario_tmp, mapa_flags, mapa_trilhas)

        campos: dict[str, Any] = {
            "srs_cards": srs,
            "bonus_srs_total": bonus_srs,
            "pontos": calc["total_pontos"],
        }
        campos.update(self._registrar_atividade_diaria(usuario))
        atualizado = self._atualizar_campos(user_id, campos)
        return {
            "usuario": self._sanitizar(atualizado),
            "card": card,
            "pontos_ganhos": ganho,
        }

    def registrar_resultado_exame(
        self,
        user_id: str,
        carreira: dict[str, Any],
        acertos: int,
        total_questoes: int,
        nota_percentual: int,
        aprovado: bool,
        tempo_segundos: int,
        mapa_flags: dict[str, list[dict[str, Any]]],
        mapa_trilhas: dict[str, list[str]] | None = None,
    ) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None

        emitido_em = _agora_iso()
        historico = list(usuario.get("exames_historico", []))
        historico.insert(
            0,
            {
                "carreira_id": carreira["carreira_id"],
                "carreira_titulo": carreira["carreira_titulo"],
                "acertos": acertos,
                "total_questoes": total_questoes,
                "nota_percentual": nota_percentual,
                "aprovado": aprovado,
                "tempo_segundos": max(0, int(tempo_segundos)),
                "realizado_em": emitido_em,
            },
        )
        historico = historico[:40]

        certificados = list(usuario.get("certificados", []))
        bonus_exames_total = int(usuario.get("bonus_exames_total", 0))
        certificado_emitido: dict[str, Any] | None = None
        pontos_ganhos = 0

        if aprovado:
            ja_possui = next((c for c in certificados if c.get("carreira_id") == carreira["carreira_id"]), None)
            semente = f"amanhecer-cert|{user_id}|{carreira['carreira_id']}|{emitido_em}|{nota_percentual}"
            digest = hashlib.sha256(semente.encode("utf-8")).hexdigest().upper()
            codigo = f"AMNH-{digest[:4]}-{digest[4:8]}-{digest[8:12]}"
            novo_cert = {
                "codigo_verificacao": codigo,
                "sha256_assinatura": digest[:32],
                "carreira_id": carreira["carreira_id"],
                "carreira_titulo": carreira["carreira_titulo"],
                "badge": carreira.get("badge", "CERT"),
                "cor": carreira.get("cor", "#05D9E8"),
                "apelido": usuario.get("apelido", ""),
                "nota_percentual": nota_percentual,
                "acertos": acertos,
                "total_questoes": total_questoes,
                "emitido_em": emitido_em,
            }
            if ja_possui:
                # Atualiza se tirou nota maior, mantendo código anterior se preferível ou emitindo renovado
                if nota_percentual >= int(ja_possui.get("nota_percentual", 0)):
                    certificados = [
                        novo_cert if c.get("carreira_id") == carreira["carreira_id"] else c
                        for c in certificados
                    ]
                    certificado_emitido = novo_cert
                else:
                    certificado_emitido = ja_possui
            else:
                certificados.append(novo_cert)
                certificado_emitido = novo_cert
                pontos_ganhos = 300
                bonus_exames_total += pontos_ganhos

        usuario_tmp = dict(usuario)
        usuario_tmp["bonus_exames_total"] = bonus_exames_total
        calc = self._recalcular_progresso(usuario_tmp, mapa_flags, mapa_trilhas)

        campos: dict[str, Any] = {
            "exames_historico": historico,
            "certificados": certificados,
            "bonus_exames_total": bonus_exames_total,
            "pontos": calc["total_pontos"],
        }
        campos.update(self._registrar_atividade_diaria(usuario))
        atualizado = self._atualizar_campos(user_id, campos)
        return {
            "usuario": self._sanitizar(atualizado),
            "certificado": certificado_emitido,
            "pontos_ganhos": pontos_ganhos,
        }

    def verificar_certificado_por_codigo(self, codigo: str) -> dict[str, Any] | None:
        alvo = codigo.strip().upper()
        if not alvo:
            return None
        for u in self.listar():
            for cert in u.get("certificados") or []:
                if str(cert.get("codigo_verificacao", "")).upper() == alvo:
                    return {
                        "valido": True,
                        "certificado": cert,
                        "operador": u.get("apelido", ""),
                        "nivel": u.get("nivel", ""),
                    }
        return None

    def exportar_backup(self, user_id: str) -> dict[str, Any] | None:
        u = self.obter(user_id)
        if not u:
            return None
        return {
            "versao": "amanhecer-backup-v1",
            "exportado_em": _agora_iso(),
            "apelido": u.get("apelido", ""),
            "progresso": {
                "flags_capturadas": u.get("flags_capturadas", {}),
                "flags_com_gabarito": u.get("flags_com_gabarito", {}),
                "dicas_usadas": u.get("dicas_usadas", {}),
                "gabaritos_abertos": u.get("gabaritos_abertos", []),
                "labs_sem_spoiler": u.get("labs_sem_spoiler", []),
                "labs_dica_parcial": u.get("labs_dica_parcial", []),
                "tempos_labs": u.get("tempos_labs", {}),
                "writeups": u.get("writeups", {}),
                "quizzes_concluidos": u.get("quizzes_concluidos", {}),
                "atividade_diaria": u.get("atividade_diaria", {}),
                "streak_atual": u.get("streak_atual", 0),
                "melhor_streak": u.get("melhor_streak", 0),
                "ultimo_dia_ativo": u.get("ultimo_dia_ativo", ""),
                "titulo_equipado": u.get("titulo_equipado", ""),
                "modo_livre": u.get("modo_livre", False),
                "som_ativo": u.get("som_ativo", True),
                "modo_leitura_limpa": u.get("modo_leitura_limpa", False),
                "favoritos": u.get("favoritos", []),
                "notas_debriefing": u.get("notas_debriefing", {}),
                "certificados": u.get("certificados", []),
                "srs_cards": u.get("srs_cards", {}),
            },
        }

    def restaurar_backup(
        self,
        user_id: str,
        progresso: dict[str, Any],
        mapa_flags: dict[str, list[dict[str, Any]]],
        mapa_trilhas: dict[str, list[str]] | None = None,
    ) -> dict[str, Any] | None:
        if not isinstance(progresso, dict):
            raise ValueError("Estrutura de backup inválida.")
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None

        # Filtra apenas lab_ids e flag_ids existentes no catálogo oficial (anti-forja + limite de tamanho)
        flags_validas: dict[str, list[str]] = {}
        bruto_flags = progresso.get("flags_capturadas") or {}
        if isinstance(bruto_flags, dict):
            for lid, fids in list(bruto_flags.items())[:1000]:
                if lid in mapa_flags and isinstance(fids, list):
                    valid_set = {f["id"] for f in mapa_flags[lid]}
                    limpos = sorted({str(x) for x in fids[:20] if str(x) in valid_set})
                    if limpos:
                        flags_validas[lid] = limpos

        writeups_limpos: dict[str, str] = {}
        bruto_wu = progresso.get("writeups") or {}
        if isinstance(bruto_wu, dict):
            for lid, txt in list(bruto_wu.items())[:600]:
                if isinstance(lid, str) and lid in mapa_flags and isinstance(txt, str) and txt.strip():
                    writeups_limpos[lid[:80]] = txt.strip()[:16000]

        tempos_limpos: dict[str, int] = {}
        bruto_t = progresso.get("tempos_labs") or {}
        if isinstance(bruto_t, dict):
            for lid, seg in list(bruto_t.items())[:1000]:
                if lid in mapa_flags and isinstance(seg, (int, float)) and 0 < int(seg) <= 86400:
                    tempos_limpos[lid] = int(seg)

        favs_limpos: list[str] = []
        bruto_favs = progresso.get("favoritos") or []
        if isinstance(bruto_favs, list):
            favs_limpos = sorted({str(lid) for lid in bruto_favs[:200] if str(lid) in mapa_flags})

        notas_limpas: dict[str, str] = {}
        bruto_notas = progresso.get("notas_debriefing") or {}
        if isinstance(bruto_notas, dict):
            for lid, nota in list(bruto_notas.items())[:1000]:
                if lid in mapa_flags and nota in ("S", "A", "B", "C"):
                    notas_limpas[lid] = nota

        # Sanitiza gabaritos, dicas e quizzes contra lab_ids reais
        flags_gab_limpo: dict[str, list[str]] = {}
        bruto_fgab = progresso.get("flags_com_gabarito") or {}
        if isinstance(bruto_fgab, dict):
            for lid, fids in list(bruto_fgab.items())[:1000]:
                if lid in mapa_flags and isinstance(fids, list):
                    valid_set = {f["id"] for f in mapa_flags[lid]}
                    limpos = sorted({str(x) for x in fids[:20] if str(x) in valid_set})
                    if limpos:
                        flags_gab_limpo[lid] = limpos

        dicas_limpas: dict[str, list[int]] = {}
        bruto_dicas = progresso.get("dicas_usadas") or {}
        if isinstance(bruto_dicas, dict):
            for lid, idxs in list(bruto_dicas.items())[:1000]:
                if lid in mapa_flags and isinstance(idxs, list):
                    dicas_limpas[lid] = sorted({int(i) for i in idxs[:30] if isinstance(i, int) and 0 <= i <= 50})

        gabaritos_limpos = (
            sorted({str(x) for x in progresso.get("gabaritos_abertos", [])[:1000] if str(x) in mapa_flags})
            if isinstance(progresso.get("gabaritos_abertos"), list)
            else []
        )
        sem_spoiler_limpo = (
            sorted({str(x) for x in progresso.get("labs_sem_spoiler", [])[:1000] if str(x) in mapa_flags})
            if isinstance(progresso.get("labs_sem_spoiler"), list)
            else []
        )
        dica_parcial_limpo = (
            sorted({str(x) for x in progresso.get("labs_dica_parcial", [])[:1000] if str(x) in mapa_flags})
            if isinstance(progresso.get("labs_dica_parcial"), list)
            else []
        )
        quizzes_limpos: dict[str, list[str]] = {}
        bruto_q = progresso.get("quizzes_concluidos") or {}
        if isinstance(bruto_q, dict):
            for lid, qids in list(bruto_q.items())[:1000]:
                if lid in mapa_flags and isinstance(qids, list):
                    quizzes_limpos[lid] = sorted({str(q)[:64] for q in qids[:10] if isinstance(q, str)})

        usuario_tmp = dict(usuario)
        usuario_tmp["flags_capturadas"] = flags_validas
        usuario_tmp["flags_com_gabarito"] = flags_gab_limpo
        usuario_tmp["dicas_usadas"] = dicas_limpas
        usuario_tmp["gabaritos_abertos"] = gabaritos_limpos
        usuario_tmp["labs_sem_spoiler"] = sem_spoiler_limpo
        usuario_tmp["labs_dica_parcial"] = dica_parcial_limpo
        usuario_tmp["quizzes_concluidos"] = quizzes_limpos

        calc = self._recalcular_progresso(usuario_tmp, mapa_flags, mapa_trilhas, concluidos_antes=set())

        campos = {
            "flags_capturadas": flags_validas,
            "flags_com_gabarito": flags_gab_limpo,
            "dicas_usadas": dicas_limpas,
            "gabaritos_abertos": gabaritos_limpos,
            "labs_sem_spoiler": calc["labs_sem_spoiler"],
            "labs_dica_parcial": calc["labs_dica_parcial"],
            "tempos_labs": tempos_limpos,
            "writeups": writeups_limpos,
            "quizzes_concluidos": quizzes_limpos,
            "favoritos": favs_limpos,
            "notas_debriefing": notas_limpas,
            "atividade_diaria": progresso.get("atividade_diaria") if isinstance(progresso.get("atividade_diaria"), dict) else usuario.get("atividade_diaria", {}),
            "streak_atual": max(0, min(3650, int(progresso.get("streak_atual", usuario.get("streak_atual", 0))))),
            "melhor_streak": max(0, min(3650, int(progresso.get("melhor_streak", usuario.get("melhor_streak", 0))))),
            "ultimo_dia_ativo": str(progresso.get("ultimo_dia_ativo", usuario.get("ultimo_dia_ativo", "")))[:16],
            "titulo_equipado": str(progresso.get("titulo_equipado", ""))[:48],
            "modo_livre": bool(progresso.get("modo_livre", False)),
            "som_ativo": bool(progresso.get("som_ativo", True)),
            "modo_leitura_limpa": bool(progresso.get("modo_leitura_limpa", False)),
            "labs_concluidos": calc["labs_concluidos"],
            "trilhas_concluidas": calc["trilhas_concluidas"],
            "nivel": calc["nivel"],
            "pontos": calc["total_pontos"],
        }
        return self._sanitizar(self._atualizar_campos(user_id, campos))

    def listar_speedrun_bosses(self, boss_labs: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Retorna recordes de tempo por Boss lab entre todos os usuários cadastrados."""
        usuarios = self.listar()
        recordes: list[dict[str, Any]] = []
        for b in boss_labs:
            bid = b["id"]
            entradas = []
            for u in usuarios:
                seg = (u.get("tempos_labs") or {}).get(bid)
                if isinstance(seg, (int, float)) and int(seg) > 0:
                    entradas.append(
                        {
                            "apelido": u.get("apelido", ""),
                            "titulo_equipado": u.get("titulo_equipado", ""),
                            "segundos": int(seg),
                        }
                    )
            if entradas:
                entradas.sort(key=lambda x: x["segundos"])
                recordes.append(
                    {
                        "lab_id": bid,
                        "codigo": b.get("codigo", ""),
                        "titulo": b.get("titulo", bid),
                        "equipe": b.get("equipe", "red"),
                        "top": entradas[:3],
                    }
                )
        return recordes
