# Tratamento da auditoria de 30/11/2026 (ChatGPT)

Este arquivo registra o que o grupo verificou depois da auditoria feita pelo segundo LLM. É o "Check" do ciclo PDCA aplicado à própria proposta. O "Act" (as correções) depende da decisão do grupo.

## Confirmado pelo auditor (sem erro)

- Contas do orçamento: 510 h × R$ 180 = R$ 91.800; terceiros R$ 6.300; contingência R$ 9.810; total R$ 107.910.
- Variações dos KPIs: −80,8% (≈ −81%), +3,4 p.p. e −95%.
- 375 e 72 contestações batem com 25,0 e 4,8 por mil em 15 mil entregas.
- 563 reclamações (abr.–set. 2026) e 44% que voltariam a fazer negócio (43,9% arredondado).

## Verificado pelo grupo

| Apontamento | Verificação | Situação |
|---|---|---|
| Tempo de resposta público seria 5 dias e 14 h (5,6 dias), não 5,5 | Em 30/11 a página do Reclame Aqui já mostra o período mai.–out. 2026 (4 dias e 21 h). Não foi possível rever o número de abr.–set. | Não confirmado. Opções: usar "cerca de 5,5 dias" ou trocar para o valor que o auditor diz ter visto |
| Motivos 118 / 223 / 34 diferentes do valor esperado 120 / 225 / 30 | É o comportamento esperado de uma simulação Monte Carlo: cada entrega é sorteada, então as contagens variam em torno do valor esperado. O código está em `app/services/piloto.py` | Procede como falta de explicação, não como erro. Basta dizer no texto que são contagens sorteadas |
| 132 h (premissa) × 127 h (resultado) × 5,5 dias (público) | 132 h é a média usada no sorteio; 127 h é a média obtida nas 375 contestações sorteadas; 5,5 dias é o número público do Reclame Aqui, que serviu de base para a premissa | Procede como falta de explicação |
| Código e dados da simulação não disponíveis | Estão no repositório público: `app/services/piloto.py`, `docs/piloto/*.csv`, `tests/test_piloto.py` | Procede para o documento, que não traz o link. Resolver colocando o link |
| "Tempo de resposta" mede até a resolução | Correto: a fórmula vai da abertura à resolução | Procede. Renomear para "tempo médio até a resolução" ou explicar |
| 1ª tentativa usa só entregas concluídas no denominador | Correto | Procede como limitação. Explicar ou mudar o denominador |
| Piloto de 30 dias em S8–S11 (4 semanas = 28 dias) | Correto | Procede. Ajustar para S8–S12 ou dizer "4 semanas" |
| Cotações de terceiros, 150 m, 100 m e 90 dias sem fonte | São parâmetros de projeto, não valores validados | Procede. Marcar como parâmetros de projeto a validar no diagnóstico |

## Observação sobre o próprio auditor

O auditor listou as fontes que consultou (Reclame Aqui) e as que não consultou (blog, código, GitHub). Isso atende o critério da disciplina de exigir que o "Auditor" apresente as fontes.

## Correções aplicadas em 30/11 (Act)

- Proposta, seção 4: explicado que as contagens são sorteadas (127 h em vez de 132 h; 118 em vez de 120) e incluído o link para o código e os dados no GitHub.
- Proposta, seção 3: o KPI do SAC passou a dizer "até a resolução, não a 1ª resposta"; explicado que a 1ª tentativa conta só pedidos entregues.
- Proposta, seção 3: 150 m, 100 m e 90 dias marcados como parâmetros de projeto a validar no diagnóstico.
- Proposta, seção 7: custos de terceiros marcados como estimativa sem cotação formal.
- Cronograma (documento e deck): implantação em S3–S6 e piloto em S7–S11, para caber os 30 dias. Horas e preço não mudaram.
- Deck, slide de auditoria: registrado o resultado desta auditoria.
- Mantido: tempo de resposta público de 5,5 dias, porque o valor de abr.–set. não pôde mais ser conferido no site.
- A proposta continua com 7 páginas e a parte C com 2.
