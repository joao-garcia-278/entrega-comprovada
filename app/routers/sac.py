"""Painel do SAC (sistema de informação gerencial) e operação de rotas."""

import os
from dataclasses import fields
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import buscar_pedido, sac_autenticado
from ..models import Motorista, Ocorrencia, Pedido, Rota, StatusPedido, Tentativa, TipoOcorrencia
from ..schemas import ResolucaoIn, RotaIn
from ..serializacao import ocorrencia, pedido_para_sac
from ..services.piloto import Premissas, sensibilidade, simular
from ..services.retencao import aplicar_retencao
from ..services.rotas import ELEGIVEIS_PARA_ROTA, ErroOperacao
from ..services.sac import calcular_kpis, resolver_ocorrencia
from .lojas import utc

router = APIRouter(prefix="/api/sac", tags=["SAC e operação"], dependencies=[Depends(sac_autenticado)])


@router.get("/kpis")
def kpis(inicio: Optional[datetime] = None, fim: Optional[datetime] = None, db: Session = Depends(get_db)):
    return calcular_kpis(db, utc(inicio) if inicio else None, utc(fim) if fim else None)


@router.get("/ocorrencias")
def listar_ocorrencias(
    abertas: bool = True,
    tipo: Optional[TipoOcorrencia] = None,
    db: Session = Depends(get_db),
):
    q = select(Ocorrencia).order_by(Ocorrencia.criada_em.desc())
    if abertas:
        q = q.where(Ocorrencia.resolvida_em.is_(None))
    if tipo:
        q = q.where(Ocorrencia.tipo == tipo)
    return [ocorrencia(o) for o in db.scalars(q.limit(200))]


@router.post("/ocorrencias/{oc_id}/resolver")
def resolver(oc_id: int, dados: ResolucaoIn, db: Session = Depends(get_db)):
    oc = db.get(Ocorrencia, oc_id)
    if oc is None:
        raise HTTPException(404, "Ocorrência não encontrada.")
    try:
        resolver_ocorrencia(db, oc, dados.resolucao)
    except ErroOperacao as e:
        raise HTTPException(409, str(e))
    return ocorrencia(oc)


@router.get("/pedidos")
def listar_pedidos(status: Optional[StatusPedido] = None, db: Session = Depends(get_db)):
    q = select(Pedido).order_by(Pedido.id.desc())
    if status:
        q = q.where(Pedido.status == status)
    return [
        {
            "codigo": p.codigo,
            "status": p.status.value,
            "loja": p.loja.nome,
            "cliente_nome": p.cliente_nome,
            "rota": p.rota.codigo if p.rota else None,
            "ocorrencias_abertas": sum(1 for o in p.ocorrencias if o.resolvida_em is None),
        }
        for p in db.scalars(q.limit(300))
    ]


@router.get("/pedidos/{codigo}")
def detalhe_pedido(codigo: str, db: Session = Depends(get_db)):
    return pedido_para_sac(buscar_pedido(db, codigo))


@router.get("/fotos/{tentativa_id}")
def foto(tentativa_id: int, db: Session = Depends(get_db)):
    t = db.get(Tentativa, tentativa_id)
    if t is None or not t.foto_path or not os.path.exists(t.foto_path):
        raise HTTPException(404, "Foto indisponível (inexistente ou removida pela retenção).")
    return FileResponse(t.foto_path)


@router.get("/motoristas")
def motoristas(db: Session = Depends(get_db)):
    return [{"id": m.id, "nome": m.nome, "filial": m.filial} for m in db.scalars(select(Motorista))]


@router.post("/rotas", status_code=201, summary="Montar rota com pedidos em ordem de entrega")
def criar_rota(dados: RotaIn, db: Session = Depends(get_db)):
    motorista = db.get(Motorista, dados.motorista_id)
    if motorista is None:
        raise HTTPException(404, "Motorista não encontrado.")
    if db.scalar(select(Rota.id).where(Rota.codigo == dados.codigo)):
        raise HTTPException(409, "Já existe rota com esse código.")
    rota = Rota(codigo=dados.codigo, motorista_id=motorista.id, filial=motorista.filial)
    db.add(rota)
    db.flush()
    for ordem, codigo in enumerate(dados.pedidos, start=1):
        p = buscar_pedido(db, codigo)
        if p.status not in ELEGIVEIS_PARA_ROTA:
            db.rollback()
            raise HTTPException(409, f"Pedido {p.codigo} está {p.status.value} e não pode entrar em rota.")
        p.rota_id, p.ordem_na_rota = rota.id, ordem
    db.commit()
    return {"id": rota.id, "codigo": rota.codigo, "motorista": motorista.nome, "pedidos": dados.pedidos}


@router.post("/piloto", summary="Simular o piloto A/B (controle × sistema) com as premissas dadas")
def piloto(premissas: Optional[dict] = Body(None)):
    nomes = {f.name for f in fields(Premissas)}
    dados = premissas or {}
    desconhecidas = set(dados) - nomes
    if desconhecidas:
        raise HTTPException(422, f"Premissas desconhecidas: {', '.join(sorted(desconhecidas))}")
    try:
        p = Premissas(**dados).validar()
        resultado = simular(p)
    except (TypeError, ValueError) as e:
        raise HTTPException(422, str(e))
    resultado["sensibilidade"] = sensibilidade(p)
    return resultado


@router.post("/retencao/aplicar", summary="Aplicar política de retenção (LGPD)")
def retencao(db: Session = Depends(get_db)):
    return aplicar_retencao(db)
