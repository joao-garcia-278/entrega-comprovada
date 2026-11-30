"""Como cada público vê um pedido. Cada visão expõe só o necessário."""

from .models import Pedido, Tentativa


def _iso(dt):
    return dt.isoformat() + "Z" if dt else None


def tentativa_resumo(t: Tentativa) -> dict:
    return {
        "tipo": t.tipo.value,
        "aceita": t.aceita,
        "motivo_rejeicao": t.motivo_rejeicao,
        "capturado_em": _iso(t.capturado_em),
        "distancia_m": t.distancia_m,
        "com_foto": bool(t.foto_path),
        "pin_confirmado": bool(t.pin_ok),
    }


def janela(p: Pedido) -> dict:
    return {
        "prometida": {"inicio": _iso(p.janela_inicio), "fim": _iso(p.janela_fim)},
        "prevista": (
            {"inicio": _iso(p.janela_prevista_inicio), "fim": _iso(p.janela_prevista_fim)}
            if p.janela_prevista_inicio
            else None
        ),
    }


def pedido_para_loja(p: Pedido) -> dict:
    """API de status para lojas/marketplaces: status comprovado + evidência resumida (sem foto nem GPS)."""
    return {
        "codigo": p.codigo,
        "codigo_loja": p.codigo_loja,
        "status": p.status.value,
        "entregue_em": _iso(p.entregue_em),
        "janela": janela(p),
        "tentativas": [tentativa_resumo(t) for t in p.tentativas],
        "atualizado_em": _iso(p.atualizado_em),
    }


def pedido_para_motorista(p: Pedido) -> dict:
    """O motorista vê o necessário para entregar — sem telefone do cliente e sem PIN."""
    return {
        "codigo": p.codigo,
        "ordem": p.ordem_na_rota,
        "cliente_nome": p.cliente_nome.split()[0],
        "endereco": p.endereco,
        "latitude": p.latitude,
        "longitude": p.longitude,
        "status": p.status.value,
        "janela": janela(p),
        "pin_bloqueado": p.pin_bloqueado,
    }


def pedido_para_cliente(p: Pedido) -> dict:
    return {
        "codigo": p.codigo,
        "status": p.status.value,
        "entregue_em": _iso(p.entregue_em),
        "janela": janela(p),
        "historico": [
            {
                "tipo": t.tipo.value,
                "capturado_em": _iso(t.capturado_em),
                "distancia_m": t.distancia_m,
                "pin_confirmado": bool(t.pin_ok),
                "com_foto": bool(t.foto_path),
            }
            for t in p.tentativas
            if t.aceita
        ],
        "contestacao_aberta": any(
            o.tipo.value == "CONTESTACAO" and o.resolvida_em is None for o in p.ocorrencias
        ),
    }


def pedido_para_sac(p: Pedido) -> dict:
    base = pedido_para_loja(p)
    base.update(
        {
            "loja": p.loja.nome,
            "rota": p.rota.codigo if p.rota else None,
            "motorista": p.rota.motorista.nome if p.rota else None,
            "cliente_nome": p.cliente_nome,
            "cliente_telefone": p.cliente_telefone,
            "endereco": p.endereco,
            "latitude": p.latitude,
            "longitude": p.longitude,
            "pin_erros": p.pin_erros,
            "pin_bloqueado": p.pin_bloqueado,
            "tentativas": [
                {
                    **tentativa_resumo(t),
                    "id": t.id,
                    "motorista": t.motorista.nome,
                    "latitude": t.latitude,
                    "longitude": t.longitude,
                    "precisao_m": t.precisao_m,
                    "recebido_em": _iso(t.recebido_em),
                    "dados_pessoais_removidos": t.dados_pessoais_removidos,
                }
                for t in p.tentativas
            ],
            "ocorrencias": [ocorrencia(o) for o in p.ocorrencias],
        }
    )
    return base


def ocorrencia(o) -> dict:
    return {
        "id": o.id,
        "pedido": o.pedido.codigo,
        "tipo": o.tipo.value,
        "descricao": o.descricao,
        "criada_em": _iso(o.criada_em),
        "resolvida_em": _iso(o.resolvida_em),
        "resolucao": o.resolucao,
    }
