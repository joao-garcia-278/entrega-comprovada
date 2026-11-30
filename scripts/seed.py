"""Popula o banco com dados de demonstração (zona oeste de São Paulo).

Uso:  python -m scripts.seed           (mantém dados existentes se houver)
      python -m scripts.seed --reset   (apaga o banco e recria)
"""

import sys
from datetime import datetime, timedelta, timezone

from app.database import Base, SessionLocal, engine
from app.models import Loja, Motorista, Pedido, Rota
from app.services.tempo import FUSO_BR

PEDIDOS = [
    # (cliente, telefone, endereço, lat, lon, loja)
    ("Ana Souza", "11987650001", "Av. Prof. Luciano Gualberto, 380 – Butantã", -23.5587, -46.7317, 0),
    ("Bruno Lima", "11987650002", "R. do Matão, 1010 – Butantã", -23.5650, -46.7302, 1),
    ("Carla Dias", "11987650003", "Av. Corifeu de Azevedo Marques, 900 – Butantã", -23.5663, -46.7209, 0),
    ("Diego Rocha", "11987650004", "R. Alvarenga, 1200 – Butantã", -23.5703, -46.7090, 1),
    ("Elisa Nunes", "11987650005", "R. Teodoro Sampaio, 2000 – Pinheiros", -23.5601, -46.6824, 0),
    ("Fábio Melo", "11987650006", "R. dos Pinheiros, 800 – Pinheiros", -23.5662, -46.6851, 1),
    ("Gabriela Alves", "11987650007", "Av. Rebouças, 3000 – Pinheiros", -23.5677, -46.6905, 0),
    ("Henrique Prado", "11987650008", "R. Cardeal Arcoverde, 1500 – Pinheiros", -23.5590, -46.6862, 1),
]


def main(reset: bool = False) -> None:
    if reset:
        Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.query(Loja).count():
        print("Banco já tem dados. Use --reset para recriar.")
        return

    lojas = [Loja(nome="Loja Exemplo Eletro", api_key="loja-eletro-demo"),
             Loja(nome="Marketplace Exemplo", api_key="loja-market-demo")]
    motoristas = [Motorista(nome="Carlos (motorista)", token="mot-carlos-demo"),
                  Motorista(nome="Renata (motorista)", token="mot-renata-demo")]
    db.add_all(lojas + motoristas)
    db.flush()

    hoje = datetime.now(FUSO_BR).replace(hour=0, minute=0, second=0, microsecond=0)
    rotas = [Rota(codigo=f"R-{hoje:%m%d}-01", motorista_id=motoristas[0].id),
             Rota(codigo=f"R-{hoje:%m%d}-02", motorista_id=motoristas[1].id)]
    db.add_all(rotas)
    db.flush()

    for i, (nome, tel, end, lat, lon, li) in enumerate(PEDIDOS):
        inicio = hoje + timedelta(hours=9 + (i % 4) * 2)
        p = Pedido(
            codigo=f"BW{1001 + i}",
            codigo_loja=f"L{li}-{5000 + i}",
            loja_id=lojas[li].id,
            rota_id=rotas[i // 4].id,
            ordem_na_rota=i % 4 + 1,
            cliente_nome=nome,
            cliente_telefone=tel,
            endereco=end,
            latitude=lat,
            longitude=lon,
            janela_inicio=inicio.astimezone(timezone.utc).replace(tzinfo=None),
            janela_fim=(inicio + timedelta(hours=3)).astimezone(timezone.utc).replace(tzinfo=None),
        )
        db.add(p)
    db.commit()

    print("Dados de demonstração criados.\n")
    print("  SAC (painel):        token  sac-demo")
    print("  Motorista Carlos:    token  mot-carlos-demo   (rota", rotas[0].codigo + ")")
    print("  Motorista Renata:    token  mot-renata-demo   (rota", rotas[1].codigo + ")")
    print("  Loja Eletro (API):   X-API-Key  loja-eletro-demo")
    print("  Marketplace (API):   X-API-Key  loja-market-demo")
    print("  Pedidos: BW1001 a BW1008  ·  telefone termina em 0001 a 0008")


if __name__ == "__main__":
    main(reset="--reset" in sys.argv)
