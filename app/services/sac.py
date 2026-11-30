"""Fila do SAC: contestação do cliente, resolução de ocorrências e KPIs do piloto."""

from collections import defaultdict
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import agora
from ..models import (
    Ocorrencia,
    Pedido,
    StatusPedido,
    Tentativa,
    TipoOcorrencia,
    TipoTentativa,
)
from .rotas import ErroOperacao

CONTESTAVEIS = (StatusPedido.ENTREGUE, StatusPedido.CLIENTE_AUSENTE)


def abrir_contestacao(db: Session, pedido: Pedido, motivo: str) -> Ocorrencia:
    if pedido.status not in CONTESTAVEIS:
        raise ErroOperacao("Só é possível contestar pedidos entregues ou com cliente ausente.")
    aberta = any(o.tipo == TipoOcorrencia.CONTESTACAO and o.resolvida_em is None for o in pedido.ocorrencias)
    if aberta:
        raise ErroOperacao("Já existe uma contestação aberta para este pedido.")
    oc = Ocorrencia(
        tipo=TipoOcorrencia.CONTESTACAO,
        descricao=f"Cliente contesta status {pedido.status.value}: {motivo.strip()[:500]}",
    )
    pedido.ocorrencias.append(oc)
    db.commit()
    db.refresh(oc)
    return oc


def resolver_ocorrencia(db: Session, oc: Ocorrencia, resolucao: str) -> Ocorrencia:
    if oc.resolvida_em is not None:
        raise ErroOperacao("Ocorrência já resolvida.")
    oc.resolvida_em = agora()
    oc.resolucao = resolucao.strip()[:1000]
    db.commit()
    return oc


def calcular_kpis(db: Session, inicio: Optional[datetime] = None, fim: Optional[datetime] = None) -> dict:
    """KPIs definidos para o piloto.

    - contestacoes_por_mil_entregas: contestações / entregas concluídas × 1000
    - entrega_primeira_tentativa_pct: entregues sem nenhuma tentativa AUSENTE aceita antes
    - tempo_medio_resposta_sac_h: média (resolvida_em − criada_em) das contestações resolvidas
    """
    q = select(Pedido)
    if inicio:
        q = q.where(Pedido.criado_em >= inicio)
    if fim:
        q = q.where(Pedido.criado_em < fim)
    pedidos = list(db.scalars(q))

    entregues = [p for p in pedidos if p.status == StatusPedido.ENTREGUE]
    primeira = [
        p for p in entregues
        if not any(t.aceita and t.tipo == TipoTentativa.AUSENTE for t in p.tentativas)
    ]
    ocorrencias = [o for p in pedidos for o in p.ocorrencias]
    contestacoes = [o for o in ocorrencias if o.tipo == TipoOcorrencia.CONTESTACAO]
    resolvidas = [o for o in contestacoes if o.resolvida_em]
    tentativas = [t for p in pedidos for t in p.tentativas]

    def _taxa(n, d, fator=100.0):
        return round(n / d * fator, 1) if d else None

    por_motorista: dict[str, dict] = defaultdict(lambda: {"baixas_aceitas": 0, "baixas_rejeitadas": 0, "contestacoes": 0})
    for t in tentativas:
        chave = t.motorista.nome
        por_motorista[chave]["baixas_aceitas" if t.aceita else "baixas_rejeitadas"] += 1
    por_loja: dict[str, dict] = defaultdict(lambda: {"pedidos": 0, "contestacoes": 0})
    por_rota: dict[str, dict] = defaultdict(lambda: {"pedidos": 0, "ocorrencias": 0})
    for p in pedidos:
        por_loja[p.loja.nome]["pedidos"] += 1
        if p.rota:
            por_rota[p.rota.codigo]["pedidos"] += 1
            por_rota[p.rota.codigo]["ocorrencias"] += sum(
                1 for o in p.ocorrencias if o.tipo != TipoOcorrencia.ATRASO_PREVISTO
            )
        for o in p.ocorrencias:
            if o.tipo == TipoOcorrencia.CONTESTACAO:
                por_loja[p.loja.nome]["contestacoes"] += 1
                aceita = next((t for t in reversed(p.tentativas) if t.aceita), None)
                if aceita:
                    por_motorista[aceita.motorista.nome]["contestacoes"] += 1

    horas = [(o.resolvida_em - o.criada_em).total_seconds() / 3600 for o in resolvidas]

    return {
        "pedidos": len(pedidos),
        "entregues": len(entregues),
        "contestacoes": len(contestacoes),
        "contestacoes_abertas": sum(1 for o in contestacoes if o.resolvida_em is None),
        "contestacoes_por_mil_entregas": _taxa(len(contestacoes), len(entregues), 1000.0),
        "entrega_primeira_tentativa_pct": _taxa(len(primeira), len(entregues)),
        "tempo_medio_resposta_sac_h": round(sum(horas) / len(horas), 2) if horas else None,
        "baixas_rejeitadas": sum(1 for t in tentativas if not t.aceita),
        "avisos_de_atraso": sum(1 for o in ocorrencias if o.tipo == TipoOcorrencia.ATRASO_PREVISTO),
        "por_motorista": dict(por_motorista),
        "por_loja": dict(por_loja),
        "por_rota": dict(por_rota),
    }
