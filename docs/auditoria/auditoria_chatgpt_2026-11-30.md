# Auditoria da proposta — ChatGPT, 30/11/2026

- **Auditor:** ChatGPT (chatgpt.com, conta gratuita de João Paulo Garcia), com busca na web ativada.
- **Entrada:** prompt de `prompt_auditor.md` seguido de uma versão em texto corrido da proposta, com os mesmos números do documento. A conversa está na conta do ChatGPT de João Paulo ("Auditoria quantitativa da proposta").
- **Por que outro LLM:** a proposta foi redigida com o Claude (Anthropic); a estratégia de auditoria exige um segundo modelo.
- **Técnica:** zero-shot. A saída veio no formato pedido, então não foi preciso usar few-shot.
- Abaixo está a resposta como veio, com as tabelas convertidas para Markdown. O tratamento de cada apontamento está em `tratamento_auditoria.md`.

---

## Auditoria factual e quantitativa — Entrega Comprovada

**Escopo:** proposta de consultoria para a Brasil Web Transportes, PCS3869, Poli-USP.

**Critério:** auditoria cética, separando erros matemáticos, inconsistências internas, premissas não demonstradas e afirmações que dependem de fontes externas.

O documento informa que o piloto é simulado e que não houve acesso a dados internos da Brasil Web. Portanto, os resultados do piloto podem ser auditados como resultados de um modelo, mas não devem ser apresentados como resultados operacionais reais.

### 1. Contas refeitas

| Indicador | Cálculo | Resultado |
|---|---|---|
| Redução de contestações | (25,0 − 4,8) ÷ 25,0 × 100 | 80,8%, arredondável para 81% |
| Entrega na 1ª tentativa | 94,8% − 91,4% | +3,4 pontos percentuais |
| Redução do tempo do SAC | (127 − 6,3) ÷ 127 × 100 | 95,04%, arredondável para 95% |
| Controle: contestações | 25 × 15.000 ÷ 1.000 | 375 |
| Sistema: contestações | 4,8 × 15.000 ÷ 1.000 | 72 |
| Diferença por 100 mil entregas | (25 − 4,8) × 100 | 2.020 |
| Horas de consultoria | 120 + 180 + 90 + 120 | 510 h |
| Custo de consultoria | 510 × R$ 180 | R$ 91.800 |

As contas principais do resumo executivo estão corretas, considerando os valores apresentados como entradas do modelo. Isso, por si só, não comprova que os resultados simulados decorrem das premissas descritas.

### 2. Auditoria das afirmações e fontes externas

A página do Reclame Aqui da Brasil Web Transportes confirma os números de reclamações e os indicadores gerais do período de abril a setembro de 2026. Entretanto, há um erro de arredondamento no tempo médio de resposta.

| Trecho do documento | Problema identificado | Gravidade | Fonte consultada |
|---|---|---|---|
| “Reclamações no período: 563” | Confirmado para 01/04/2026 a 30/09/2026 na página consultada. | Sem erro | Reclame Aqui — Brasil Web Transportes |
| “Clientes que voltariam a fazer negócio: 44%” | O valor publicado é 43,9% em uma captura da página. 44% é arredondamento correto. | Sem erro relevante | Reclame Aqui |
| “Tempo médio de resposta: 5,5 dias” | A fonte consultada informa 5 dias e 14 horas, equivalentes a 134 horas ou 5,583 dias. Arredondado a uma casa decimal, seria 5,6 dias, não 5,5. | Média | Reclame Aqui |
| “Controle 127 h (5,3 dias)” | 127 ÷ 24 = 5,2917 dias, então 5,3 dias está correto. Porém, esse valor não coincide com a métrica pública de 5 dias e 14 horas. | Média | Reclame Aqui e cálculo próprio |
| “SAC responde em 132 h hoje” | 132 h = 5,5 dias. O documento usa 132 h nas premissas, 127 h no resultado A/B e 5,5 dias na seção pública. Não explica a diferença entre as três bases. | Alta | Documento fornecido; cálculo próprio |
| “Indicadores públicos (Reclame Aqui, abr.–set. 2026)” | A página consultada apresenta o período exato de 01/04/2026 a 30/09/2026 e os valores de reclamações e tempo de resposta. A fonte sustenta esses indicadores gerais, mas não comprova a causa raiz nem a proporção de entregas contestadas. | Média | Reclame Aqui |

Nota de fonte: o Reclame Aqui publica indicadores de reclamações e atendimento, não uma taxa de contestações por mil entregas. Não é válido inferir esse KPI diretamente dos 563 registros sem conhecer o volume de entregas da empresa no mesmo período e a correspondência entre reclamações e contestações de entrega.

### 3. Auditoria do piloto A/B e das premissas

| Trecho do documento | Problema identificado | Gravidade | Fonte consultada |
|---|---|---|---|
| “30 dias, 15 mil entregas por grupo (500 por dia)” | A conta fecha: 500 × 30 = 15.000 entregas por grupo. Mas são 30.000 entregas totais, ou 1.000/dia somando os grupos. O documento deveria deixar isso explícito. | Baixa | Documento fornecido; cálculo próprio |
| “Motivos no controle: 118 não recebeu, 223 contestam ‘ausente’, 34 sem razão (total 375)” | A soma está correta: 118 + 223 + 34 = 375. Porém, as quantidades não coincidem exatamente com as premissas declaradas. | Alta | Documento fornecido; cálculo próprio |
| “1,0% de baixas indevidas; 80% contestam quando não recebem” | Em 15.000 entregas, 1% representa 150 baixas indevidas. Com 80% de contestação, seriam 120 contestações, não 118. | Alta | Documento fornecido; cálculo próprio |
| “3,0% de ‘cliente ausente’ falso; 50% contestam” | 3% de 15.000 = 450 ocorrências. Com 50% de contestação, seriam 225, não 223. | Alta | Documento fornecido; cálculo próprio |
| “0,2% de contestações sem razão” | 0,2% de 15.000 = 30, não 34. | Alta | Documento fornecido; cálculo próprio |
| “Total 375” | As premissas acima produzem 120 + 225 + 30 = 375. O total coincide, mas a distribuição por motivo foi alterada. Pode ser arredondamento, outra regra de simulação ou erro de transcrição; o documento não esclarece. | Alta | Documento fornecido; cálculo próprio |
| “6,0% dos clientes realmente ausentes” | 6% de 15.000 = 900 ausências. O documento não explica se essas ocorrências entram no denominador de entregas, se geram contestações ou como se relacionam com as 375 do controle. | Alta | Documento fornecido; cálculo próprio |
| “Com o sistema, as baixas indevidas caem 85%, os ‘ausentes’ falsos caem 90% e as ausências reais caem 20%” | Não é possível reproduzir o resultado de 72 contestações no grupo Sistema apenas com as informações apresentadas. Faltam as regras de interação entre eventos, probabilidades, denominadores e tratamento das ocorrências. | Alta | Documento fornecido; código da simulação não disponibilizado |
| “Monte Carlo, semente 42” | A semente permite reprodutibilidade somente se o código, o gerador aleatório, a ordem das chamadas e as distribuições forem conhecidos. A semente isolada não permite validar o resultado. | Alta | Documento fornecido; código não disponibilizado |
| “Sensibilidade: redução entre −64% e −87%” | Não há tabela de cenários, código ou parâmetros suficientes para reproduzir os extremos. A faixa é uma afirmação sem evidência verificável no documento. | Alta | Documento fornecido; código não disponibilizado |
| “Sem efeito da geocerca nos ‘ausentes’ falsos, cai para −27%” | O resultado depende de uma premissa central, mas não há cálculo de suporte. Além disso, a geocerca de 150 m, isoladamente, não comprova que o motorista esteve na porta do endereço ou que a ausência foi real. | Alta | Documento fornecido; não foi apresentada validação operacional |
| “No gráfico diário, o controle nunca fica abaixo de 12 [...] e o sistema fica em 12 ou menos todos os dias” | O gráfico e os dados diários não foram fornecidos. Não é possível verificar a afirmação. Com 500 entregas por grupo/dia, cada contestação equivale a 2 contestações por mil, portanto os valores diários precisam respeitar essa granularidade. | Média | Documento fornecido; gráfico/dados ausentes |

**Resultado da verificação do piloto.** O piloto apresenta consistência aritmética nos KPIs agregados, mas não está suficientemente documentado para uma auditoria de reprodutibilidade. O principal problema é que os motivos de contestação não correspondem exatamente às premissas probabilísticas. O total de 375 foi preservado, mas a distribuição foi modificada.

Para validar o modelo, seria necessário disponibilizar: código da simulação e configuração do gerador aleatório; definição dos eventos simulados e suas dependências; tabela de contestações por motivo em cada grupo; dados diários do gráfico; fórmula exata usada para calcular a redução de 81%.

Sem isso, o resultado de 81% deve ser descrito como resultado informado pela simulação, não como resultado independentemente reproduzido.

### 4. Consistência das fórmulas dos KPIs

As três fórmulas estão declaradas na seção 3. A comparação da seção 4 utiliza os mesmos conceitos gerais, mas há problemas de definição e comparabilidade.

| Trecho do documento | Problema identificado | Gravidade | Fonte consultada |
|---|---|---|---|
| “Contestações por mil entregas = contestações ÷ entregas concluídas × 1.000” | A fórmula é consistente com os resultados: 375/15.000 × 1.000 = 25; 72/15.000 × 1.000 = 4,8. | Sem erro | Documento fornecido; cálculo próprio |
| “Entrega na 1ª tentativa = entregues sem ‘ausente’ antes ÷ entregues” | A fórmula está escrita de forma consistente, mas o denominador considera somente entregas concluídas. Entregas que não foram concluídas podem ficar fora do indicador, elevando artificialmente a taxa. | Alta | Documento fornecido; análise da definição |
| “Tempo médio de resposta do SAC = média entre abrir e resolver a contestação” | A definição mede o tempo até a resolução, não necessariamente até a primeira resposta. O nome “tempo médio de resposta” pode induzir interpretação diferente. | Alta | Documento fornecido |
| “Reclame Aqui: tempo médio de resposta 5,5 dias” comparado a “SAC: 127 h” | A métrica pública do Reclame Aqui não foi demonstrada como equivalente ao intervalo entre abertura e resolução definido para o KPI. Portanto, não é uma linha de base comparável sem documentação adicional. | Alta | Reclame Aqui e documento fornecido |
| “Painel e simulador usam o mesmo cálculo” | É uma afirmação de implementação. Não há código, consultas SQL, especificação de KPI ou evidência de testes para verificar que o painel e o simulador compartilham a mesma lógica. | Média | Documento fornecido; artefatos técnicos não disponibilizados |

**Recomendação para padronização.** A proposta deve manter um dicionário de dados único, contendo para cada KPI: nome e objetivo; numerador e denominador; inclusões e exclusões; unidade e período de agregação; tratamento de reentregas e contestações duplicadas; consulta SQL ou função de cálculo oficial. Para o KPI de primeira tentativa, recomendo avaliar como denominador todas as entregas elegíveis que saíram para entrega, e não somente as concluídas. Para o SAC, recomendo separar tempo até primeira resposta e tempo até resolução.

### 5. Auditoria financeira

| Trecho do documento | Problema identificado | Gravidade | Fonte consultada |
|---|---|---|---|
| “510 horas de três consultores a R$ 180 por hora” | 510 × 180 = R$ 91.800. Correto. | Sem erro | Documento fornecido; cálculo próprio |
| Fases 1 a 4 | 120 + 180 + 90 + 120 = 510 horas. Os custos por fase também estão corretos. | Sem erro | Documento fornecido; cálculo próprio |
| “Nuvem e banco de dados: R$ 1.800; WhatsApp: R$ 1.500; mapas: R$ 1.000; treinamento: R$ 2.000” | Soma = R$ 6.300. Correto aritmeticamente, mas não há propostas comerciais ou cotações anexadas para confirmar os preços. | Média | Documento fornecido; cotações não apresentadas |
| “Contingência (10%): R$ 9.810” | 10% de R$ 98.100 (consultoria + terceiros) = R$ 9.810. Correto. | Sem erro | Documento fornecido; cálculo próprio |
| “Total: R$ 107.910” | R$ 91.800 + R$ 6.300 + R$ 9.810 = R$ 107.910. Correto. | Sem erro | Documento fornecido; cálculo próprio |
| “WhatsApp Business (cerca de 30 mil mensagens): R$ 1.500” | O custo implícito é R$ 0,05 por mensagem. Não há fonte de tarifa, categoria de mensagem, provedor ou cotação que sustente esse valor. | Média | Documento fornecido; cotação não apresentada |
| “Retorno esperado: cerca de 2.020 contestações a menos a cada 100 mil entregas” | A conta está correta se as taxas de 25,0 e 4,8 por mil se mantiverem. O resultado é uma projeção condicional, não um retorno operacional comprovado. | Média | Documento fornecido; cálculo próprio |

### 6. Outras afirmações sem evidência suficiente

| Trecho do documento | Problema identificado | Gravidade | Fonte consultada |
|---|---|---|---|
| “A causa raiz [...] é um processo que não exige prova” | É uma hipótese plausível, mas não foi demonstrada por análise de processo, entrevistas ou dados internos. O documento declara não ter acesso a esses dados. | Alta | Documento fornecido; dados internos não disponibilizados |
| “GPS dentro da geocerca de 150 m” | O raio de 150 m é uma decisão de projeto, não um valor validado. Pode incluir locais próximos, mas não o endereço exato. | Média | Documento fornecido; estudo de precisão não apresentado |
| “GPS acima de 100 m de imprecisão” | Não há fonte técnica ou teste de campo que justifique esse limiar. É necessário demonstrar como a precisão é estimada pelo dispositivo. | Média | Documento fornecido; teste técnico não apresentado |
| “Anonimiza foto e coordenadas após 90 dias, LGPD” | O prazo de 90 dias não é justificado por fonte legal ou política de retenção. Também é necessário esclarecer se as imagens e coordenadas são efetivamente anonimizadas ou apenas removidas/mascaradas. | Alta | Documento fornecido; política de retenção não apresentada |
| “28 testes automáticos” | Não há lista de testes, relatório de execução ou evidência de cobertura. A quantidade não pode ser verificada. | Média | Documento fornecido; artefatos de teste não disponibilizados |
| “Revisados por mais de um LLM com a persona Auditor” | Não há registro de quais textos foram revisados, quais modelos foram usados ou quais fontes foram efetivamente verificadas. | Média | Documento fornecido; histórico de revisão não disponibilizado |
| “12 semanas” e “Piloto A/B de 30 dias (S8–S11)” | S8 a S11 representam quatro semanas no cronograma. Um piloto de 30 dias pode ultrapassar esse intervalo, dependendo das datas de início e fim. O cronograma precisa usar datas concretas. | Média | Documento fornecido; cálculo de calendário |

### 7. Conclusão da auditoria

A proposta está matematicamente correta no orçamento e nos cálculos agregados dos três KPIs, mas apresenta fragilidades importantes na rastreabilidade dos resultados.

Os principais pontos a corrigir antes da entrega são:

1. Corrigir o tempo médio público do Reclame Aqui para 5,6 dias, se o arredondamento for para uma casa decimal.
2. Explicar a diferença entre 132 h, 127 h e 5,5 dias no SAC.
3. Ajustar ou justificar os motivos de contestação simulados (118, 223 e 34) em relação às premissas.
4. Anexar o código e os dados do Monte Carlo para permitir reprodução.
5. Diferenciar tempo até primeira resposta de tempo até resolução.
6. Documentar as fontes das cotações e dos parâmetros técnicos.
7. Não apresentar o resultado simulado como evidência de redução real na Brasil Web.

A recomendação de consultoria pode continuar sendo apresentada como uma proposta acadêmica simulada, mas a alegação de redução de 81% deve ser qualificada como resultado do cenário simulado, sujeito à validação no piloto real.

### Fontes efetivamente consultadas (segundo o auditor)

- Reclame Aqui — Brasil Web Transportes, indicadores de 01/04/2026 a 30/09/2026 (página de FAQ e indicadores).
- Reclame Aqui — Brasil Web Transportes, página de reputação e indicadores de 01/05/2026 a 31/10/2026, usada para conferir a atualização posterior dos dados.
- Documento da proposta fornecido na conversa.

Não consultou: o blog da disciplina PCS3869, o material de aula, o GitHub do livro diário, o código da simulação, os dados do gráfico diário, as cotações de fornecedores ou uma fonte jurídica sobre LGPD.
