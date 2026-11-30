"""Roda o piloto simulado e grava os resultados em CSV (para planilhas e relatório).

Uso:  python -m scripts.simular_piloto              (premissas padrão)
      python -m scripts.simular_piloto --dias 60 --semente 7
Saída: dados/piloto_diario.csv e dados/piloto_resumo.csv
"""

import argparse
import csv
import os
from dataclasses import fields

from app.services.piloto import Premissas, sensibilidade, simular


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for f in fields(Premissas):
        ap.add_argument("--" + f.name.replace("_", "-"), type=type(f.default), default=f.default)
    args = ap.parse_args()
    p = Premissas(**{f.name: getattr(args, f.name) for f in fields(Premissas)})
    r = simular(p)

    os.makedirs("dados", exist_ok=True)
    with open("dados/piloto_diario.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["dia", "grupo", "entregas", "contestacoes", "contestacoes_por_mil",
                    "primeira_tentativa_pct", "tempo_medio_resposta_h"])
        for linha in r["serie"]:
            for g in ("controle", "sistema"):
                k = linha[g]
                w.writerow([linha["dia"], g, k["entregas"], k["contestacoes"], k["contestacoes_por_mil_entregas"],
                            k["entrega_primeira_tentativa_pct"], k["tempo_medio_resposta_sac_h"]])
    with open("dados/piloto_resumo.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["kpi", "controle", "sistema", "variacao_pct"])
        for kpi in ("contestacoes_por_mil_entregas", "entrega_primeira_tentativa_pct", "tempo_medio_resposta_sac_h"):
            w.writerow([kpi, r["totais"]["controle"][kpi], r["totais"]["sistema"][kpi], r["variacao_pct"][kpi]])

    print(f"Piloto simulado: {p.dias} dias, {p.entregas_por_dia} entregas/dia por grupo\n")
    print(f"{'KPI':34} {'controle':>10} {'sistema':>10} {'variação':>10}")
    nomes = {"contestacoes_por_mil_entregas": "Contestações por mil entregas",
             "entrega_primeira_tentativa_pct": "Entregas na 1ª tentativa (%)",
             "tempo_medio_resposta_sac_h": "Tempo médio de resposta (h)"}
    for k, nome in nomes.items():
        print(f"{nome:34} {r['totais']['controle'][k]:>10} {r['totais']['sistema'][k]:>10} {r['variacao_pct'][k]:>9}%")
    s = sensibilidade(p)
    print("\nSensibilidade: redução de contestações (%) — linhas: baixas indevidas hoje; colunas: efeito do sistema")
    print("            " + "".join(f"{e:>8.0%}" for e in s["efeitos_reducao_baixa_indevida"]))
    for l in s["linhas"]:
        print(f"{l['taxa_baixa_indevida']:>10.1%}  " + "".join(f"{v:>8}" for v in l["reducao_contestacoes_pct"]))
    print(f"\nSe o sistema não reduzir ausências falsas: {s['reducao_sem_efeito_em_ausentes_pct']}%")
    print("\nArquivos: dados/piloto_diario.csv e dados/piloto_resumo.csv")


if __name__ == "__main__":
    main()
