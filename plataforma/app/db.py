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
            "ultimo_lab_id": "",
            "writeups": {},
            "quizzes_concluidos": {},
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
        antes = concluidos_antes if concluidos_antes is not None else set(usuario.get("labs_concluidos", []))

        total_pontos = bonus_diario_total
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

    def registrar_flag(
        self,
        user_id: str,
        lab_id: str,
        flag_id: str,
        mapa_flags: dict[str, list[dict[str, Any]]],
        mapa_trilhas: dict[str, list[str]] | None = None,
        tempo_segundos: int | None = None,
        missao_diaria_lab_id: str | None = None,
    ) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None

        capturadas = dict(usuario.get("flags_capturadas", {}))
        flags_com_gabarito = dict(usuario.get("flags_com_gabarito", {}))
        gabaritos_abertos = set(usuario.get("gabaritos_abertos", []))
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

        usuario_tmp = dict(usuario)
        usuario_tmp["flags_capturadas"] = capturadas
        usuario_tmp["flags_com_gabarito"] = flags_com_gabarito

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

        campos_update: dict[str, Any] = {
            "flags_capturadas": capturadas,
            "flags_com_gabarito": flags_com_gabarito,
            "labs_sem_spoiler": calc["labs_sem_spoiler"],
            "labs_dica_parcial": calc["labs_dica_parcial"],
            "tempos_labs": tempos_labs,
            "labs_concluidos": calc["labs_concluidos"],
            "trilhas_concluidas": calc["trilhas_concluidas"],
            "nivel": calc["nivel"],
            "pontos": calc["total_pontos"] + bonus_missao_hoje,
            "missao_diaria_concluida": missoes_ok,
            "bonus_diario_total": bonus_diario_total,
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
            "sem_spoiler": lab_id in set(calc["labs_sem_spoiler"]),
            "dica_parcial": lab_id in set(calc["labs_dica_parcial"]),
            "nivel_atual": calc["nivel"],
        }

    # --- Preferências, Write-ups, Quiz, Backup & Speedrun ---
    def atualizar_preferencias(
        self,
        user_id: str,
        titulo_equipado: str | None = None,
        modo_livre: bool | None = None,
        som_ativo: bool | None = None,
        ultimo_lab_id: str | None = None,
    ) -> dict[str, Any] | None:
        campos: dict[str, Any] = {}
        if titulo_equipado is not None:
            campos["titulo_equipado"] = titulo_equipado.strip()[:48]
        if modo_livre is not None:
            campos["modo_livre"] = bool(modo_livre)
        if som_ativo is not None:
            campos["som_ativo"] = bool(som_ativo)
        if ultimo_lab_id is not None:
            campos["ultimo_lab_id"] = ultimo_lab_id.strip()[:80]
        if not campos:
            return self.obter(user_id)
        return self._sanitizar(self._atualizar_campos(user_id, campos))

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
            },
        }

    def restaurar_backup(
        self,
        user_id: str,
        progresso: dict[str, Any],
        mapa_flags: dict[str, list[dict[str, Any]]],
        mapa_trilhas: dict[str, list[str]] | None = None,
    ) -> dict[str, Any] | None:
        usuario = self._obter_bruto_por_id(user_id)
        if not usuario:
            return None

        # Filtra apenas lab_ids e flag_ids existentes no catálogo oficial (anti-forja)
        flags_validas: dict[str, list[str]] = {}
        bruto_flags = progresso.get("flags_capturadas") or {}
        if isinstance(bruto_flags, dict):
            for lid, fids in bruto_flags.items():
                if lid in mapa_flags and isinstance(fids, list):
                    valid_set = {f["id"] for f in mapa_flags[lid]}
                    limpos = sorted({str(x) for x in fids if str(x) in valid_set})
                    if limpos:
                        flags_validas[lid] = limpos

        writeups_limpos: dict[str, str] = {}
        bruto_wu = progresso.get("writeups") or {}
        if isinstance(bruto_wu, dict):
            for lid, txt in bruto_wu.items():
                if isinstance(lid, str) and isinstance(txt, str) and txt.strip():
                    writeups_limpos[lid[:80]] = txt.strip()[:16000]

        tempos_limpos: dict[str, int] = {}
        bruto_t = progresso.get("tempos_labs") or {}
        if isinstance(bruto_t, dict):
            for lid, seg in bruto_t.items():
                if lid in mapa_flags and isinstance(seg, (int, float)) and 0 < int(seg) <= 86400:
                    tempos_limpos[lid] = int(seg)

        usuario_tmp = dict(usuario)
        usuario_tmp["flags_capturadas"] = flags_validas
        usuario_tmp["flags_com_gabarito"] = progresso.get("flags_com_gabarito") if isinstance(progresso.get("flags_com_gabarito"), dict) else {}
        usuario_tmp["dicas_usadas"] = progresso.get("dicas_usadas") if isinstance(progresso.get("dicas_usadas"), dict) else {}
        usuario_tmp["gabaritos_abertos"] = progresso.get("gabaritos_abertos") if isinstance(progresso.get("gabaritos_abertos"), list) else []
        usuario_tmp["labs_sem_spoiler"] = progresso.get("labs_sem_spoiler") if isinstance(progresso.get("labs_sem_spoiler"), list) else []
        usuario_tmp["labs_dica_parcial"] = progresso.get("labs_dica_parcial") if isinstance(progresso.get("labs_dica_parcial"), list) else []
        usuario_tmp["quizzes_concluidos"] = progresso.get("quizzes_concluidos") if isinstance(progresso.get("quizzes_concluidos"), dict) else {}

        calc = self._recalcular_progresso(usuario_tmp, mapa_flags, mapa_trilhas, concluidos_antes=set())

        campos = {
            "flags_capturadas": flags_validas,
            "flags_com_gabarito": usuario_tmp["flags_com_gabarito"],
            "dicas_usadas": usuario_tmp["dicas_usadas"],
            "gabaritos_abertos": usuario_tmp["gabaritos_abertos"],
            "labs_sem_spoiler": calc["labs_sem_spoiler"],
            "labs_dica_parcial": calc["labs_dica_parcial"],
            "tempos_labs": tempos_limpos,
            "writeups": writeups_limpos,
            "quizzes_concluidos": usuario_tmp["quizzes_concluidos"],
            "atividade_diaria": progresso.get("atividade_diaria") if isinstance(progresso.get("atividade_diaria"), dict) else usuario.get("atividade_diaria", {}),
            "streak_atual": int(progresso.get("streak_atual", usuario.get("streak_atual", 0))),
            "melhor_streak": int(progresso.get("melhor_streak", usuario.get("melhor_streak", 0))),
            "ultimo_dia_ativo": str(progresso.get("ultimo_dia_ativo", usuario.get("ultimo_dia_ativo", "")))[:16],
            "titulo_equipado": str(progresso.get("titulo_equipado", ""))[:48],
            "modo_livre": bool(progresso.get("modo_livre", False)),
            "som_ativo": bool(progresso.get("som_ativo", True)),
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
