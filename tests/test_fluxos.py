"""Fluxos ponta a ponta: lojas, cliente, SAC, atraso, KPIs e LGPD."""

import os
from datetime import timedelta

from app.config import settings
from app.database import SessionLocal, agora
from app.models import Notificacao, Pedido, Rota, Tentativa
from app.services.excecoes import avaliar_atrasos
from app.services.retencao import aplicar_retencao

from .conftest import SAC, criar_pedido, enviar_baixa, montar_e_iniciar_rota, pin_do_cliente


def test_loja_acompanha_por_eventos_e_nao_ve_pedido_de_outra(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    enviar_baixa(client, cod, pin=pin_do_cliente(client, cod))

    ev = client.get("/api/v1/eventos", headers={"X-API-Key": "loja-a"}).json()
    assert [e["status"] for e in ev["eventos"]] == ["EM_ROTA", "ENTREGUE"]
    novos = client.get("/api/v1/eventos", params={"desde_id": ev["ultimo_id"]}, headers={"X-API-Key": "loja-a"}).json()
    assert novos["eventos"] == []

    st = client.get(f"/api/v1/pedidos/{cod}", headers={"X-API-Key": "loja-a"}).json()
    assert st["status"] == "ENTREGUE" and st["tentativas"][0]["pin_confirmado"] is True
    assert "latitude" not in st["tentativas"][0]  # loja não recebe GPS

    assert client.get(f"/api/v1/pedidos/{cod}", headers={"X-API-Key": "loja-b"}).status_code == 404
    assert client.get(f"/api/v1/pedidos/{cod}", headers={"X-API-Key": "errada"}).status_code == 401


def test_validacao_do_pedido_da_loja(client):
    r = client.post("/api/v1/pedidos", headers={"X-API-Key": "loja-a"}, json={
        "cliente_nome": "X", "cliente_telefone": "123", "endereco": "abc",
        "latitude": 200, "longitude": 0, "janela_inicio": "2026-11-03T10:00:00", "janela_fim": "2026-11-03T09:00:00",
    })
    assert r.status_code == 422


def test_motorista_nao_ve_telefone_nem_pin(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    rota = client.get("/api/motorista/rota", headers={"X-Motorista-Token": "mot-1"}).json()
    parada = rota["paradas"][0]
    assert "cliente_telefone" not in parada and "pin" not in str(parada).lower().replace("pin_bloqueado", "")
    assert parada["cliente_nome"] == "Ana"


def test_contestacao_do_cliente_chega_ao_sac_e_entra_nos_kpis(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    enviar_baixa(client, cod, pin=pin_do_cliente(client, cod))

    assert client.get(f"/api/rastreio/{cod}", params={"tel": "9999"}).status_code == 404
    rastreio = client.get(f"/api/rastreio/{cod}", params={"tel": "0001"}).json()
    assert rastreio["status"] == "ENTREGUE" and rastreio["historico"][0]["pin_confirmado"]

    r = client.post(f"/api/rastreio/{cod}/contestar", json={"tel": "0001", "motivo": "Não recebi o produto"})
    assert r.status_code == 201
    assert client.post(f"/api/rastreio/{cod}/contestar", json={"tel": "0001", "motivo": "De novo aqui"}).status_code == 409

    ocs = client.get("/api/sac/ocorrencias", headers=SAC).json()
    assert ocs[0]["tipo"] == "CONTESTACAO"
    detalhe = client.get(f"/api/sac/pedidos/{cod}", headers=SAC).json()
    t_id = detalhe["tentativas"][0]["id"]
    assert client.get(f"/api/sac/fotos/{t_id}", params={"token": "sac-demo"}).status_code == 200
    assert client.get(f"/api/sac/fotos/{t_id}").status_code == 401

    r = client.post(f"/api/sac/ocorrencias/{ocs[0]['id']}/resolver", headers=SAC,
                    json={"resolucao": "Foto e PIN confirmam a entrega; produto com o porteiro."})
    assert r.status_code == 200
    k = client.get("/api/sac/kpis", headers=SAC).json()
    assert k["entregues"] == 1 and k["contestacoes"] == 1
    assert k["contestacoes_por_mil_entregas"] == 1000.0
    assert k["entrega_primeira_tentativa_pct"] == 100.0
    assert k["tempo_medio_resposta_sac_h"] is not None
    assert k["por_motorista"]["Carlos"]["contestacoes"] == 1


def test_nao_contesta_pedido_ainda_em_rota(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    r = client.post(f"/api/rastreio/{cod}/contestar", json={"tel": "0001", "motivo": "Cadê meu pedido?"})
    assert r.status_code == 409


def test_previsao_de_atraso_avisa_cliente_uma_vez(client):
    # Janela termina em 10 min; o motorista está a ~11 km
    cod = criar_pedido(client, janela_horas=(-2, 1 / 6))
    rota_id = montar_e_iniciar_rota(client, [cod])
    r = client.post(f"/api/motorista/rotas/{rota_id}/posicao", headers={"X-Motorista-Token": "mot-1"},
                    data={"latitude": "-23.4600", "longitude": "-46.7317"}).json()
    assert r["previsoes"][0]["atrasado"] and r["previsoes"][0]["cliente_avisado_agora"]
    r = client.post(f"/api/motorista/rotas/{rota_id}/posicao", headers={"X-Motorista-Token": "mot-1"},
                    data={"latitude": "-23.4700", "longitude": "-46.7317"}).json()
    assert r["previsoes"][0]["cliente_avisado_agora"] is False

    msgs = client.get(f"/api/dev/mensagens/{cod}", params={"tel": "0001"}).json()
    assert sum("vai atrasar" in m["mensagem"] for m in msgs) == 1
    assert client.get(f"/api/rastreio/{cod}", params={"tel": "0001"}).json()["janela"]["prevista"]


def test_simular_transito_forca_aviso_so_no_modo_demo(client, monkeypatch):
    cod = criar_pedido(client, janela_horas=(-1, 4))  # janela folgada: sem trânsito, no prazo
    rota_id = montar_e_iniciar_rota(client, [cod])
    url = f"/api/motorista/rotas/{rota_id}/posicao"
    cab = {"X-Motorista-Token": "mot-1"}
    pos = {"latitude": "-23.5600", "longitude": "-46.7317"}

    monkeypatch.setattr(settings, "modo_demo", False)
    r = client.post(url, headers=cab, data={**pos, "simular_transito": "true"}).json()
    assert r["previsoes"][0]["atrasado"] is False  # ignorado fora do modo demo

    monkeypatch.setattr(settings, "modo_demo", True)
    r = client.post(url, headers=cab, data={**pos, "simular_transito": "true"}).json()
    assert r["previsoes"][0]["atrasado"] and r["previsoes"][0]["cliente_avisado_agora"]


def test_eta_sem_atraso_nao_avisa(client):
    cod = criar_pedido(client, janela_horas=(-1, 4))
    rota_id = montar_e_iniciar_rota(client, [cod])
    db = SessionLocal()
    prev = avaliar_atrasos(db, db.get(Rota, rota_id))
    db.close()
    assert prev[0].atrasado is False


def test_retencao_lgpd_apaga_foto_e_gps_mas_preserva_contestacao_aberta(client):
    cod1 = criar_pedido(client)
    cod2 = criar_pedido(client, tel="11987650002")
    montar_e_iniciar_rota(client, [cod1, cod2])
    enviar_baixa(client, cod1, pin=pin_do_cliente(client, cod1))
    enviar_baixa(client, cod2, pin=pin_do_cliente(client, cod2, "0002"))
    client.post(f"/api/rastreio/{cod2}/contestar", json={"tel": "0002", "motivo": "Não recebi o produto"})

    db = SessionLocal()
    fotos = [t.foto_path for t in db.query(Tentativa).all()]
    assert all(os.path.exists(f) for f in fotos)
    futuro = agora() + timedelta(days=settings.retencao_dias + 1)
    resultado = aplicar_retencao(db, futuro)
    assert resultado == {"anonimizadas": 1, "preservadas_por_contestacao": 1}

    t1 = db.query(Tentativa).join(Pedido).filter(Pedido.codigo == cod1).one()
    assert t1.foto_path is None and t1.latitude is None and t1.dados_pessoais_removidos
    assert t1.aceita and t1.distancia_m is not None  # dado não pessoal continua
    assert not os.path.exists(fotos[0])
    db.close()


def test_fora_do_modo_demo_pin_nao_fica_no_banco(client, monkeypatch):
    monkeypatch.setattr(settings, "modo_demo", False)
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    db = SessionLocal()
    msg = db.query(Notificacao).one().mensagem
    db.close()
    assert "PIN de entrega: ****" in msg
    assert client.get(f"/api/dev/mensagens/{cod}", params={"tel": "0001"}).status_code == 404
