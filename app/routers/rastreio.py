"""Rastreio público do cliente final: status comprovado e contestação."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import buscar_pedido
from ..models import Notificacao, Pedido
from ..schemas import ContestacaoIn
from ..serializacao import pedido_para_cliente
from ..services.rotas import ErroOperacao
from ..services.sac import abrir_contestacao

router = APIRouter(prefix="/api/rastreio", tags=["Cliente"])


def _pedido_do_cliente(db: Session, codigo: str, tel: str) -> Pedido:
    pedido = buscar_pedido(db, codigo)
    if not tel or not pedido.cliente_telefone.endswith(tel):
        # Mesma resposta para "não existe" e "telefone não confere": não revela pedidos.
        raise HTTPException(404, "Pedido não encontrado.")
    return pedido


@router.get("/{codigo}")
def consultar(codigo: str, tel: str = Query(..., min_length=4, max_length=4), db: Session = Depends(get_db)):
    return pedido_para_cliente(_pedido_do_cliente(db, codigo, tel))


@router.post("/{codigo}/contestar", status_code=201)
def contestar(codigo: str, dados: ContestacaoIn, db: Session = Depends(get_db)):
    pedido = _pedido_do_cliente(db, codigo, dados.tel)
    try:
        oc = abrir_contestacao(db, pedido, dados.motivo)
    except ErroOperacao as e:
        raise HTTPException(409, str(e))
    return {"protocolo": oc.id, "mensagem": "Contestação registrada. O SAC já vê as evidências da entrega."}


dev = APIRouter(prefix="/api/dev", tags=["Demonstração"])


@dev.get("/mensagens/{codigo}", summary="Caixa de mensagens simulada do cliente (só em modo demo)")
def mensagens(codigo: str, tel: str = Query(..., min_length=4, max_length=4), db: Session = Depends(get_db)):
    if not settings.modo_demo:
        raise HTTPException(404, "Indisponível fora do modo demonstração.")
    pedido = _pedido_do_cliente(db, codigo, tel)
    itens = db.scalars(select(Notificacao).where(Notificacao.pedido_id == pedido.id).order_by(Notificacao.id)).all()
    return [{"canal": n.canal, "mensagem": n.mensagem, "criada_em": n.criada_em.isoformat() + "Z"} for n in itens]
