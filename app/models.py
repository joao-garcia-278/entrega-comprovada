"""Modelo de dados.

Pessoas e organizações: Loja (cliente B2B da transportadora), Motorista.
Operação: Rota, Pedido.
Evidências e controle: Tentativa (cada tentativa de baixa, aceita ou não),
Ocorrencia (fila do SAC), Notificacao (mensagens ao cliente final),
EventoStatus (outbox lida pelas lojas via API).
"""

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base, agora


class StatusPedido(str, enum.Enum):
    CRIADO = "CRIADO"
    EM_ROTA = "EM_ROTA"
    ENTREGUE = "ENTREGUE"
    CLIENTE_AUSENTE = "CLIENTE_AUSENTE"


class TipoTentativa(str, enum.Enum):
    ENTREGA = "ENTREGA"
    AUSENTE = "AUSENTE"


class TipoOcorrencia(str, enum.Enum):
    BAIXA_REJEITADA = "BAIXA_REJEITADA"
    PIN_BLOQUEADO = "PIN_BLOQUEADO"
    ATRASO_PREVISTO = "ATRASO_PREVISTO"
    CONTESTACAO = "CONTESTACAO"


class Loja(Base):
    __tablename__ = "lojas"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    api_key: Mapped[str] = mapped_column(String(64), unique=True, index=True)


class Motorista(Base):
    __tablename__ = "motoristas"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    filial: Mapped[str] = mapped_column(String(60), default="SP")


class Rota(Base):
    __tablename__ = "rotas"
    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(30), unique=True)
    motorista_id: Mapped[int] = mapped_column(ForeignKey("motoristas.id"))
    filial: Mapped[str] = mapped_column(String(60), default="SP")
    iniciada_em: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    lat_atual: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    lon_atual: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    posicao_em: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    motorista: Mapped[Motorista] = relationship()
    pedidos: Mapped[list["Pedido"]] = relationship(back_populates="rota", order_by="Pedido.ordem_na_rota")


class Pedido(Base):
    __tablename__ = "pedidos"
    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    codigo_loja: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    loja_id: Mapped[int] = mapped_column(ForeignKey("lojas.id"))
    rota_id: Mapped[Optional[int]] = mapped_column(ForeignKey("rotas.id"), nullable=True)
    ordem_na_rota: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    cliente_nome: Mapped[str] = mapped_column(String(120))
    cliente_telefone: Mapped[str] = mapped_column(String(20))
    endereco: Mapped[str] = mapped_column(String(255))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)

    janela_inicio: Mapped[datetime] = mapped_column(DateTime)
    janela_fim: Mapped[datetime] = mapped_column(DateTime)
    janela_prevista_inicio: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    janela_prevista_fim: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    aviso_atraso_enviado: Mapped[bool] = mapped_column(Boolean, default=False)

    status: Mapped[StatusPedido] = mapped_column(Enum(StatusPedido), default=StatusPedido.CRIADO)
    pin_hash: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    pin_salt: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    pin_erros: Mapped[int] = mapped_column(Integer, default=0)
    pin_bloqueado: Mapped[bool] = mapped_column(Boolean, default=False)

    criado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
    atualizado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
    entregue_em: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    loja: Mapped[Loja] = relationship()
    rota: Mapped[Optional[Rota]] = relationship(back_populates="pedidos")
    tentativas: Mapped[list["Tentativa"]] = relationship(back_populates="pedido", order_by="Tentativa.id")
    ocorrencias: Mapped[list["Ocorrencia"]] = relationship(back_populates="pedido", order_by="Ocorrencia.id")


class Tentativa(Base):
    """Cada tentativa de baixa enviada pelo app — aceita ou rejeitada."""

    __tablename__ = "tentativas"
    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"), index=True)
    motorista_id: Mapped[int] = mapped_column(ForeignKey("motoristas.id"))
    tipo: Mapped[TipoTentativa] = mapped_column(Enum(TipoTentativa))

    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    precisao_m: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    distancia_m: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    foto_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    pin_ok: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    aceita: Mapped[bool] = mapped_column(Boolean, default=False)
    motivo_rejeicao: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    capturado_em: Mapped[datetime] = mapped_column(DateTime)
    recebido_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
    dados_pessoais_removidos: Mapped[bool] = mapped_column(Boolean, default=False)

    pedido: Mapped[Pedido] = relationship(back_populates="tentativas")
    motorista: Mapped[Motorista] = relationship()


class Ocorrencia(Base):
    __tablename__ = "ocorrencias"
    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"), index=True)
    tipo: Mapped[TipoOcorrencia] = mapped_column(Enum(TipoOcorrencia))
    descricao: Mapped[str] = mapped_column(Text)
    criada_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
    resolvida_em: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    resolucao: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    pedido: Mapped[Pedido] = relationship(back_populates="ocorrencias")


class Notificacao(Base):
    """Mensagem enviada ao cliente final (envio simulado no MVP)."""

    __tablename__ = "notificacoes"
    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"), index=True)
    canal: Mapped[str] = mapped_column(String(20))
    destino: Mapped[str] = mapped_column(String(20))
    mensagem: Mapped[str] = mapped_column(Text)
    criada_em: Mapped[datetime] = mapped_column(DateTime, default=agora)


class EventoStatus(Base):
    """Outbox de mudanças de status, consumida pelas lojas via API."""

    __tablename__ = "eventos_status"
    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"))
    loja_id: Mapped[int] = mapped_column(ForeignKey("lojas.id"), index=True)
    status: Mapped[StatusPedido] = mapped_column(Enum(StatusPedido))
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)

    pedido: Mapped[Pedido] = relationship()
