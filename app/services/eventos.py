"""Mudança de status com registro na outbox (lida pelas lojas) e notificação ao cliente."""

import logging
import re

from sqlalchemy.orm import Session

from ..config import settings
from ..database import agora
from ..models import EventoStatus, Notificacao, Pedido, StatusPedido

log = logging.getLogger("entrega_comprovada")

_PIN_NA_MENSAGEM = re.compile(r"(PIN(?: de entrega)?:?\s*)\d{4}", re.IGNORECASE)


def mudar_status(db: Session, pedido: Pedido, novo: StatusPedido) -> None:
    if pedido.status == novo:
        return
    pedido.status = novo
    pedido.atualizado_em = agora()
    if novo == StatusPedido.ENTREGUE:
        pedido.entregue_em = pedido.atualizado_em
    db.add(EventoStatus(pedido_id=pedido.id, loja_id=pedido.loja_id, status=novo))


def notificar_cliente(db: Session, pedido: Pedido, mensagem: str, canal: str = "WHATSAPP") -> Notificacao:
    """Envia (simula) uma mensagem ao cliente final.

    Fora do modo demonstração o PIN é mascarado no registro: o texto completo
    vai só para o provedor de mensagens, não fica no nosso banco.
    """
    registrado = mensagem if settings.modo_demo else _PIN_NA_MENSAGEM.sub(r"\1****", mensagem)
    n = Notificacao(pedido_id=pedido.id, canal=canal, destino=pedido.cliente_telefone, mensagem=registrado)
    db.add(n)
    log.info("[%s -> %s] %s", canal, pedido.cliente_telefone, registrado)
    return n
