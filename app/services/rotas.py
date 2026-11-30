"""Início de rota: pedidos saem para entrega e cada cliente recebe seu PIN."""

from sqlalchemy.orm import Session

from ..database import agora
from ..models import Pedido, Rota, StatusPedido
from . import pin as pin_svc
from .eventos import mudar_status, notificar_cliente
from .tempo import hora_local


class ErroOperacao(Exception):
    """Operação inválida para o estado atual (vira HTTP 409)."""


ELEGIVEIS_PARA_ROTA = (StatusPedido.CRIADO, StatusPedido.CLIENTE_AUSENTE)


def iniciar_rota(db: Session, rota: Rota) -> dict[str, str]:
    """Coloca os pedidos da rota EM_ROTA, gera um PIN novo para cada um e avisa o cliente.

    Devolve {codigo_do_pedido: pin}. O PIN não é exposto por nenhuma API de
    motorista ou loja; o retorno serve a scripts de demonstração e testes.
    """
    if rota.iniciada_em is not None:
        raise ErroOperacao("Rota já foi iniciada.")
    pendentes = [p for p in rota.pedidos if p.status in ELEGIVEIS_PARA_ROTA]
    if not pendentes:
        raise ErroOperacao("Rota sem pedidos para entregar.")

    pins: dict[str, str] = {}
    for pedido in pendentes:
        novo_pin = pin_svc.gerar_pin()
        pedido.pin_salt = pin_svc.gerar_salt()
        pedido.pin_hash = pin_svc.hash_pin(novo_pin, pedido.pin_salt)
        pedido.pin_erros = 0
        pedido.pin_bloqueado = False
        pedido.aviso_atraso_enviado = False
        mudar_status(db, pedido, StatusPedido.EM_ROTA)
        notificar_cliente(
            db,
            pedido,
            f"Brasil Web: seu pedido {pedido.codigo} saiu para entrega hoje, entre "
            f"{hora_local(pedido.janela_inicio)} e {hora_local(pedido.janela_fim)}. "
            f"Informe ao entregador o PIN de entrega: {novo_pin}. "
            f"Não passe o PIN por telefone nem antes de receber o produto.",
        )
        pins[pedido.codigo] = novo_pin

    rota.iniciada_em = agora()
    db.commit()
    return pins


def pedido_da_rota_do_motorista(pedido: Pedido, motorista_id: int) -> bool:
    return pedido.rota is not None and pedido.rota.motorista_id == motorista_id
