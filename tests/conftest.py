import os
import re
import tempfile
from datetime import datetime, timedelta, timezone

import pytest

_TMP = tempfile.mkdtemp(prefix="ec-testes-")
os.environ["EC_DATABASE_URL"] = f"sqlite:///{_TMP}/teste.db"
os.environ["EC_FOTOS_DIR"] = os.path.join(_TMP, "fotos")
os.environ["EC_MODO_DEMO"] = "true"

from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Loja, Motorista  # noqa: E402

JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 200
SAC = {"X-SAC-Token": "sac-demo"}
ENDERECO = (-23.5587, -46.7317)  # Poli-USP


@pytest.fixture(autouse=True)
def banco_limpo():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.add_all([
        Loja(nome="Loja A", api_key="loja-a"),
        Loja(nome="Loja B", api_key="loja-b"),
        Motorista(nome="Carlos", token="mot-1"),
        Motorista(nome="Renata", token="mot-2"),
    ])
    db.commit()
    db.close()
    yield


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def agora_iso(delta_min: float = 0) -> str:
    return (datetime.now(timezone.utc) + timedelta(minutes=delta_min)).isoformat()


def criar_pedido(client, loja_key="loja-a", lat=ENDERECO[0], lon=ENDERECO[1], janela_horas=(-1, 3), tel="11987650001"):
    agora = datetime.now(timezone.utc)
    r = client.post(
        "/api/v1/pedidos",
        headers={"X-API-Key": loja_key},
        json={
            "codigo_loja": "L-1",
            "cliente_nome": "Ana Souza",
            "cliente_telefone": tel,
            "endereco": "Av. Prof. Luciano Gualberto, 380",
            "latitude": lat,
            "longitude": lon,
            "janela_inicio": (agora + timedelta(hours=janela_horas[0])).isoformat(),
            "janela_fim": (agora + timedelta(hours=janela_horas[1])).isoformat(),
        },
    )
    assert r.status_code == 201, r.text
    return r.json()["codigo"]


def montar_e_iniciar_rota(client, codigos, motorista_id=1, token="mot-1", codigo_rota="R1"):
    r = client.post("/api/sac/rotas", headers=SAC, json={"codigo": codigo_rota, "motorista_id": motorista_id, "pedidos": codigos})
    assert r.status_code == 201, r.text
    rota_id = r.json()["id"]
    r = client.post(f"/api/motorista/rotas/{rota_id}/iniciar", headers={"X-Motorista-Token": token})
    assert r.status_code == 200, r.text
    return rota_id


def pin_do_cliente(client, codigo, tel="0001") -> str:
    msgs = client.get(f"/api/dev/mensagens/{codigo}", params={"tel": tel}).json()
    for m in reversed(msgs):
        achado = re.search(r"PIN de entrega: (\d{4})", m["mensagem"])
        if achado:
            return achado.group(1)
    raise AssertionError("PIN não encontrado nas mensagens")


def enviar_baixa(client, codigo, tipo="ENTREGA", lat=ENDERECO[0], lon=ENDERECO[1], precisao=15, pin=None,
                 foto=JPEG, capturado=None, token="mot-1"):
    data = {
        "tipo": tipo,
        "latitude": str(lat),
        "longitude": str(lon),
        "precisao_m": str(precisao),
        "capturado_em": capturado or agora_iso(),
    }
    if pin is not None:
        data["pin"] = pin
    files = {"foto": ("foto.jpg", foto, "image/jpeg")} if foto is not None else None
    return client.post(f"/api/motorista/pedidos/{codigo}/baixa", headers={"X-Motorista-Token": token}, data=data, files=files)
