"""API do app do motorista (sistema de processamento de transações)."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import agora, get_db
from ..deps import buscar_pedido, motorista_autenticado
from ..models import Motorista, Rota, StatusPedido, TipoTentativa
from ..serializacao import pedido_para_motorista
from ..services import rotas as rotas_svc
from ..services.baixa import DadosBaixa, registrar_baixa
from ..services.excecoes import avaliar_atrasos
from .lojas import utc

router = APIRouter(prefix="/api/motorista", tags=["Motorista"])


def _rota_do_motorista(db: Session, motorista: Motorista, rota_id: int) -> Rota:
    rota = db.get(Rota, rota_id)
    if rota is None or rota.motorista_id != motorista.id:
        raise HTTPException(404, "Rota não encontrada.")
    return rota


def _rota_json(rota: Rota) -> dict:
    return {
        "id": rota.id,
        "codigo": rota.codigo,
        "iniciada": rota.iniciada_em is not None,
        "paradas": [pedido_para_motorista(p) for p in rota.pedidos],
    }


@router.get("/me")
def quem_sou(motorista: Motorista = Depends(motorista_autenticado)):
    return {"id": motorista.id, "nome": motorista.nome, "filial": motorista.filial}


@router.get("/rota", summary="Rota atual do motorista")
def rota_atual(motorista: Motorista = Depends(motorista_autenticado), db: Session = Depends(get_db)):
    rotas = db.scalars(select(Rota).where(Rota.motorista_id == motorista.id).order_by(Rota.id.desc())).all()
    for rota in rotas:
        if rota.iniciada_em is None or any(p.status == StatusPedido.EM_ROTA for p in rota.pedidos):
            return _rota_json(rota)
    return None


@router.post("/rotas/{rota_id}/iniciar", summary="Sair para entrega (gera e envia os PINs)")
def iniciar(rota_id: int, motorista: Motorista = Depends(motorista_autenticado), db: Session = Depends(get_db)):
    rota = _rota_do_motorista(db, motorista, rota_id)
    try:
        rotas_svc.iniciar_rota(db, rota)
    except rotas_svc.ErroOperacao as e:
        raise HTTPException(409, str(e))
    return _rota_json(rota)


@router.post("/rotas/{rota_id}/posicao", summary="Atualizar posição e avaliar atrasos")
def posicao(
    rota_id: int,
    latitude: float = Form(..., ge=-90, le=90),
    longitude: float = Form(..., ge=-180, le=180),
    simular_transito: bool = Form(False, description="Só no modo demonstração: simula trânsito parado"),
    motorista: Motorista = Depends(motorista_autenticado),
    db: Session = Depends(get_db),
):
    rota = _rota_do_motorista(db, motorista, rota_id)
    rota.lat_atual, rota.lon_atual, rota.posicao_em = latitude, longitude, agora()
    transito = 40 if (simular_transito and settings.modo_demo) else None
    previsoes = avaliar_atrasos(db, rota, simular_transito_min=transito)
    return {
        "previsoes": [
            {
                "pedido": p.codigo,
                "eta": p.eta.isoformat() + "Z",
                "atrasado": p.atrasado,
                "cliente_avisado_agora": p.aviso_enviado_agora,
            }
            for p in previsoes
        ]
    }


@router.post("/pedidos/{codigo}/baixa", summary="Registrar entrega ou cliente ausente, com evidências")
async def baixa(
    codigo: str,
    tipo: TipoTentativa = Form(...),
    latitude: float = Form(..., ge=-90, le=90),
    longitude: float = Form(..., ge=-180, le=180),
    precisao_m: float = Form(..., ge=0),
    capturado_em: datetime = Form(..., description="Horário da captura no aparelho (ISO 8601)"),
    pin: Optional[str] = Form(None),
    foto: Optional[UploadFile] = File(None),
    motorista: Motorista = Depends(motorista_autenticado),
    db: Session = Depends(get_db),
):
    pedido = buscar_pedido(db, codigo)
    conteudo = await foto.read(settings.foto_max_bytes + 1) if foto else None
    dados = DadosBaixa(
        tipo=tipo,
        latitude=latitude,
        longitude=longitude,
        precisao_m=precisao_m,
        capturado_em=utc(capturado_em),
        pin=pin,
        foto=conteudo or None,
    )
    try:
        t = registrar_baixa(db, pedido, motorista, dados)
    except rotas_svc.ErroOperacao as e:
        raise HTTPException(409, str(e))
    return {
        "aceita": t.aceita,
        "motivo": t.motivo_rejeicao,
        "status_pedido": pedido.status.value,
        "distancia_m": t.distancia_m,
        "pin_bloqueado": pedido.pin_bloqueado,
    }
