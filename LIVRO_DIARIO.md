# Livro diário do grupo — Entrega Comprovada (PCS3869)

Grupo: João Paulo Garcia, João Pedro Magalhães e Lucas Papoti. Todos participaram de todas as etapas; os papéis estão em [Papéis](#papéis).

Granularidade: uma entrada por semana de aula, com as decisões, o que foi produzido e o que ficou pendente. As entradas mais recentes ficam no topo.

## Entregáveis finais

| Item pedido pelo professor | Onde está |
|---|---|
| a) Proposta de consultoria (serviços, cronograma, preço) | Seções 1 a 9 (7 páginas) do documento "Entrega Comprovada — Proposta de consultoria para a Brasil Web Transportes": https://claude.ai/artifact/33nEtWQUCtaxJSXku9esfx |
| b) Livro diário | Este arquivo |
| c) Processo (BPMN), atores e papéis | Parte C do documento da proposta (2 páginas) e slides 13 e 14 do deck final |
| Apresentação final | Deck "Entrega Comprovada — Proposta de consultoria (apresentação final)": https://claude.ai/artifact/Fzmo17vQDu3Dm9XHYxzfJ5 |
| Protótipo (produto da consultoria) | Este repositório: `app/`, `scripts/`, `tests/` |
| Dados do piloto simulado | `docs/piloto/piloto_diario.csv` e `docs/piloto/piloto_resumo.csv` |

## Entradas

### Semana de 24/11 a 30/11 — prova e apresentação final

- 24/11: prova da disciplina; não houve aula de projeto nem apresentação.
- O enunciado do trabalho final (blog da disciplina) pede uma proposta de consultoria. **Decisão:** reposicionar o projeto. O Entrega Comprovada passa a ser a ferramenta que a consultoria usa para obter os KPIs e recomendar melhorias à Brasil Web.
- **Simulador do piloto A/B** (`app/services/piloto.py`, endpoint `POST /api/sac/piloto`, CLI `python -m scripts.simular_piloto`): um mês em uma filial, 500 entregas por dia por grupo, premissas explícitas e análise de sensibilidade. Ele usa as mesmas definições de KPI que o painel do SAC.
- Resultado (semente 42): as contestações caem de 25,0 para 4,8 por mil entregas (−81%), a entrega na 1ª tentativa sobe de 91,4% para 94,8% e a resposta do SAC cai de 127 h para 6,3 h.
- Achado principal: sem o efeito da geocerca sobre o "cliente ausente" falso, a redução cai para −27%. Essa é a primeira premissa a ser medida no piloto real.
- **Redesign geral** das quatro telas, com visual de sinalização viária (asfalto e faixa amarela). O painel do SAC ganhou barra lateral e a aba "Piloto A/B" com gráfico diário, motivos das contestações e sensibilidade.
- Proposta comercial: 12 semanas em 4 fases, 510 h a R$ 180/h, total de R$ 107.910 com 10% de contingência (estimativa).
- Testes: 28 passando (6 novos para o simulador).
- Pendente: rodar o prompt do Auditor (seção 8 da proposta) em um segundo LLM e anexar a saída em `docs/auditoria/`.

### Aula 3 — 17/11 — exceções e atendimento

- Aviso proativo de atraso: o sistema recalcula a previsão com a posição do motorista e avisa o cliente com uma nova janela. No modo demo há o botão "Simular trânsito parado".
- Contestação pelo rastreio do cliente, com protocolo. O SAC vê a ocorrência já com foto, posição e PIN.
- Fila de ocorrências no SAC: contestação, baixa rejeitada, PIN bloqueado e atraso previsto.
- LGPD: retenção de 90 dias para foto e coordenadas, exceto em pedidos com contestação aberta.
- Pendente (registrado na aula): definir o prazo de guarda de nome, telefone e endereço.

### Aula 2 — 10/11 — fluxo de entrega

- App do motorista: rota do dia, "Sair para entrega" (sorteia e envia o PIN de cada cliente) e baixa com foto, GPS e PIN.
- Regras da baixa: geocerca de 150 m, precisão do GPS de no máximo 100 m, bloqueio após 5 PINs errados.
- Modo sem sinal: o registro fica no aparelho e é enviado quando a rede volta.
- Problema: `rodar.bat` travava no Python 3.14 porque as versões fixas de pydantic não tinham pacote para 3.14. Correção: `requirements.txt` com faixas de versão.

### Aula 1 — 03/11 — planejamento

- Escopo restrito a **ambiente simulado**: sem teste de campo, sem implantação e sem lojas reais.
- Três KPIs definidos: contestações por mil entregas, % de entregas na 1ª tentativa e tempo médio de resposta do SAC.
- Arquitetura: FastAPI + SQLite, telas em HTML/JS sem build, API para lojas.
- Plano de quatro apresentações semanais.

### Antes de 03/11 — escolha do problema

- Primeira ideia: um problema do iFood. Descartada porque a disciplina pede uma solução nova para algo ainda não resolvido.
- Segunda ideia: escassez de entregadores no iFood. Descartada porque o caso já tinha sido abordado.
- **Escolha:** Brasil Web Transportes, empresa menor de última milha, com o problema "consta entregue, mas não recebi". Reclame Aqui, abr.–set. 2026: 563 reclamações, 44% voltariam a fazer negócio, 5,5 dias de resposta.
- O problema foi modelado no diagrama de Laudon (organização, gestão, tecnologia) para a primeira apresentação.

## Papéis

| Papel | Responsável | Apoio |
|---|---|---|
| Gerente do projeto | João Paulo Garcia | João Pedro, Lucas |
| Analista de KPIs e dados | João Pedro Magalhães | João Paulo, Lucas |
| Arquiteto da solução | Lucas Papoti | João Paulo, João Pedro |
| Relação com a Brasil Web | João Pedro Magalhães | João Paulo, Lucas |
| Auditor | Rodízio: quem não produziu a peça a audita | — |

## Uso de LLMs

O grupo usou o Claude (Anthropic) como assistente para pesquisa, código, slides e redação. A estratégia de auditoria da proposta prevê a revisão por um segundo LLM com a persona "Auditor"; as saídas ficam em `docs/auditoria/`.
