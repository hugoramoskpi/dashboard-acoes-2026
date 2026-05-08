from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Análise de Ações 2026", layout="wide")

st.title("Dashboard de Ações — 2026")
st.caption("Cotação, médias móveis e performance comparativa de 3 ações")


@st.cache_data(ttl=3600, show_spinner=False)
def carregar_dados(ticker: str, inicio: date, fim: date) -> pd.DataFrame:
    df = yf.download(
        ticker,
        start=inicio,
        end=fim,
        progress=False,
        auto_adjust=True,
    )
    if df.empty:
        return df
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)
    df["MM20"] = df["Close"].rolling(window=20).mean()
    df["MM50"] = df["Close"].rolling(window=50).mean()
    return df


with st.sidebar:
    st.header("Configuração")
    ticker1 = st.text_input("Ticker 1", value="AAPL", help="US: AAPL — B3: PETR4.SA")
    ticker2 = st.text_input("Ticker 2", value="MSFT")
    ticker3 = st.text_input("Ticker 3", value="PETR4.SA")

    st.divider()
    inicio = st.date_input("Data inicial", value=date(2026, 1, 1))
    fim = st.date_input("Data final", value=date.today())

    st.divider()
    st.subheader("Médias móveis")
    mostrar_mm20 = st.checkbox("MM20 (curta)", value=True)
    mostrar_mm50 = st.checkbox("MM50 (longa)", value=True)

if inicio >= fim:
    st.error("A data inicial precisa ser anterior à data final.")
    st.stop()

tickers = [t.strip().upper() for t in (ticker1, ticker2, ticker3) if t.strip()]
if len(tickers) != 3:
    st.error("Informe os 3 tickers na barra lateral.")
    st.stop()


def construir_grafico_preco(df: pd.DataFrame, ticker: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df.index, y=df["Close"], mode="lines", name="Fechamento",
            line=dict(color="#1f77b4", width=2),
        )
    )
    if mostrar_mm20:
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["MM20"], mode="lines", name="MM20",
                line=dict(color="#ff7f0e", width=1.5, dash="dash"),
            )
        )
    if mostrar_mm50:
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["MM50"], mode="lines", name="MM50",
                line=dict(color="#2ca02c", width=1.5, dash="dot"),
            )
        )
    fig.update_layout(
        title=f"{ticker} — Cotação e Médias Móveis",
        xaxis_title="Data",
        yaxis_title="Preço",
        hovermode="x unified",
        height=450,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


dados = {}
for tk in tickers:
    try:
        dados[tk] = carregar_dados(tk, inicio, fim)
    except Exception as e:
        st.error(f"Erro ao buscar {tk}: {e}")
        dados[tk] = pd.DataFrame()


abas = st.tabs(tickers)
for aba, tk in zip(abas, tickers):
    with aba:
        df = dados[tk]
        if df.empty:
            st.warning(f"Sem dados para **{tk}** no período. Verifique o ticker (B3 usa sufixo `.SA`).")
            continue

        preco_atual = float(df["Close"].iloc[-1])
        preco_inicial = float(df["Close"].iloc[0])
        variacao_pct = (preco_atual / preco_inicial - 1) * 100
        maxima = float(df["Close"].max())
        minima = float(df["Close"].min())

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Preço atual", f"{preco_atual:,.2f}", f"{variacao_pct:+.2f}%")
        c2.metric("Variação no período", f"{variacao_pct:+.2f}%")
        c3.metric("Máxima", f"{maxima:,.2f}")
        c4.metric("Mínima", f"{minima:,.2f}")

        st.plotly_chart(construir_grafico_preco(df, tk), use_container_width=True)

        st.subheader("Últimos 10 pregões")
        st.dataframe(
            df[["Open", "High", "Low", "Close", "Volume"]].tail(10).round(2),
            use_container_width=True,
        )


st.divider()
st.header("Comparativo de performance")
st.caption("Retorno percentual normalizado — todas as séries começam em 0% no início do período.")

fig_comp = go.Figure()
tem_dado = False
for tk in tickers:
    df = dados[tk]
    if df.empty:
        continue
    retorno = (df["Close"] / df["Close"].iloc[0] - 1) * 100
    fig_comp.add_trace(go.Scatter(x=df.index, y=retorno, mode="lines", name=tk))
    tem_dado = True

if tem_dado:
    fig_comp.update_layout(
        xaxis_title="Data",
        yaxis_title="Retorno (%)",
        hovermode="x unified",
        height=450,
        margin=dict(l=10, r=10, t=30, b=10),
    )
    fig_comp.add_hline(y=0, line_dash="dot", line_color="gray")
    st.plotly_chart(fig_comp, use_container_width=True)
else:
    st.info("Sem dados suficientes para o comparativo.")
