"""
Suíte automatizada de testes da API Amanhecer Labs (FastAPI + UserRepository isolado).
Executa sem depender de MongoDB nem de containers Docker ativos.
"""

from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

PLATAFORMA_DIR = Path(__file__).resolve().parent.parent
if str(PLATAFORMA_DIR) not in sys.path:
    sys.path.insert(0, str(PLATAFORMA_DIR))

from app import main as main_mod
from app.db import UserRepository


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Fornece TestClient isolado em diretório temporário com JSON local e rate limiter limpo."""
    monkeypatch.setattr(UserRepository, "_conectar_mongo", lambda self: None)
    repo = UserRepository(data_dir=tmp_path, mongo_uri="mongodb://127.0.0.1:1")
    monkeypatch.setattr(main_mod, "repo_usuarios", repo)
    monkeypatch.setattr(main_mod, "parar_todos_labs_standby", lambda: [])
    monkeypatch.setattr(main_mod, "listar_status_todos_containers", lambda: [])
    monkeypatch.delenv("DISABLE_RATE_LIMIT", raising=False)
    main_mod.rate_limiter.reset()
    with TestClient(main_mod.app) as c:
        yield c
    main_mod.rate_limiter.reset()


def _registrar_usuario(client: TestClient, apelido: str = "agente_qa", email: str = "qa@amanhecer.local"):
    resp = client.post(
        "/api/auth/register",
        json={"apelido": apelido, "email": email, "senha": "SenhaForte123!"},
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return data["usuario"], {"Authorization": f"Bearer {data['token']}"}


def test_catalogo_integridade_basica(client: TestClient):
    resp = client.get("/api/catalogo")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["trilhas"]) >= 59
    assert len(data["labs"]) >= 438
    assert len(data["carreiras"]) >= 4
    assert data["missao_diaria"] is not None
    assert data["desafio_semanal"] is not None
    assert data["desafio_semanal"]["meta"] >= 1


def test_auth_registro_login_recuperacao_e_me(client: TestClient):
    user, headers = _registrar_usuario(client)

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["usuario"]["id"] == user["id"]

    bad_login = client.post("/api/auth/login", json={"identificador": "agente_qa", "senha": "errada"})
    assert bad_login.status_code == 401

    ok_login = client.post("/api/auth/login", json={"identificador": "agente_qa", "senha": "SenhaForte123!"})
    assert ok_login.status_code == 200
    assert ok_login.json()["token"]

    forgot = client.post("/api/auth/forgot-password", json={"identificador": "agente_qa"})
    assert forgot.status_code == 200
    codigo = forgot.json()["codigo_local"]
    assert len(codigo) == 6

    reset = client.post(
        "/api/auth/reset-password",
        json={"identificador": "agente_qa", "codigo": codigo, "nova_senha": "NovaSenha456!"},
    )
    assert reset.status_code == 200

    relogin = client.post("/api/auth/login", json={"identificador": "agente_qa", "senha": "NovaSenha456!"})
    assert relogin.status_code == 200


def test_rate_limit_login_retorna_429(client: TestClient):
    _registrar_usuario(client, apelido="alvo_rl", email="rl@amanhecer.local")
    status_codes = []
    for _ in range(12):
        r = client.post("/api/auth/login", json={"identificador": "alvo_rl", "senha": "wrong"})
        status_codes.append(r.status_code)
    assert 429 in status_codes


def test_submeter_flag_combo_debriefing_first_blood(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    user, headers = _registrar_usuario(client, apelido="operador_s", email="ops@amanhecer.local")
    uid = user["id"]

    cat = client.get("/api/catalogo").json()
    lab_inicial = next(l for l in cat["labs"] if l["trilha_id"] == cat["trilhas"][0]["id"] and len(l["flags"]) >= 2)
    lid = lab_inicial["id"]
    f1, f2 = lab_inicial["flags"][0]["id"], lab_inicial["flags"][1]["id"]

    fake_flags = {
        lid: [
            {"id": f1, "titulo": "F1", "pontos": 50, "sha256": hashlib.sha256(b"FLAG{teste_1}").hexdigest()},
            {"id": f2, "titulo": "F2", "pontos": 50, "sha256": hashlib.sha256(b"FLAG{teste_2}").hexdigest()},
        ]
    }
    monkeypatch.setattr(main_mod, "mapa_flags_todos_labs", lambda: fake_flags)

    # Tentativa errada zera combo
    err = client.post(
        f"/api/usuarios/{uid}/submeter-flag",
        headers=headers,
        json={"lab_id": lid, "flag_id": f1, "valor": "FLAG{errada}"},
    )
    assert err.status_code == 200
    assert err.json()["correta"] is False
    assert err.json()["combo_atual"] == 0

    # Primeira flag correta
    ok1 = client.post(
        f"/api/usuarios/{uid}/submeter-flag",
        headers=headers,
        json={"lab_id": lid, "flag_id": f1, "valor": "FLAG{teste_1}"},
    )
    assert ok1.status_code == 200
    d1 = ok1.json()
    assert d1["correta"] is True
    assert d1["combo_atual"] == 1
    assert d1["acabou_de_concluir"] is False

    # Segunda flag conclui lab sem dicas -> Rank S + First Blood
    ok2 = client.post(
        f"/api/usuarios/{uid}/submeter-flag",
        headers=headers,
        json={"lab_id": lid, "flag_id": f2, "valor": "FLAG{teste_2}", "tempo_segundos": 120},
    )
    assert ok2.status_code == 200
    d2 = ok2.json()
    assert d2["correta"] is True
    assert d2["acabou_de_concluir"] is True
    assert d2["first_blood"] is True
    assert d2["bonus_first_blood"] == 50
    assert d2["debriefing"] is not None
    assert d2["debriefing"]["rank"] == "S"
    assert d2["usuario"]["notas_debriefing"][lid] == "S"


def test_favoritos_preferencias_writeup_e_backup_antiforja(client: TestClient):
    user, headers = _registrar_usuario(client, apelido="fav_tester", email="fav@amanhecer.local")
    uid = user["id"]
    cat = client.get("/api/catalogo").json()
    lid = cat["labs"][0]["id"]

    # Preferência modo leitura limpa
    pref = client.put(
        f"/api/usuarios/{uid}/preferencias",
        headers=headers,
        json={"modo_leitura_limpa": True, "modo_livre": True, "som_ativo": False},
    )
    assert pref.status_code == 200
    assert pref.json()["usuario"]["modo_leitura_limpa"] is True
    assert pref.json()["usuario"]["modo_livre"] is True

    # Toggle favorito
    fav1 = client.post(f"/api/usuarios/{uid}/favoritos/{lid}", headers=headers)
    assert fav1.status_code == 200
    assert fav1.json()["favorito"] is True
    assert lid in fav1.json()["usuario"]["favoritos"]

    fav2 = client.post(f"/api/usuarios/{uid}/favoritos/{lid}", headers=headers)
    assert fav2.status_code == 200
    assert fav2.json()["favorito"] is False

    # Write-up
    wu = client.put(
        f"/api/usuarios/{uid}/writeup/{lid}",
        headers=headers,
        json={"conteudo": "# Relatório\nEvidência coletada com curl."},
    )
    assert wu.status_code == 200
    assert lid in wu.json()["usuario"]["writeups"]

    # Backup + restauração anti-forja (ignora lab/flag inexistente)
    bk = client.get(f"/api/usuarios/{uid}/backup", headers=headers)
    assert bk.status_code == 200
    progresso = bk.json()["progresso"]
    progresso["flags_capturadas"]["lab-forjado-999"] = ["flag-falsa"]
    rest = client.post(
        f"/api/usuarios/{uid}/restaurar-backup",
        headers=headers,
        json={"progresso": progresso},
    )
    assert rest.status_code == 200
    assert "lab-forjado-999" not in rest.json()["usuario"]["flags_capturadas"]


def test_diagnostico_rede_e_speedrun(client: TestClient):
    diag = client.get("/api/diagnostico-rede")
    assert diag.status_code == 200
    body = diag.json()
    assert "host_kali" in body
    assert "comando_kali" in body
    assert isinstance(body["alvos"], list) and len(body["alvos"]) >= 3
    assert isinstance(body["checklist"], list) and len(body["checklist"]) >= 3

    sr = client.get("/api/ranking/speedrun")
    assert sr.status_code == 200
    assert "bosses" in sr.json()


def test_frameworks_exame_certificado_e_flashcards_srs(client: TestClient):
    user, headers = _registrar_usuario(client, apelido="cert_tester", email="cert@amanhecer.local")
    uid = user["id"]

    cat = client.get("/api/catalogo").json()
    fw = cat.get("frameworks_catalogo") or {}
    assert len(fw.get("mitre", [])) >= 8
    assert len(fw.get("owasp", [])) >= 6
    assert len(fw.get("certificacoes", [])) >= 5

    # Inicia exame de carreira
    carreira_id = cat["carreiras"][0]["id"]
    init = client.post(
        f"/api/usuarios/{uid}/exames/iniciar",
        headers=headers,
        json={"carreira_id": carreira_id, "qtd_questoes": 6},
    )
    assert init.status_code == 200
    exame = init.json()
    exam_id = exame["exam_id"]
    assert len(exame["questoes"]) == 6

    # Simula respostas corretas olhando gabarito interno da sessão de teste
    sess = main_mod._EXAMES_ATIVOS[exam_id]
    respostas = {q["card_id"]: q["resposta_correta"] for q in sess["gabarito_interno"]}
    sub = client.post(
        f"/api/usuarios/{uid}/exames/{exam_id}/submeter",
        headers=headers,
        json={"respostas": respostas},
    )
    assert sub.status_code == 200
    res_exame = sub.json()
    assert res_exame["aprovado"] is True
    assert res_exame["nota_percentual"] == 100
    assert res_exame["pontos_ganhos"] == 300
    cert = res_exame["certificado"]
    assert cert is not None
    assert cert["codigo_verificacao"].startswith("AMNH-")

    # Verifica certificado por código público
    ver = client.get(f"/api/certificados/verificar/{cert['codigo_verificacao']}")
    assert ver.status_code == 200
    assert ver.json()["valido"] is True
    assert ver.json()["operador"] == "cert_tester"

    # Flashcards SRS SM-2
    fc = client.get(f"/api/usuarios/{uid}/flashcards", headers=headers)
    assert fc.status_code == 200
    deck = fc.json()
    assert deck["total_banco"] >= 50
    assert len(deck["cards"]) >= 1

    card_id = deck["cards"][0]["card_id"]
    rev = client.post(
        f"/api/usuarios/{uid}/flashcards/revisar",
        headers=headers,
        json={"card_id": card_id, "qualidade": 4},
    )
    assert rev.status_code == 200
    assert rev.json()["pontos_ganhos"] == 5
    assert rev.json()["card"]["intervalo_dias"] == 1


def test_plano_estudo_adaptativo_e_reset_lab(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    user, headers = _registrar_usuario(client, apelido="mentor_qa", email="mentor@amanhecer.local")
    uid = user["id"]

    plano = client.get(f"/api/usuarios/{uid}/plano-estudo?certificacao=BTL1", headers=headers)
    assert plano.status_code == 200
    body = plano.json()
    assert body["certificacao_alvo"] == "BTL1"
    assert len(body["certificacoes_prontidao"]) >= 8
    assert len(body["pontos_fracos"]) >= 1
    assert len(body["proximos_labs"]) >= 1
    assert "distribuicao_notas" in body["analytics"]

    # Testa endpoint de reset limpo (mockando Docker SDK)
    monkeypatch.setattr(
        main_mod,
        "resetar_lab_limpo",
        lambda lab_id, titulo, nomes: {"acao": "resetar", "lab_ativo_id": lab_id, "todos_ativos": True, "containers": []},
    )
    monkeypatch.setattr(
        main_mod,
        "status_containers",
        lambda nomes, lab_id=None: {"disponivel": True, "todos_ativos": True, "este_lab_ativo": True, "containers": []},
    )
    cat = client.get("/api/catalogo").json()
    lid = cat["labs"][0]["id"]
    res = client.post(f"/api/labs/{lid}/resetar", headers=headers)
    assert res.status_code == 200
    assert res.json()["acao"] == "resetar"


def test_sessoes_multiplas_expiracao_e_logout(client: TestClient):
    user, headers_reg = _registrar_usuario(client, apelido="sess_qa", email="sess@amanhecer.local")
    uid = user["id"]

    # Segundo login gera sessão independente sem invalidar a primeira
    login2 = client.post("/api/auth/login", json={"identificador": "sess_qa", "senha": "SenhaForte123!"})
    assert login2.status_code == 200
    tok2 = login2.json()["token"]
    assert login2.json()["expira_em"]
    headers_2 = {"Authorization": f"Bearer {tok2}"}

    me1 = client.get("/api/auth/me", headers=headers_reg)
    me2 = client.get("/api/auth/me", headers=headers_2)
    assert me1.status_code == 200 and me2.status_code == 200
    assert me1.json()["sessao"]["sessoes_ativas"] == 2
    assert me1.json()["sessao"]["ttl_horas"] == 72

    # Nenhum hash ou token de sessão deve vazar no payload sanitizado
    assert "sessoes" not in me1.json()["usuario"]
    assert "session_token" not in me1.json()["usuario"]

    # Logout da sessão 1 invalida apenas a sessão 1
    out1 = client.post("/api/auth/logout", headers=headers_reg)
    assert out1.status_code == 200 and out1.json()["revogada"] is True
    assert client.get("/api/auth/me", headers=headers_reg).status_code == 401
    assert client.get("/api/auth/me", headers=headers_2).status_code == 200

    # Sessão expirada retorna 401 e é podada automaticamente
    raw_doc = main_mod.repo_usuarios._obter_bruto_por_id(uid)
    sess_exp = list(raw_doc["sessoes"])
    sess_exp[0]["expira_em"] = "2020-01-01T00:00:00+00:00"
    main_mod.repo_usuarios._atualizar_campos(uid, {"sessoes": sess_exp})
    assert client.get("/api/auth/me", headers=headers_2).status_code == 401
    assert main_mod.repo_usuarios._obter_bruto_por_id(uid)["sessoes"] == []

    # Novo login + logout-all invalida todas as sessões ativas
    tok3 = client.post("/api/auth/login", json={"identificador": "sess_qa", "senha": "SenhaForte123!"}).json()["token"]
    tok4 = client.post("/api/auth/login", json={"identificador": "sess_qa", "senha": "SenhaForte123!"}).json()["token"]
    out_all = client.post("/api/auth/logout-all", headers={"Authorization": f"Bearer {tok3}"})
    assert out_all.status_code == 200 and out_all.json()["sessoes_revogadas"] == 2
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {tok3}"}).status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {tok4}"}).status_code == 401


def test_cyber_range_multi_container_e_status_por_no(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    cat = client.get("/api/catalogo").json()
    ranges = [l for l in cat["labs"] if l.get("como_rodar", {}).get("multi_container")]
    assert len(ranges) >= 6
    boss_3nos = next(l for l in ranges if l["id"] == "purple-482-range-operacao-3nos-boss")
    assert len(boss_3nos["como_rodar"]["containers"]) == 3
    assert len(boss_3nos["como_rodar"]["portas"]) == 4

    # Verifica que _verificar_servicos_lab sonda cada nó usando seu próprio alvo_host
    hosts_sondados: list[tuple[str, int]] = []

    def fake_probe(porta: int, host: str = "127.0.0.1", timeout: float = 0.25) -> bool:
        hosts_sondados.append((host, porta))
        return True

    monkeypatch.setattr(main_mod, "_checar_porta_local", fake_probe)
    monkeypatch.setattr(
        main_mod,
        "status_containers",
        lambda nomes, lab_id=None: {
            "disponivel": True,
            "todos_ativos": True,
            "este_lab_ativo": True,
            "containers": [{"nome": n, "status": "online", "ativo": True} for n in nomes],
        },
    )
    st = client.get("/api/labs/purple-482-range-operacao-3nos-boss/status")
    assert st.status_code == 200
    body = st.json()
    assert body["multi_container"] is True
    assert len(body["servicos"]) == 4
    assert all(s["ativo"] is True and s.get("destino_kali") for s in body["servicos"])
    portas_sondadas = {p for _, p in hosts_sondados}
    assert portas_sondadas == {2222, 8088, 8087, 8089}




