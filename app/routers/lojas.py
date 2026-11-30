"""API para lojas e marketplaces (integração do status comprovado)."""

import secrets

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db, para_utc
from ..deps import buscar_pedido, loja_autenticada
from ..models import EventoStatus, Loja, Pedido
from ..schemas import PedidoIn
from ..serializacao import pedido_para_loja
from ..services.tempo import FUSO_BR

router = APIRouter(prefix="/api/v1", tags=["Lojas"])


def utc(dt):
    """Horário sem fuso é interpretado como horário de Brasília."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=FUSO_BR)
    return para_utc(dt)


def _novo_codigo(db: Session) -> str:
    while True:
        codigo = "BW" + secrets.token_hex(4).upper()
        if db.scalar(select(Pedido.id).where(Pedido.codigo == codigo)) is None:
            return codigo


@router.post("/pedidos", status_code=201, summary="Registrar pedido para entrega")
def criar_pedido(dados: PedidoIn, loja: Loja = Depends(loja_autenticada), db: Session = Depends(get_db)):
    pedido = Pedido(
        codigo=_novo_codigo(db),
        codigo_loja=dados.codigo_loja,
        loja_id=loja.id,
        cliente_nome=dados.cliente_nome,
        cliente_telefone=dados.cliente_telefone,
        endereco=dados.endereco,
        latitude=dados.latitude,
        longitude=dados.longitude,
        janela_inicio=utc(dados.janela_inicio),
        janela_fim=utc(dados.janela_fim),
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido_para_loja(pedido)


@router.get("/pedidos/{codigo}", summary="Status comprovado do pedido")
def status_pedido(codigo: str, loja: Loja = Depends(loja_autenticada), db: Session = Depends(get_db)):
    pedido = buscar_pedido(db, codigo)
    if pedido.loja_id != loja.id:
        raise HTTPException(404, "Pedido não encontrado.")
    return pedido_para_loja(pedido)


@router.get("/eventos", summary="Mudanças de status desde um evento (polling)")
def eventos(
    desde_id: int = Query(0, ge=0),
    limite: int = Query(100, ge=1, le=500),
    loja: Loja = Depends(loja_autenticada),
    db: Session = Depends(get_db),
):
    itens = db.scalars(
        select(EventoStatus)
        .where(EventoStatus.loja_id == loja.id, EventoStatus.id > desde_id)
        .order_by(EventoStatus.id)
        .limit(limite)
    ).all()
    return {
        "eventos": [
            {"id": e.id, "pedido": e.pedido.codigo, "status": e.status.value, "criado_em": e.criado_em.isoformat() + "Z"}
            for e in itens
        ],
        "ultimo_id": itens[-1].id if itens else desde_id,
    }
