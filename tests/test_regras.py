"""Regras centrais: geocerca, PIN, validação da baixa."""

from app.services.geo import distancia_m
from app.services.pin import conferir_pin, gerar_pin, gerar_salt, hash_pin

from .conftest import ENDERECO, SAC, agora_iso, criar_pedido, enviar_baixa, montar_e_iniciar_rota, pin_do_cliente


def test_distancia_haversine():
    # 0,001° de latitude ≈ 111 m
    assert 110 < distancia_m(-23.0, -46.0, -23.001, -46.0) < 112
    assert distancia_m(*ENDERECO, *ENDERECO) == 0


def test_pin_hash_confere_e_nao_vaza():
    salt = gerar_salt()
    pin = gerar_pin()
    h = hash_pin(pin, salt)
    assert pin not in h
    assert conferir_pin(pin, salt, h)
    assert not conferir_pin("0000" if pin != "0000" else "1111", salt, h)


def test_entrega_valida_e_aceita(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    r = enviar_baixa(client, cod, lat=ENDERECO[0] + 0.0005, pin=pin_do_cliente(client, cod))  # ~55 m
    assert r.json()["aceita"] is True
    assert r.json()["status_pedido"] == "ENTREGUE"


def test_fora_da_geocerca_rejeita_e_abre_ocorrencia(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    r = enviar_baixa(client, cod, lat=ENDERECO[0] + 0.01, pin=pin_do_cliente(client, cod))  # ~1,1 km
    corpo = r.json()
    assert corpo["aceita"] is False and "geocerca" in corpo["motivo"]
    assert corpo["status_pedido"] == "EM_ROTA"
    ocs = client.get("/api/sac/ocorrencias", headers=SAC).json()
    assert [o["tipo"] for o in ocs] == ["BAIXA_REJEITADA"]


def test_sem_foto_rejeita(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    r = enviar_baixa(client, cod, pin=pin_do_cliente(client, cod), foto=None)
    assert r.json()["aceita"] is False and "Foto" in r.json()["motivo"]


def test_arquivo_que_nao_e_imagem_rejeita(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    r = enviar_baixa(client, cod, pin=pin_do_cliente(client, cod), foto=b"%PDF-1.4 nao sou foto")
    assert r.json()["aceita"] is False and "inválido" in r.json()["motivo"]


def test_gps_impreciso_rejeita(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    r = enviar_baixa(client, cod, precisao=500, pin=pin_do_cliente(client, cod))
    assert r.json()["aceita"] is False and "GPS impreciso" in r.json()["motivo"]


def test_pin_errado_bloqueia_apos_limite(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    certo = pin_do_cliente(client, cod)
    errado = "0000" if certo != "0000" else "1111"
    for _ in range(4):
        assert "Restam" in enviar_baixa(client, cod, pin=errado).json()["motivo"]
    r = enviar_baixa(client, cod, pin=errado).json()
    assert r["pin_bloqueado"] is True
    # Mesmo com o PIN certo, bloqueado não aceita
    r = enviar_baixa(client, cod, pin=certo).json()
    assert r["aceita"] is False and "bloqueado" in r["motivo"]
    tipos = [o["tipo"] for o in client.get("/api/sac/ocorrencias", headers=SAC).json()]
    assert "PIN_BLOQUEADO" in tipos


def test_registro_offline_recente_aceito_e_antigo_rejeitado(client):
    cod1 = criar_pedido(client)
    cod2 = criar_pedido(client, tel="11987650002")
    montar_e_iniciar_rota(client, [cod1, cod2])
    r = enviar_baixa(client, cod1, pin=pin_do_cliente(client, cod1), capturado=agora_iso(-120))
    assert r.json()["aceita"] is True
    r = enviar_baixa(client, cod2, pin=pin_do_cliente(client, cod2, "0002"), capturado=agora_iso(-60 * 30))
    assert r.json()["aceita"] is False and "24 h" in r.json()["motivo"]


def test_motorista_de_outra_rota_nao_baixa(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    r = enviar_baixa(client, cod, pin=pin_do_cliente(client, cod), token="mot-2")
    assert r.status_code == 409


def test_cliente_ausente_exige_local_e_gera_nova_janela(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    r = enviar_baixa(client, cod, tipo="AUSENTE")
    assert r.json()["aceita"] is True and r.json()["status_pedido"] == "CLIENTE_AUSENTE"
    status = client.get(f"/api/v1/pedidos/{cod}", headers={"X-API-Key": "loja-a"}).json()
    assert status["janela"]["prevista"] is not None
    # Pode entrar numa nova rota; recebe PIN novo
    montar_e_iniciar_rota(client, [cod], codigo_rota="R2")
    r = enviar_baixa(client, cod, pin=pin_do_cliente(client, cod))
    assert r.json()["aceita"] is True
    kpis = client.get("/api/sac/kpis", headers=SAC).json()
    assert kpis["entrega_primeira_tentativa_pct"] == 0.0


def test_baixa_duplicada_apos_entrega_e_bloqueada(client):
    cod = criar_pedido(client)
    montar_e_iniciar_rota(client, [cod])
    pin = pin_do_cliente(client, cod)
    assert enviar_baixa(client, cod, pin=pin).json()["aceita"]
    assert enviar_baixa(client, cod, pin=pin).status_code == 409
