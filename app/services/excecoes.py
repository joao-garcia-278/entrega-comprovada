"""Motor de exceções: prevê atraso e avisa o cliente antes que ele reclame.

ETA de cada parada pendente = tempo de deslocamento (distância em linha
reta / velocidade média) + tempo fixo por parada, acumulados na ordem da
rota a partir da posição atual do motorista.
Se a ETA passar do fim da janela prometida, o cliente recebe uma nova
janela e o SAC vê uma ocorrência ATRASO_PREVISTO (já resolvida
automaticamente, para registro).
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from ..config import settings
from ..database import agora
from ..models import Ocorrencia, Rota, StatusPedido, TipoOcorrencia
from .eventos import notificar_cliente
from .geo import distancia_m
from .tempo import hora_local


@dataclass
class Previsao:
    codigo: str
    eta: datetime
    janela_fim: datetime
    atrasado: bool
    aviso_enviado_agora: bool


def prever_etas(rota: Rota, momento: datetime) -> list[tuple]:
    pendentes = [p for p in rota.pedidos if p.status == StatusPedido.EM_ROTA]
    if not pendentes:
        return []
    lat, lon = rota.lat_atual, rota.lon_atual
    if lat is None or lon is None:
        lat, lon = pendentes[0].latitude, pendentes[0].longitude

    vel_m_por_min = settings.velocidade_media_kmh * 1000 / 60
    minutos = 0.0
    resultado = []
    for p in pendentes:
        minutos += distancia_m(lat, lon, p.latitude, p.longitude) / vel_m_por_min
        minutos += settings.minutos_por_parada
        resultado.append((p, momento + timedelta(minutes=minutos)))
        lat, lon = p.latitude, p.longitude
    return resultado


def avaliar_atrasos(
    db: Session, rota: Rota, momento: Optional[datetime] = None, simular_transito_min: Optional[int] = None
) -> list[Previsao]:
    """Avalia atrasos da rota.

    `simular_transito_min` (só no modo demonstração) simula um congestionamento:
    empurra todas as ETAs para que a próxima parada passe do fim da janela por
    esse número de minutos, sem depender do horário em que a demo acontece.
    """
    momento = momento or agora()
    previsoes = []
    folga = timedelta(minutes=settings.folga_nova_janela_min)
    etas = prever_etas(rota, momento)
    if simular_transito_min and etas:
        primeiro, eta0 = etas[0]
        empurrao = max(timedelta(0), primeiro.janela_fim - eta0) + timedelta(minutes=simular_transito_min)
        etas = [(p, eta + empurrao) for p, eta in etas]
    for pedido, eta in etas:
        atrasado = eta > pedido.janela_fim
        enviar = atrasado and not pedido.aviso_atraso_enviado
        if enviar:
            pedido.janela_prevista_inicio = eta - folga
            pedido.janela_prevista_fim = eta + folga
            pedido.aviso_atraso_enviado = True
            notificar_cliente(
                db,
                pedido,
                f"Brasil Web: seu pedido {pedido.codigo} vai atrasar. Nova previsão: entre "
                f"{hora_local(pedido.janela_prevista_inicio)} e {hora_local(pedido.janela_prevista_fim)}. "
                "Desculpe pelo transtorno.",
            )
            pedido.ocorrencias.append(
                Ocorrencia(
                    tipo=TipoOcorrencia.ATRASO_PREVISTO,
                    descricao=(
                        f"ETA {hora_local(eta)} após o fim da janela ({hora_local(pedido.janela_fim)}). "
                        "Cliente avisado com nova janela."
                    ),
                    criada_em=momento,
                    resolvida_em=momento,
                    resolucao="Aviso automático ao cliente.",
                )
            )
        previsoes.append(Previsao(pedido.codigo, eta, pedido.janela_fim, atrasado, enviar))
    db.commit()
    return previsoes
