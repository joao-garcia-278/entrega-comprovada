"""Simulador do piloto A/B: grupo de controle × grupo com o Entrega Comprovada.

Não temos dados internos da Brasil Web. Por isso o piloto é simulado a partir
de PREMISSAS explícitas (todas ajustáveis), e o resultado vem acompanhado de
uma análise de sensibilidade. O objetivo é mostrar o MÉTODO de medição e a
ordem de grandeza esperada; o piloto real substitui as premissas por medições.

Cada dia, cada grupo faz `entregas_por_dia` entregas. Para cada pedido:

1ª tentativa
  - o cliente pode estar realmente ausente (`taxa_ausente_real`);
  - no controle, o motorista pode registrar "ausente" sem ter ido
    (`taxa_ausente_falso`). O sistema exige foto + geocerca, o que reduz esse
    caso em `reducao_ausente_falso`;
  - o aviso de atraso com nova janela reduz a ausência real em
    `reducao_ausente_real_por_aviso` (só no grupo com o sistema).
Baixa "entregue"
  - no controle, parte das baixas é indevida: o cliente não recebeu
    (`taxa_baixa_indevida`). Geocerca + PIN reduzem isso em
    `reducao_baixa_indevida`.
Contestação
  - quem não recebeu contesta com probabilidade `prob_contesta_nao_recebeu`;
  - quem teve um "ausente" falso contesta com `prob_contesta_ausente_falso`;
  - existe contestação indevida de quem recebeu (`taxa_contestacao_indevida`).
Resposta do SAC
  - tempo até resolver cada contestação, distribuição log-normal com a média
    de cada grupo. A média do controle vem do tempo de resposta público no
    Reclame Aqui (5,5 dias); a do sistema supõe evidência pronta na tela.

KPIs (as mesmas definições do painel do SAC):
  - contestações por mil entregas;
  - % de entregas na 1ª tentativa;
  - tempo médio de resposta do SAC (horas).
"""

from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass, field, fields


@dataclass
class Premissas:
    dias: int = 30
    entregas_por_dia: int = 500            # por grupo (≈ 20 motoristas × 25 entregas)
    taxa_ausente_real: float = 0.06
    taxa_ausente_falso: float = 0.03
    taxa_baixa_indevida: float = 0.010
    prob_contesta_nao_recebeu: float = 0.80
    prob_contesta_ausente_falso: float = 0.50
    taxa_contestacao_indevida: float = 0.002
    # efeitos do sistema (0 = nenhum efeito, 1 = elimina o problema)
    reducao_baixa_indevida: float = 0.85
    reducao_ausente_falso: float = 0.90
    reducao_ausente_real_por_aviso: float = 0.20
    # tempo de resposta do SAC (horas)
    resposta_controle_h: float = 132.0     # 5,5 dias (Reclame Aqui)
    resposta_sistema_h: float = 6.0
    semente: int = 42

    LIMITES = {
        "dias": (1, 365),
        "entregas_por_dia": (10, 20000),
        "resposta_controle_h": (0.1, 2000.0),
        "resposta_sistema_h": (0.1, 2000.0),
    }

    def validar(self) -> "Premissas":
        for f in fields(self):
            v = getattr(self, f.name)
            if f.name in self.LIMITES:
                lo, hi = self.LIMITES[f.name]
            elif f.name == "semente":
                continue
            else:
                lo, hi = 0.0, 1.0
            if not (lo <= v <= hi):
                raise ValueError(f"{f.name} deve estar entre {lo} e {hi}")
        return self

    def como_dict(self) -> dict:
        return {k: v for k, v in asdict(self).items()}


def _binomial(rng: random.Random, n: int, p: float) -> int:
    if p <= 0 or n <= 0:
        return 0
    if p >= 1:
        return n
    # Aproximação normal para n grande; exata (Bernoulli) para n pequeno.
    if n * p * (1 - p) > 25:
        x = round(rng.gauss(n * p, math.sqrt(n * p * (1 - p))))
        return max(0, min(n, x))
    return sum(1 for _ in range(n) if rng.random() < p)


def _lognormal_media(rng: random.Random, media: float, sigma: float = 0.7) -> float:
    mu = math.log(media) - sigma ** 2 / 2
    return rng.lognormvariate(mu, sigma)


def _simular_grupo(rng: random.Random, p: Premissas, com_sistema: bool) -> dict:
    n = p.entregas_por_dia
    ausente_real_p = p.taxa_ausente_real * ((1 - p.reducao_ausente_real_por_aviso) if com_sistema else 1)
    ausente_falso_p = p.taxa_ausente_falso * ((1 - p.reducao_ausente_falso) if com_sistema else 1)
    indevida_p = p.taxa_baixa_indevida * ((1 - p.reducao_baixa_indevida) if com_sistema else 1)
    resposta_media = p.resposta_sistema_h if com_sistema else p.resposta_controle_h

    ausente_real = _binomial(rng, n, ausente_real_p)
    ausente_falso = _binomial(rng, n - ausente_real, ausente_falso_p)
    primeira = n - ausente_real - ausente_falso
    # Todos os pedidos terminam entregues (os ausentes na 2ª tentativa).
    indevidas = _binomial(rng, n, indevida_p)
    recebidas = n - indevidas

    c_nao_recebeu = _binomial(rng, indevidas, p.prob_contesta_nao_recebeu)
    c_ausente_falso = _binomial(rng, ausente_falso, p.prob_contesta_ausente_falso)
    c_indevida = _binomial(rng, recebidas, p.taxa_contestacao_indevida)
    contestacoes = c_nao_recebeu + c_ausente_falso + c_indevida
    tempos = [_lognormal_media(rng, resposta_media) for _ in range(contestacoes)]

    return {
        "entregas": n,
        "primeira_tentativa": primeira,
        "contestacoes": contestacoes,
        "motivos": {
            "nao_recebeu": c_nao_recebeu,
            "ausente_contestado": c_ausente_falso,
            "contestacao_indevida": c_indevida,
        },
        "soma_resposta_h": sum(tempos),
    }


def _kpis(acum: dict) -> dict:
    n = acum["entregas"]
    c = acum["contestacoes"]
    return {
        "entregas": n,
        "contestacoes": c,
        "contestacoes_por_mil_entregas": round(c / n * 1000, 2) if n else None,
        "entrega_primeira_tentativa_pct": round(acum["primeira_tentativa"] / n * 100, 2) if n else None,
        "tempo_medio_resposta_sac_h": round(acum["soma_resposta_h"] / c, 1) if c else None,
        "motivos": dict(acum["motivos"]),
    }


def _somar(a: dict, b: dict) -> dict:
    out = {k: a.get(k, 0) + b[k] for k in ("entregas", "primeira_tentativa", "contestacoes", "soma_resposta_h")}
    out["motivos"] = {m: a.get("motivos", {}).get(m, 0) + v for m, v in b["motivos"].items()}
    return out


def simular(p: Premissas) -> dict:
    p.validar()
    rng = random.Random(p.semente)
    serie = []
    total = {"controle": {"motivos": {}}, "sistema": {"motivos": {}}}
    for dia in range(1, p.dias + 1):
        linha = {"dia": dia}
        for grupo, com in (("controle", False), ("sistema", True)):
            g = _simular_grupo(rng, p, com)
            total[grupo] = _somar(total[grupo], g)
            linha[grupo] = _kpis(g)
        serie.append(linha)

    tot = {g: _kpis(v) for g, v in total.items()}
    c, s = tot["controle"], tot["sistema"]

    def variacao(chave):
        a, b = c[chave], s[chave]
        if a in (None, 0) or b is None:
            return None
        return round((b - a) / a * 100, 1)

    return {
        "premissas": p.como_dict(),
        "totais": tot,
        "variacao_pct": {
            "contestacoes_por_mil_entregas": variacao("contestacoes_por_mil_entregas"),
            "entrega_primeira_tentativa_pct": variacao("entrega_primeira_tentativa_pct"),
            "tempo_medio_resposta_sac_h": variacao("tempo_medio_resposta_sac_h"),
        },
        "serie": serie,
    }


def sensibilidade(p: Premissas) -> dict:
    """Redução de contestações (%) variando as duas premissas mais incertas:
    a taxa de baixas indevidas hoje e o efeito do sistema sobre elas.
    Usa o valor esperado (sem sorteio), para isolar o efeito das premissas."""
    def esperado(pp: Premissas, com: bool) -> float:
        ar = pp.taxa_ausente_real * ((1 - pp.reducao_ausente_real_por_aviso) if com else 1)
        af = pp.taxa_ausente_falso * ((1 - pp.reducao_ausente_falso) if com else 1) * (1 - ar)
        ind = pp.taxa_baixa_indevida * ((1 - pp.reducao_baixa_indevida) if com else 1)
        return (ind * pp.prob_contesta_nao_recebeu + af * pp.prob_contesta_ausente_falso
                + (1 - ind) * pp.taxa_contestacao_indevida) * 1000

    taxas = [0.005, 0.010, 0.015, 0.020]
    efeitos = [0.50, 0.70, 0.85, 0.95]
    linhas = []
    for t in taxas:
        valores = []
        for e in efeitos:
            q = Premissas(**{**p.como_dict(), "taxa_baixa_indevida": t, "reducao_baixa_indevida": e})
            ctl, sis = esperado(q, False), esperado(q, True)
            valores.append(round((sis - ctl) / ctl * 100, 1))
        linhas.append({"taxa_baixa_indevida": t, "reducao_contestacoes_pct": valores})
    # Pior caso: o sistema NÃO reduz ausências falsas
    q = Premissas(**{**p.como_dict(), "reducao_ausente_falso": 0.0})
    pior = round((esperado(q, True) - esperado(q, False)) / esperado(q, False) * 100, 1)
    return {"efeitos_reducao_baixa_indevida": efeitos, "linhas": linhas,
            "reducao_sem_efeito_em_ausentes_pct": pior}
