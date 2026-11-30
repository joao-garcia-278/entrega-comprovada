"""LGPD: foto e localização servem só para provar a entrega e têm prazo de guarda.

Após `retencao_dias`, a foto é apagada e as coordenadas são removidas.
Ficam só dados não pessoais (aceita/rejeitada, distância à geocerca, horário).
Tentativas de pedidos com contestação aberta são preservadas até a resolução.
"""

import os
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import agora
from ..models import Tentativa, TipoOcorrencia


def aplicar_retencao(db: Session, momento: Optional[datetime] = None) -> dict:
    momento = momento or agora()
    limite = momento - timedelta(days=settings.retencao_dias)
    candidatas = db.scalars(
        select(Tentativa).where(Tentativa.recebido_em < limite, Tentativa.dados_pessoais_removidos.is_(False))
    )
    anonimizadas = preservadas = 0
    for t in candidatas:
        if any(o.tipo == TipoOcorrencia.CONTESTACAO and o.resolvida_em is None for o in t.pedido.ocorrencias):
            preservadas += 1
            continue
        if t.foto_path and os.path.exists(t.foto_path):
            os.remove(t.foto_path)
        t.foto_path = None
        t.latitude = None
        t.longitude = None
        t.dados_pessoais_removidos = True
        anonimizadas += 1
    db.commit()
    return {"anonimizadas": anonimizadas, "preservadas_por_contestacao": preservadas}
