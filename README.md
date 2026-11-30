# Entrega Comprovada

Protótipo do sistema de informação proposto pelo grupo na disciplina **PCS3869 – Sistemas de Informação para Engenharia** (Poli-USP) para a Brasil Web Transportes.

**Regra central:** nenhuma baixa sem evidência. Um pedido só vira "entregue" com foto, GPS dentro da geocerca do endereço e o PIN que o cliente recebeu por mensagem.

Grupo: João Paulo Garcia · João Pedro Magalhães · Lucas Papoti

## Como rodar

Requer Python 3.10 ou mais novo.

**Windows, jeito mais fácil:** dê dois cliques em `rodar.bat`. Na primeira vez ele cria o ambiente, instala as dependências e os dados de demonstração; depois abre o navegador em http://localhost:8000. Feche a janela preta para parar.

**Windows (PowerShell), passo a passo, dentro desta pasta:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m scripts.seed --reset
uvicorn app.main:app --reload
```

**Linux/macOS:**

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.seed --reset
uvicorn app.main:app --reload
```

Abra http://localhost:8000. A página inicial tem os links para as três telas e os acessos de demonstração.

Para rodar os testes, use `python -m pytest`.

## Roteiro de demonstração (cerca de 3 minutos)

1. **Motorista:** abra `motorista.html`, entre com `mot-carlos-demo` e clique em **Sair para entrega**. Cada cliente recebe um PIN.
2. **Cliente:** em outra aba, abra `rastreio.html?codigo=BW1001&tel=0001`. Em **Caixa de mensagens (simulação)** aparece o PIN que o cliente recebeu.
3. **Motorista:** na parada 1, tire ou escolha uma foto e digite um PIN **errado**. A baixa é rejeitada. Digite o PIN certo e a entrega é confirmada.
4. **Sem sinal:** no DevTools do navegador, coloque a rede em *Offline* e registre "Cliente ausente" na parada 2. O registro fica guardado no aparelho e é enviado sozinho quando a rede volta.
5. **Cliente:** recarregue o rastreio e conteste a entrega.
6. **SAC:** abra `sac.html` e entre com `sac-demo`. A contestação aparece em **Ocorrências**. Em **Ver evidências** estão a foto, a distância até o endereço e a confirmação do PIN. Resolva a ocorrência e veja os KPIs mudarem em **Indicadores**.
7. **Piloto A/B:** no painel, abra **Piloto A/B**. Ele simula um mês em uma filial (controle × sistema) e mostra os três KPIs, o gráfico diário, os motivos das contestações e a sensibilidade às premissas. Ajuste as premissas e clique em **Rodar simulação**. Pela linha de comando: `python -m scripts.simular_piloto` gera `dados/piloto_diario.csv` e `dados/piloto_resumo.csv`.

O **modo demonstração** do app do motorista, que vem ligado, usa a posição do endereço em vez do GPS do aparelho. Assim dá para testar do computador. Desligue-o para usar o GPS real no celular. O navegador só libera o GPS em `https` ou `localhost`.

## Arquitetura

As camadas seguem as da apresentação:

| Camada | O que faz | Onde está |
|---|---|---|
| SPT: app do motorista | Captura foto, GPS, horário e PIN; guarda os registros sem sinal | `app/static/motorista.html`, `app/routers/motorista.py` |
| Validação: geocerca + PIN | Aceita a baixa só com todas as evidências e registra também as tentativas rejeitadas | `app/services/baixa.py`, `geo.py`, `pin.py` |
| Motor de exceções | Prevê o horário de chegada (ETA) de cada parada e avisa o cliente com uma nova janela antes do atraso | `app/services/excecoes.py` |
| SIG: painel do SAC | Ocorrências, evidências, KPIs do piloto e montagem de rotas | `app/static/sac.html`, `app/routers/sac.py`, `app/services/sac.py` |
| API para lojas | Status comprovado e eventos de mudança de status | `app/routers/lojas.py` (documentação em `/docs`) |
| LGPD | Prazo de guarda de foto e GPS, PIN guardado só como hash e dados mínimos para cada público | `app/services/retencao.py`, `app/serializacao.py` |

Os parâmetros (raio da geocerca, limite de erros de PIN, retenção etc.) ficam em `app/config.py` e podem ser trocados por variáveis de ambiente `EC_*`.
