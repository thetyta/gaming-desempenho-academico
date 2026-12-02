"""Página 3: Outros fatores (sono e frequência x variáveis que repetem as horas)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comum as c

df = c.base_filtrada()

st.title("Outros fatores: o que acrescenta além das horas de jogo e de estudo")
c.intro(
    "Muitas variáveis da base parecem associadas à nota, mas parte delas só repete a informação "
    "das horas de jogo e de estudo. Para separar uma coisa da outra, comparamos a correlação com a "
    "nota antes e depois de descontar as horas de jogo e de estudo (correlação parcial)."
)
c.sem_dados(df)
c.aviso_filtro_estresse()

recorte = c.descricao_recorte()
n_txt = c.fmt_n(len(df))

VARS = [
    ("horas_sono", "Horas de sono", True),
    ("frequencia_pct", "Frequência às aulas", True),
    ("estresse_num", "Nível de estresse*", False),
    ("tempo_reacao_ms", "Tempo de reação", False),
    ("escore_dependencia", "Escore de dependência", False),
    ("uso_dispositivos_h", "Uso de dispositivos", False),
]
d = df.assign(estresse_num=df["nivel_estresse"].map({"Baixo": 1, "Médio": 2, "Alto": 3}))

linhas = []
for col, nome, proprio in VARS:
    if d[col].nunique() < 2 or len(d) < 30:
        linhas.append((nome, proprio, np.nan, np.nan))
        continue
    simples = d[col].corr(d["nota"])
    parcial = c.correlacao_parcial(d, col)
    linhas.append((nome, proprio, simples, parcial))
tab = pd.DataFrame(linhas, columns=["nome", "proprio", "simples", "parcial"])
validas = tab.dropna()

c.cabecalho_grafico(
    "Sono e frequência têm associação própria com a nota; estresse, tempo de reação, dependência "
    "e dispositivos só repetem as horas",
    f"Correlação com a nota antes e depois de descontar as horas de jogo e de estudo · {recorte}, "
    f"n = {n_txt}",
)
st.markdown(
    f"<div class='gsub'><span style='color:#8C939D;font-size:1.1rem'>&#9675;</span> correlação simples"
    f"&nbsp;&nbsp;&nbsp;<span style='color:{c.DESTAQUE};font-size:1.1rem'>&#9679;</span>"
    f"<span style='color:{c.CINZA};font-size:1.1rem'>&#9679;</span> depois de descontar as horas "
    f"de jogo e de estudo</div>",
    unsafe_allow_html=True,
)

fig = go.Figure()
for _, r in validas.iterrows():
    fig.add_trace(go.Scatter(x=[r.simples, r.parcial], y=[r.nome, r.nome], mode="lines",
                             line=dict(color="#D5D8DD", width=2), hoverinfo="skip"))
fig.add_trace(go.Scatter(
    x=validas["simples"], y=validas["nome"], mode="markers",
    marker=dict(size=13, color="#FFFFFF", line=dict(color="#8C939D", width=2)),
    hovertemplate="%{y}<br>Correlação simples: <b>%{x:.2f}</b><extra></extra>",
))
fig.add_trace(go.Scatter(
    x=validas["parcial"], y=validas["nome"], mode="markers",
    marker=dict(size=15, color=[c.DESTAQUE if p else c.CINZA for p in validas["proprio"]],
                line=dict(color="#FFFFFF", width=2)),
    hovertemplate="%{y}<br>Depois de descontar as horas: <b>%{x:.2f}</b><extra></extra>",
))
fig.add_vline(x=0, line=dict(color="#9AA0A8", width=1))
for _, r in tab.iterrows():
    txt = ("sem variação no recorte" if np.isnan(r.simples)
           else f"{c.fmt_num(r.simples + 0.0, 2)}  &#8594;  <b>{c.fmt_num(0.0 if abs(r.parcial) < 0.005 else r.parcial, 2)}</b>")
    fig.add_annotation(x=1.0, xref="paper", xanchor="left", xshift=14, y=r.nome, showarrow=False,
                       text=txt, font=dict(size=14, color=c.TEXTO), align="left")
fig.add_annotation(x=1.0, xref="paper", xanchor="left", xshift=14, y=1.0, yref="paper",
                   yanchor="bottom", showarrow=False, text="antes  &#8594;  depois",
                   font=dict(size=12, color=c.TEXTO_SEC))
c.layout_base(fig, 360, margin=dict(l=10, r=190, t=30, b=10))
fig.update_xaxes(title_text="Correlação com a nota (de -1 a 1; 0 = nenhuma associação)",
                 range=[-0.75, 0.85], dtick=0.25, tickformat=".2f", showgrid=True,
                 gridcolor=c.GRADE)
fig.update_yaxes(categoryorder="array", categoryarray=[t[1] for t in VARS],
                 autorange="reversed", showgrid=False)
c.mostrar(fig)

c.leitura(
    "<b>Em linguagem simples:</b> entre estudantes com as mesmas horas de jogo e de estudo, quem "
    "dorme mais e frequenta mais as aulas tende a ter nota maior, e essa associação fica até mais "
    "forte depois do desconto. Já estresse, tempo de reação, dependência e uso de dispositivos "
    "quase não se associam à nota quando as horas são iguais: eles carregam a mesma informação "
    "das horas de jogo e de estudo e não acrescentam nada além delas."
)

# ---------------------------------------------------------------------------
# Nota média por faixa de sono e de frequência
# ---------------------------------------------------------------------------
def colunas_faixa(serie, cortes, rotulos, titulo_x):
    faixa = pd.cut(serie, cortes, labels=rotulos, right=False, include_lowest=True)
    g = df.groupby(faixa, observed=True)["nota"].agg(["mean", "size"])
    g = g[g["size"] >= 10]
    topo = g["mean"].idxmax() if len(g) else None
    fig = go.Figure(go.Bar(
        x=[str(i) for i in g.index], y=g["mean"], width=0.45,
        marker=dict(color=[c.DESTAQUE if i == topo else c.CINZA for i in g.index], cornerradius=4),
        text=[f"<b>{c.fmt_num(v, 1)}</b>" for v in g["mean"]], textposition="inside",
        insidetextanchor="start", textangle=0, textfont=dict(size=14, color=c.TEXTO), customdata=g["size"],
        hovertemplate="%{x}<br>Nota média <b>%{y:.1f}</b><br>n = %{customdata:,.0f}<extra></extra>",
    ))
    media = df["nota"].mean()
    fig.add_shape(type="line", xref="paper", x0=0, x1=1, y0=media, y1=media, layer="below",
                  line=dict(color=c.AZUL_REF, width=2))
    c.layout_base(fig, 300, margin=dict(l=10, r=10, t=24, b=10))
    fig.update_xaxes(title_text=titulo_x)
    fig.update_yaxes(title_text="Nota média (0 a 100)", range=[0, 100], dtick=20)
    return fig


media_txt = (f"linha azul: média {'do recorte' if c.tem_filtro() else 'geral'}, "
             f"{c.fmt_num(df['nota'].mean(), 1)}")
col1, col2 = st.columns(2, gap="large")
with col1:
    c.cabecalho_grafico("Quem dorme mais tem nota média maior",
                        f"Nota média por faixa de horas de sono · {recorte}, n = {n_txt} · {media_txt}")
    c.mostrar(colunas_faixa(df["horas_sono"], [4, 5, 6, 7, 8, 9.01],
                            ["4 a 5 h", "5 a 6 h", "6 a 7 h", "7 a 8 h", "8 a 9 h"],
                            "Horas de sono por noite"))
with col2:
    c.cabecalho_grafico("Quem frequenta mais as aulas tem nota média maior",
                        f"Nota média por faixa de frequência · {recorte}, n = {n_txt} · {media_txt}")
    c.mostrar(colunas_faixa(df["frequencia_pct"], [60, 70, 80, 90, 100.01],
                            ["60% a 70%", "70% a 80%", "80% a 90%", "90% a 100%"],
                            "Frequência às aulas"))

c.aviso(
    "<b>* Sobre o nível de estresse:</b> na base, ele foi gerado por regra a partir das horas "
    "(alto = estudo acima de 7 h e sono abaixo de 6 h; baixo = jogo acima de 5 h; médio = o "
    "resto). Por isso parece muito associado à nota, mas não explica nada: depois de descontar as "
    "horas, a correlação praticamente some. No painel, ele serve apenas como filtro."
)
