from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class PedidoIn(BaseModel):
    codigo_loja: Optional[str] = Field(None, max_length=60, description="Número do pedido no sistema da loja")
    cliente_nome: str = Field(..., min_length=2, max_length=120)
    cliente_telefone: str = Field(..., description="Somente dígitos, com DDD")
    endereco: str = Field(..., min_length=5, max_length=255)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    janela_inicio: datetime
    janela_fim: datetime

    @field_validator("cliente_telefone")
    @classmethod
    def _telefone(cls, v: str) -> str:
        digitos = "".join(c for c in v if c.isdigit())
        if not 10 <= len(digitos) <= 13:
            raise ValueError("telefone deve ter DDD e número (10 a 13 dígitos)")
        return digitos

    @model_validator(mode="after")
    def _janela(self):
        if self.janela_fim <= self.janela_inicio:
            raise ValueError("janela_fim deve ser depois de janela_inicio")
        return self


class RotaIn(BaseModel):
    codigo: str = Field(..., min_length=2, max_length=30)
    motorista_id: int
    pedidos: list[str] = Field(..., min_length=1, description="Códigos dos pedidos, na ordem de entrega")


class PosicaoIn(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class ContestacaoIn(BaseModel):
    tel: str = Field(..., min_length=4, max_length=4, description="4 últimos dígitos do telefone")
    motivo: str = Field(..., min_length=5, max_length=500)


class ResolucaoIn(BaseModel):
    resolucao: str = Field(..., min_length=3, max_length=1000)
