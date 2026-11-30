"""Validação da baixa — a regra central: nenhuma baixa sem evidência.

Uma baixa de ENTREGA só é aceita com: foto, GPS com precisão suficiente,
posição dentro da geocerca do endereço e PIN correto do cliente.
Uma baixa de CLIENTE AUSENTE exige foto, GPS e geocerca (prova de que o
motorista esteve no local), mas não PIN.

Toda tentativa fica registrada, inclusive as rejeitadas, para o SAC.
"""

import os
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from ..config import settings
from ..database import agora, para_utc
from ..models import (
    Motorista,
    Ocorrencia,
    Pedido,
    StatusPedido,
    Tentativa,
    TipoOcorrencia,
    TipoTentativa,
)
from . import pin as pin_svc
from .eventos import mudar_status, notificar_cliente
from .geo import dentro_da_geocerca
from .rotas import ErroOperacao, pedido_da_rota_do_motorista
from .tempo import data_hora_local, hora_local

ASSINATURAS_IMAGEM = {
    b"\xff\xd8\xff": ".jpg",
    b"\x89PNG": ".png",
}


@dataclass
class DadosBaixa:
    tipo: TipoTentativa
    latitude: float
    longitude: float
    precisao_m: float
    capturado_em: datetime
    pin: Optional[str] = None
    foto: Optional[bytes] = None


def _extensao_imagem(conteudo: bytes) -> Optional[str]:
    for assinatura, ext in ASSINATURAS_IMAGEM.items():
        if conteudo.startswith(assinatura):
            return ext
    if conteudo[:4] == b"RIFF" and conteudo[8:12] == b"WEBP":
        return ".webp"
    return None


def _salvar_foto(pedido: Pedido, conteudo: bytes, ext: str) -> str:
    pasta = os.path.join(settings.fotos_dir, pedido.codigo)
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, f"{uuid.uuid4().hex}{ext}")
    with open(caminho, "wb") as f:
        f.write(conteudo)
    return caminho


def registrar_baixa(db: Session, pedido: Pedido, motorista: Motorista, dados: DadosBaixa) -> Tentativa:
    if not pedido_da_rota_do_motorista(pedido, motorista.id):
        raise ErroOperacao("Pedido não pertence à rota deste motorista.")
    if pedido.status != StatusPedido.EM_ROTA:
        raise ErroOperacao(f"Pedido está {pedido.status.value}; só pedidos EM_ROTA aceitam baixa.")

    momento = agora()
    capturado = para_utc(dados.capturado_em)

    tentativa = Tentativa(
        pedido_id=pedido.id,
        motorista_id=motorista.id,
        tipo=dados.tipo,
        latitude=dados.latitude,
        longitude=dados.longitude,
        precisao_m=dados.precisao_m,
        capturado_em=capturado,
        recebido_em=momento,
    )

    motivo = _validar(pedido, dados, capturado, momento, tentativa)

    if dados.foto and tentativa.foto_path is None:
        ext = _extensao_imagem(dados.foto)
        if ext:
            tentativa.foto_path = _salvar_foto(pedido, dados.foto, ext)

    if motivo is None:
        tentativa.aceita = True
        _aplicar_baixa_aceita(db, pedido, dados.tipo, capturado)
    else:
        tentativa.aceita = False
        tentativa.motivo_rejeicao = motivo

    db.add(tentativa)
    db.commit()
    db.refresh(tentativa)
    return tentativa


def _validar(pedido: Pedido, dados: DadosBaixa, capturado: datetime, momento: datetime, t: Tentativa) -> Optional[str]:
    """Devolve None se a baixa é válida, ou o motivo da rejeição."""
    if dados.tipo == TipoTentativa.ENTREGA and pedido.pin_bloqueado:
        return "PIN bloqueado por excesso de erros. Acione o SAC."

    if capturado > momento + timedelta(minutes=5):
        return "Horário de captura no futuro. Verifique o relógio do aparelho."
    if capturado < momento - timedelta(hours=settings.offline_max_horas):
        return f"Registro capturado há mais de {settings.offline_max_horas} h. Acione o SAC."

    if not dados.foto:
        return _rejeitar_com_ocorrencia(pedido, "Foto obrigatória não enviada.")
    if len(dados.foto) > settings.foto_max_bytes:
        return "Foto maior que o limite permitido."
    if _extensao_imagem(dados.foto) is None:
        return "Arquivo de foto inválido (use JPG, PNG ou WEBP)."

    if dados.precisao_m > settings.precisao_max_m:
        return (
            f"GPS impreciso ({dados.precisao_m:.0f} m; máximo {settings.precisao_max_m:.0f} m). "
            "Vá para um local aberto e tente de novo."
        )

    dentro, distancia = dentro_da_geocerca(
        dados.latitude, dados.longitude, pedido.latitude, pedido.longitude, settings.raio_geocerca_m
    )
    t.distancia_m = round(distancia, 1)
    if not dentro:
        return _rejeitar_com_ocorrencia(
            pedido,
            f"Fora da geocerca: {distancia:.0f} m do endereço (limite {settings.raio_geocerca_m:.0f} m).",
        )

    if dados.tipo == TipoTentativa.ENTREGA:
        ok = pin_svc.conferir_pin(dados.pin or "", pedido.pin_salt or "", pedido.pin_hash or "")
        t.pin_ok = ok
        if not ok:
            pedido.pin_erros += 1
            restantes = settings.pin_max_erros - pedido.pin_erros
            if restantes <= 0:
                pedido.pin_bloqueado = True
                pedido.ocorrencias.append(
                    Ocorrencia(
                        tipo=TipoOcorrencia.PIN_BLOQUEADO,
                        descricao=f"PIN bloqueado após {pedido.pin_erros} tentativas erradas.",
                    )
                )
                return "PIN incorreto. PIN bloqueado; acione o SAC."
            return f"PIN incorreto. Restam {restantes} tentativa(s)."

    return None


def _rejeitar_com_ocorrencia(pedido: Pedido, motivo: str) -> str:
    pedido.ocorrencias.append(Ocorrencia(tipo=TipoOcorrencia.BAIXA_REJEITADA, descricao=motivo))
    return motivo


def _aplicar_baixa_aceita(db: Session, pedido: Pedido, tipo: TipoTentativa, capturado: datetime) -> None:
    if tipo == TipoTentativa.ENTREGA:
        mudar_status(db, pedido, StatusPedido.ENTREGUE)
        pedido.entregue_em = capturado
        notificar_cliente(
            db,
            pedido,
            f"Brasil Web: pedido {pedido.codigo} entregue em {data_hora_local(capturado)}, "
            "confirmado com o seu PIN. Algum problema? Responda pelo rastreio.",
        )
    else:
        mudar_status(db, pedido, StatusPedido.CLIENTE_AUSENTE)
        pedido.janela_prevista_inicio = pedido.janela_inicio + timedelta(days=1)
        pedido.janela_prevista_fim = pedido.janela_fim + timedelta(days=1)
        notificar_cliente(
            db,
            pedido,
            f"Brasil Web: estivemos no seu endereço às {hora_local(capturado)} e não havia ninguém "
            f"para receber o pedido {pedido.codigo}. Nova tentativa amanhã entre "
            f"{hora_local(pedido.janela_prevista_inicio)} e {hora_local(pedido.janela_prevista_fim)}. "
            "Se não foi isso que aconteceu, conteste pelo rastreio.",
        )
