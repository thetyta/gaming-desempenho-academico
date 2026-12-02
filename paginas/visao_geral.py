"""Página 1: Visão geral (indicadores e os três gráficos da história)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comum as c

base = c.carregar_base()
df = c.base_filtrada()

st.title("Tempo de jogo e desempenho acadêmico")
c.intro(
    "Painel para a coordenação pedagógica e a orientação educacional decidirem em quais perfis "
    "concentrar o acompanhamento e quais hábitos incentivar. Os filtros da barra lateral valem "
    "para todas as páginas."
)
c.sem_dados(df)
c.aviso_filtro_estresse()

ind = c.indicadores(df)
ref = c.indicadores(base)
c.cards(
    [
        {"rot": "Taxa de baixo desempenho", "val": c.fmt_pct(ind["taxa_baixo"]),
         "ref": f"estudantes com nota abaixo de 60<br>base completa: {c.fmt_pct(ref['taxa_baixo'])}",
         "principal": True},
        {"rot": "Nota média", "val": c.fmt_num(ind["nota_media"], 1),
         "ref": f"escala de 0 a 100<br>base completa: {c.fmt_num(ref['nota_media'], 1)}"},
        {"rot": "Jogo excessivo", "val": c.fmt_pct(ind["taxa_jogo_excessivo"]),
         "ref": f"mais de 5 h de jogo por dia<br>base completa: {c.fmt_pct(ref['taxa_jogo_excessivo'])}"},
        {"rot": "Estudo insuficiente", "val": c.fmt_pct(ind["taxa_estudo_insuf"]),
         "ref": f"menos de 4 h de estudo por dia<br>base completa: {c.fmt_pct(ref['taxa_estudo_insuf'])}"},
        {"rot": "Perfil de risco", "val": c.fmt_pct(ind["taxa_perfil"]),
         "ref": f"jogo &gt; 5 h e estudo &lt; 4 h<br>n = {c.fmt_n(ind['n_perfil'])}<br>"
                f"base completa: {c.fmt_pct(ref['taxa_perfil'])}"},
    ],
    "1.45fr 1fr 1fr 1fr 1.15fr",
)

recorte = c.descricao_recorte()
n_txt = c.fmt_n(len(df))

# ---------------------------------------------------------------------------
# (a) Ponto de virada
# ---------------------------------------------------------------------------
faixa = np.minimum(np.floor(df["horas_jogo"] * 2) / 2, 7.5)
g = df.assign(faixa=faixa).groupby("faixa")["nota"].agg(["mean", "size"]).reset_index()
g = g[g["size"] >= 10]

c.cabecalho_grafico(
    "Até 2 horas de jogo por dia a nota média se mantém; acima disso, ela cai a cada meia hora",
    f"Nota média por faixa de meia hora de jogo diário · {recorte}, n = {n_txt}",
)
cores = [c.DESTAQUE if f < 2 else c.CINZA for f in g["faixa"]]
rotulos_x = [f"{c.fmt_num(f, 1)} a {c.fmt_num(f + 0.5, 1)} h" for f in g["faixa"]]
fig = go.Figure(
    go.Bar(
        x=g["faixa"] + 0.25,
        y=g["mean"],
        width=0.34,
        marker=dict(color=cores, cornerradius=4),
        text=[c.fmt_num(v, 0) for v in g["mean"]],
        textposition="outside",
        textfont=dict(size=13, color=c.TEXTO),
        cliponaxis=False,
        customdata=np.column_stack([rotulos_x, g["size"]]),
        hovertemplate="<b>Nota média %{y:.1f}</b><br>Jogo: %{customdata[0]}"
                      "<br>n = %{customdata[1]:,.0f}<extra></extra>",
    )
)
fig.add_vline(x=2, line=dict(color=c.AZUL_REF, width=2))
fig.add_annotation(x=2, y=1.0, yref="paper", text="2 h de jogo", showarrow=False,
                   xanchor="left", xshift=6, yanchor="top",
                   font=dict(color=c.AZUL_REF, size=13))
c.layout_base(fig, 380)
fig.update_xaxes(title_text="Horas de jogo por dia (faixas de meia hora)",
                 tickmode="array", tickvals=list(range(0, 9)),
                 ticktext=[f"{h} h" for h in range(0, 9)], range=[-0.1, 8.1])
fig.update_yaxes(title_text="Nota média (0 a 100)", range=[0, 100], dtick=20)
c.mostrar(fig)

# ---------------------------------------------------------------------------
# (b) Taxa < 60 por uso de jogo  |  (c) mapa de calor estudo x jogo
# ---------------------------------------------------------------------------
col_b, col_c = st.columns([1, 1.15], gap="large")

with col_b:
    t = (df.groupby("uso_jogo")["baixo_desempenho"].agg(["mean", "size"])
         .reindex(c.ORDEM_USO).dropna().reset_index())
    media = df["baixo_desempenho"].mean()
    c.cabecalho_grafico(
        "Quanto mais horas de jogo, maior a parcela de estudantes com nota abaixo de 60",
        f"Taxa de baixo desempenho (nota abaixo de 60) por uso de jogo · {recorte}, n = {n_txt}",
    )
    rot_media = "Média do recorte" if c.tem_filtro() else "Média geral"
    fig = c.barras_taxa([c.ROTULO_USO[u] for u in t["uso_jogo"]], t["mean"], t["size"],
                        [u == "Excessivo" for u in t["uso_jogo"]], media, rot_media, 330)
    c.mostrar(fig)

with col_c:
    piv = df.pivot_table(index="nivel_estudo", columns="uso_jogo", values="baixo_desempenho",
                         aggfunc=["mean", "size"])
    linhas = [e for e in c.ORDEM_ESTUDO if e in df["nivel_estudo"].unique()]
    taxa = piv["mean"].reindex(index=linhas, columns=c.ORDEM_USO)
    cont = piv["size"].reindex(index=linhas, columns=c.ORDEM_USO).fillna(0)

    c.cabecalho_grafico(
        "Com mais de 7 h de estudo, a taxa abaixo de 60 fica baixa mesmo entre quem joga muito",
        f"Taxa de baixo desempenho por combinação de horas de estudo e de jogo · {recorte}, n = {n_txt}",
    )
    xlab = ["Leve<br>(até 2 h)", "Moderado<br>(2 h a 5 h)", "Excessivo<br>(mais de 5 h)"]
    ylab = [c.ROTULO_ESTUDO[e].replace(" (", "<br>(") for e in linhas]
    escala = [[0.0, "#FBF3EA"], [0.5, "#E8A96B"], [1.0, "#9A5214"]]
    fig = go.Figure(
        go.Heatmap(
            z=taxa.values, x=xlab, y=ylab, zmin=0, zmax=1, colorscale=escala,
            xgap=2, ygap=2, customdata=cont.values,
            hovertemplate="Estudo %{y}<br>Jogo %{x}<br><b>%{z:.1%}</b> abaixo de 60"
                          "<br>n = %{customdata:,.0f}<extra></extra>",
            colorbar=dict(title=dict(text="Abaixo<br>de 60", font=dict(size=12, color=c.TEXTO_SEC)),
                          tickformat=".0%", tickvals=[0, 0.5, 1], thickness=12, len=0.9,
                          outlinewidth=0, tickfont=dict(size=12, color=c.TEXTO_SEC)),
        )
    )
    for i, e in enumerate(linhas):
        for j, u in enumerate(c.ORDEM_USO):
            n = int(cont.loc[e, u])
            v = taxa.loc[e, u]
            if n == 0 or pd.isna(v):
                txt, cor = "sem dados", c.TEXTO_SEC
            else:
                txt = f"<b>{c.fmt_pct(v)}</b><br>n = {c.fmt_n(n)}"
                cor = "#FFFFFF" if v >= 0.6 else c.TEXTO
            fig.add_annotation(x=xlab[j], y=ylab[i], text=txt, showarrow=False,
                               font=dict(size=14, color=cor))
    c.layout_base(fig, 330, margin=dict(l=10, r=10, t=10, b=10))
    fig.update_xaxes(title_text="Horas de jogo por dia", side="bottom")
    fig.update_yaxes(title_text="Horas de estudo por dia", autorange="reversed", showgrid=False)
    c.mostrar(fig)

# Frase de leitura do mapa de calor (calculada no recorte)
partes = []
if "Insuficiente" in taxa.index and cont.loc["Insuficiente", "Excessivo"] > 0:
    partes.append(
        f"entre quem estuda menos de 4 h e joga mais de 5 h, "
        f"<b>{c.fmt_pct(taxa.loc['Insuficiente', 'Excessivo'])}</b> ficam abaixo de 60"
    )
if "Alto" in taxa.index:
    alto = taxa.loc["Alto"].dropna()
    if len(alto):
        partes.append(
            f"entre quem estuda mais de 7 h, a taxa vai de {c.fmt_pct(alto.min())} a "
            f"<b>{c.fmt_pct(alto.max())}</b>, qualquer que seja o tempo de jogo"
        )
if partes:
    texto = "; ".join(partes)
    c.leitura(
        "<b>Leitura:</b> " + texto[0].upper() + texto[1:] + ". Horas de estudo e de jogo aparecem "
        "juntas: o risco se concentra em quem combina muito jogo com pouco estudo."
    )

c.aviso(
    "<b>Para a decisão:</b> o acompanhamento rende mais se focar em quem joga mais de 5 h "
    "<i>e</i> estuda menos de 4 h por dia (página Perfil de risco). Como a taxa fica baixa entre "
    "quem estuda mais de 7 h, a mensagem para pais e estudantes é garantir horas de estudo, "
    "não apenas proibir o jogo."
)
