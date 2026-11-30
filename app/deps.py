"""Autenticação simples por token (adequada ao MVP; ver PLANEJAMENTO.md)."""

import hmac
from typing import Optional

from fastapi import Depends, Header, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .models import Loja, Motorista, Pedido


def loja_autenticada(x_api_key: str = Header(..., alias="X-API-Key"), db: Session = Depends(get_db)) -> Loja:
    loja = db.scalar(select(Loja).where(Loja.api_key == x_api_key))
    if loja is None:
        raise HTTPException(401, "API key inválida.")
    return loja


def motorista_autenticado(
    x_motorista_token: str = Header(..., alias="X-Motorista-Token"), db: Session = Depends(get_db)
) -> Motorista:
    m = db.scalar(select(Motorista).where(Motorista.token == x_motorista_token))
    if m is None:
        raise HTTPException(401, "Token de motorista inválido.")
    return m


def sac_autenticado(
    x_sac_token: Optional[str] = Header(None, alias="X-SAC-Token"),
    token: Optional[str] = Query(None, description="Alternativa ao header (para <img>)"),
) -> None:
    recebido = x_sac_token or token or ""
    if not hmac.compare_digest(recebido, settings.sac_token):
        raise HTTPException(401, "Token do SAC inválido.")


def buscar_pedido(db: Session, codigo: str) -> Pedido:
    pedido = db.scalar(select(Pedido).where(Pedido.codigo == codigo.strip().upper()))
    if pedido is None:
        raise HTTPException(404, "Pedido não encontrado.")
    return pedido
