"""Simulador do piloto: determinismo, direção dos efeitos e validação."""

import pytest

from app.services.piloto import Premissas, sensibilidade, simular

from .conftest import SAC


def test_mesma_semente_mesmo_resultado():
    a = simular(Premissas(semente=7))
    b = simular(Premissas(semente=7))
    assert a["totais"] == b["totais"]


def test_sistema_melhora_os_tres_kpis_com_premissas_padrao():
    r = simular(Premissas())
    c, s = r["totais"]["controle"], r["totais"]["sistema"]
    assert s["contestacoes_por_mil_entregas"] < c["contestacoes_por_mil_entregas"]
    assert s["entrega_primeira_tentativa_pct"] > c["entrega_primeira_tentativa_pct"]
    assert s["tempo_medio_resposta_sac_h"] < c["tempo_medio_resposta_sac_h"]
    assert len(r["serie"]) == 30


def test_sem_efeito_os_grupos_ficam_parecidos():
    p = Premissas(dias=60, entregas_por_dia=2000, reducao_baixa_indevida=0, reducao_ausente_falso=0,
                  reducao_ausente_real_por_aviso=0, resposta_sistema_h=132.0)
    r = simular(p)
    c, s = r["totais"]["controle"], r["totais"]["sistema"]
    assert abs(c["contestacoes_por_mil_entregas"] - s["contestacoes_por_mil_entregas"]) < 3
    assert abs(c["entrega_primeira_tentativa_pct"] - s["entrega_primeira_tentativa_pct"]) < 0.5


def test_sensibilidade_mais_efeito_mais_reducao():
    s = sensibilidade(Premissas())
    for linha in s["linhas"]:
        v = linha["reducao_contestacoes_pct"]
        assert v == sorted(v, reverse=True)  # mais negativo = mais redução


def test_premissa_fora_do_limite_e_recusada():
    with pytest.raises(ValueError):
        Premissas(taxa_baixa_indevida=1.5).validar()


def test_api_do_piloto(client):
    r = client.post("/api/sac/piloto", headers=SAC, json={"dias": 10, "semente": 3})
    assert r.status_code == 200
    corpo = r.json()
    assert len(corpo["serie"]) == 10 and "sensibilidade" in corpo
    assert client.post("/api/sac/piloto", headers=SAC, json={"inventada": 1}).status_code == 422
    assert client.post("/api/sac/piloto", headers=SAC, json={"dias": 0}).status_code == 422
    assert client.post("/api/sac/piloto", json={}).status_code == 401
