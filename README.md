# Dashboard de Ações — 2026

Aplicativo web em Streamlit para acompanhar cotação, médias móveis (MM20 e MM50)
e performance comparativa de 3 ações no ano de 2026.

## Pré-requisitos

- Python 3.11+
- Conexão com a internet (dados via Yahoo Finance)

## Instalação

```powershell
pip install -r requirements.txt
```

## Como rodar

```powershell
streamlit run app.py
```

O app abre automaticamente em `http://localhost:8501`.

## Como usar

Na barra lateral:

- Informe **3 tickers** (defaults: `AAPL`, `MSFT`, `PETR4.SA`)
  - Ações dos EUA: use o ticker direto (`AAPL`, `MSFT`, `GOOGL`)
  - Ações da B3: adicione o sufixo `.SA` (`PETR4.SA`, `VALE3.SA`, `ITUB4.SA`)
  - Cripto: use formato Yahoo (`BTC-USD`, `ETH-USD`)
- Ajuste o período (default: 01/01/2026 até hoje)
- Ative/desative as médias móveis MM20 e MM50

Cada aba mostra preço atual, variação no período, máxima/mínima, gráfico
interativo de cotação com médias móveis, e tabela com os últimos 10 pregões.
Abaixo das abas há um gráfico comparativo de retorno percentual.

## Observações

- Os dados são buscados em tempo real via `yfinance` e ficam em cache por 1 hora.
- Períodos curtos (< 50 dias úteis) deixam a MM50 parcial — comportamento esperado.
