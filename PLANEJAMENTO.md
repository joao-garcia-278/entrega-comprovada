# Planejamento — Entrega Comprovada

PCS3869 · João Paulo Garcia, João Pedro Magalhães e Lucas Papoti · versão de 03/11/2026 (revisada para ambiente simulado)

## 1. Objetivo

Construir um protótipo funcional do sistema de informação **Entrega Comprovada** para a Brasil Web Transportes, **rodando inteiramente em ambiente simulado**. A ideia é demonstrar, com software funcionando e um piloto simulado, que exigir evidência em cada baixa reduz contestações e acelera o SAC.

**Problema (do diagnóstico):** o status "entregue" é declarado pelo motorista, não comprovado. Isso aparece em 563 reclamações em 6 meses, 44% de clientes que voltariam a usar e 5,5 dias de resposta média (Reclame Aqui, abr–set/2026).

## 2. Escopo

### O que vamos construir

- App do motorista: rota do dia e registro de entrega com foto, posição e PIN; modo sem sinal
- Validação da baixa: geocerca de 150 m, PIN do cliente e foto obrigatória; bloqueio após 5 PINs errados
- "Cliente ausente" com prova de presença e nova janela automática
- Motor de exceções: previsão de chegada e aviso de atraso com nova janela
- Rastreio do cliente com histórico comprovado e contestação
- Painel do SAC: KPIs, fila de ocorrências, evidências e montagem de rota
- API de status para lojas, usada com dados de teste
- Regras de LGPD: PIN guardado só como hash, dados mínimos por público, retenção de 90 dias
- **Simulador do piloto A/B:** um mês sintético de entregas, comparando o grupo de controle (baixa declarada) com o grupo que usa o sistema, nos 3 KPIs

### O que fica simulado (decisão do grupo)

| Do mundo real | Como simulamos |
|---|---|
| GPS do celular do motorista | "Modo demonstração": posição gerada perto do endereço; posição longe para testar a rejeição |
| WhatsApp/SMS para o cliente | Caixa de mensagens simulada na tela de rastreio |
| Lojas, motoristas e pedidos | Dados de demonstração (`scripts/seed.py`) |
| Operação real por um mês | Simulador do piloto com entregas sintéticas |
| Publicação na internet | Tudo roda localmente (`rodar.bat`) |

**Fora do escopo:** teste de campo, publicação do sistema, integração com lojas reais, envio real de mensagens, roteirização automática, app nativo e login forte.

## 3. Decisões técnicas

| Decisão | Escolha | Por quê |
|---|---|---|
| Linguagem/API | Python + FastAPI | Todos conhecem Python; a FastAPI gera a documentação da API sozinha em `/docs` |
| Banco | SQLite com SQLAlchemy | Roda sem instalar nada |
| Front-end | HTML + JS puro, sem *build* | Qualquer um do grupo edita |
| Geocerca | Raio de 150 m (haversine) e precisão de até 100 m | Cobre prédio e condomínio sem aceitar baixa "da esquina" |
| PIN | 4 dígitos, PBKDF2 com *salt*, 5 tentativas | Fácil de ditar; nem o banco guarda o PIN em claro |
| ETA | Distância em linha reta / 25 km/h + 6 min por parada | Simples de explicar; parâmetros ajustáveis |
| Offline | Fila no `localStorage`, com a foto reduzida a 1280 px | Funciona em qualquer navegador |
| Horários | Banco em UTC; telas em horário de Brasília | Evita erro de fuso |

## 4. Cronograma (uma parte por aula)

| Aula | Período | O que apresentamos | Trabalho da semana |
|---|---|---|---|
| 1 | hoje, 03/11 | Planejamento: problema, escopo simulado, arquitetura e cronograma | Base do sistema (já construída) |
| 2 | 10–16/11 | **Fluxo de entrega:** app do motorista, geocerca, PIN e modo sem sinal, com demo ao vivo dos cenários | Roteiro de cenários tirados das queixas reais; ajustes de usabilidade; início do simulador |
| 3 | 17–23/11 | **Exceções e atendimento:** aviso de atraso, rastreio e contestação, painel do SAC, API das lojas e LGPD | Tabela de dados pessoais × regra LGPD; demo da contestação de ponta a ponta |
| 4 | 24–30/11 | **Piloto simulado e conclusões:** controle × sistema nos 3 KPIs, Laudon revisitado e lições | Simulador do piloto, gráficos e conclusão |

**Responsáveis:** o grupo inteiro participa de todas as aulas e de todas as partes; a divisão das falas é feita a cada apresentação.

**Observação:** a base do código das aulas 2 e 3 já existe. O trabalho dessas semanas é preparar os cenários, ajustar e entender o código para apresentar. O item novo de verdade é o simulador da aula 4, por isso ele começa em paralelo já na semana 2.

## 5. Critérios de aceite

1. Uma baixa sem foto, fora da geocerca ou com PIN errado **nunca** vira "entregue". Os testes em `tests/test_regras.py` cobrem isso.
2. Toda contestação mostra ao SAC foto, distância, horário e confirmação do PIN em uma única tela.
3. O painel calcula os 3 KPIs: contestações por mil entregas, % de entregas na 1ª tentativa e tempo médio de resposta do SAC.
4. Um registro feito sem sinal é enviado sozinho quando a rede volta.
5. O cliente recebe a nova janela **antes** de passar o horário prometido, quando a previsão indica atraso.
6. O simulador mostra a diferença entre os grupos de controle e do sistema nos 3 KPIs, com as premissas explícitas.

## 6. Riscos do projeto

| Risco | Impacto | Mitigação |
|---|---|---|
| Simulação parecer artificial | Banca questiona a validade | Cenários baseados nas queixas reais do Reclame Aqui; premissas do simulador declaradas |
| Prazo de 4 semanas | Última parte incompleta | Cada aula fecha uma parte demonstrável; o simulador começa na semana 2 |
| Resultados do simulador dependem das premissas | Números "fabricados" | Mostrar análise de sensibilidade: o resultado muda pouco se a premissa variar? |
| Demo ao vivo falhar | Apresentação travada | `rodar.bat` testado antes; prints de reserva |

## 7. Mapeamento com o modelo de Laudon

- **Gestão:** a regra "nenhuma baixa sem evidência" está em `services/baixa.py` e os parâmetros em `config.py`.
- **Organização:** o novo processo de baixa (estados em `models.py`) e o novo processo do SAC (fila de ocorrências e resolução).
- **Tecnologia:** app web com foto, posição e PIN, API REST e banco relacional.
- **Soluções de negócio:** medidas pelos KPIs em `services/sac.py::calcular_kpis` e comparadas no simulador.
