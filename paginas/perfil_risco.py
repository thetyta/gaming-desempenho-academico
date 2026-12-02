"""Página 2: Perfil de risco (jogo > 5 h e estudo < 4 h)."""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

import comum as c

base = c.carregar_base()
df = c.base_filtrada()

st.title("Perfil de risco: muito jogo e pouco estudo")
c.intro(
    "O perfil de risco reúne quem joga <b>mais de 5 h</b> e estuda <b>menos de 4 h</b> por dia. "
    "É o grupo onde o acompanhamento pedagógico tem mais a oferecer."
)
c.sem_dados(df)
c.aviso_filtro_estresse()

recorte = c.descricao_recorte()
n_txt = c.fmt_n(len(df))
dentro = df[df["jogo_alto_estudo_baixo"] == 1]
fora = df[df["jogo_alto_estudo_baixo"] == 0]
ref_dentro = base.loc[base["jogo_alto_estudo_baixo"] == 1, "baixo_desempenho"].mean()
ref_fora = base.loc[base["jogo_alto_estudo_baixo"] == 0, "baixo_desempenho"].mean()

c.cards(
    [
        {"rot": "Estudantes no perfil de risco",
         "val": f"{c.fmt_n(len(dentro))} <span style='font-size:1.1rem;font-weight:600'>"
                f"({c.fmt_pct(len(dentro) / len(df))})</span>",
         "ref": f"jogo &gt; 5 h e estudo &lt; 4 h por dia<br>base completa: "
                f"{c.fmt_n(int(base['jogo_alto_estudo_baixo'].sum()))} "
                f"({c.fmt_pct(base['jogo_alto_estudo_baixo'].mean())})"},
        {"rot": "Taxa de baixo desempenho no perfil",
         "val": c.fmt_pct(dentro["baixo_desempenho"].mean()) if len(dentro) else "sem dados",
         "ref": f"nota abaixo de 60 entre os do perfil<br>base completa: {c.fmt_pct(ref_dentro)}",
         "principal": True},
        {"rot": "Taxa de baixo desempenho nos demais",
         "val": c.fmt_pct(fora["baixo_desempenho"].mean()) if len(fora) else "sem dados",
         "ref": f"nota abaixo de 60 fora do perfil<br>base completa: {c.fmt_pct(ref_fora)}"},
    ],
    "1fr 1.25fr 1fr",
)

if len(dentro) == 0:
    st.info(
        "Nenhum estudante do recorte está no perfil de risco. O perfil exige menos de 4 h de "
        "estudo e mais de 5 h de jogo; com nível de estudo Médio ou Alto, ou estresse Médio ou "
        "Alto (que a regra da base só atribui a quem joga até 5 h), ele fica vazio."
    )
else:
    # -----------------------------------------------------------------------
    # Dentro x fora do perfil
    # -----------------------------------------------------------------------
    c.cabecalho_grafico(
        "No perfil de risco, quase todos ficam abaixo de 60, bem acima dos demais estudantes",
        f"Taxa de baixo desempenho dentro e fora do perfil · {recorte}, n = {n_txt}",
    )
    grupos = [("No perfil de risco", dentro), ("Demais estudantes", fora)]
    grupos = [(g, d) for g, d in grupos if len(d)]
    media = df["baixo_desempenho"].mean()
    fig = c.barras_taxa([g for g, _ in grupos], [d["baixo_desempenho"].mean() for _, d in grupos],
                        [len(d) for _, d in grupos], [g.startswith("No") for g, _ in grupos],
                        media, "Média do recorte" if c.tem_filtro() else "Média geral", 250)
    c.mostrar(fig)

    # -----------------------------------------------------------------------
    # Composição: taxa do perfil por grupo
    # -----------------------------------------------------------------------
    taxa_geral = df["jogo_alto_estudo_baixo"].mean()
    c.cabecalho_grafico(
        "O perfil aparece em proporção parecida em todos os grupos: o que o define são os hábitos",
        f"Parcela de cada grupo que está no perfil de risco · {recorte}, n = {n_txt} · "
        f"linha azul: parcela no {'recorte' if c.tem_filtro() else 'total'}, {c.fmt_pct(taxa_geral)}",
    )
    dims = [("genero", "Gênero", ["Feminino", "Masculino", "Outro"]),
            ("genero_jogo", "Gênero de jogo", ["Casual", "FPS", "RPG"]),
            ("faixa_etaria", "Faixa etária", ["16 a 18 anos", "19 a 21 anos", "22 a 24 anos"])]
    fig = make_subplots(rows=1, cols=3, shared_yaxes=True, horizontal_spacing=0.05,
                        subplot_titles=[d[1] for d in dims])
    vmax = taxa_geral
    for k, (col, nome, ordem) in enumerate(dims, start=1):
        t = df.groupby(col)["jogo_alto_estudo_baixo"].agg(["mean", "size"]).reindex(ordem).dropna()
        vmax = max(vmax, t["mean"].max())
        fig.add_trace(
            go.Bar(
                x=[f"<b>{c.fmt_pct(v)}</b><br>{g}<br><span style='font-size:11px'>n = {c.fmt_n(n)}</span>"
                   for g, v, n in zip(t.index, t["mean"], t["size"])],
                y=t["mean"], width=0.4,
                marker=dict(color=c.CINZA, cornerradius=4),
                customdata=t.index,
                hovertemplate="%{customdata}<br><b>%{y:.1%}</b> no perfil de risco<extra></extra>",
            ),
            row=1, col=k,
        )
        fig.add_hline(y=taxa_geral, line=dict(color=c.AZUL_REF, width=2), row=1, col=k)
    c.layout_base(fig, 330, margin=dict(l=10, r=10, t=36, b=10))
    fig.update_yaxes(tickformat=".0%", range=[0, max(0.05, vmax * 1.2)], nticks=5)
    fig.update_xaxes(tickfont=dict(size=13, color=c.TEXTO))
    fig.update_yaxes(title_text="Parcela no perfil", row=1, col=1)
    fig.update_annotations(font=dict(size=15, color=c.TEXTO))
    c.mostrar(fig)

    # Leitura calculada
    resumo = []
    for col, nome, ordem in dims:
        t = df.groupby(col)["jogo_alto_estudo_baixo"].mean().reindex(ordem).dropna()
        if len(t) > 1:
            resumo.append(f"{nome.lower()}: de {c.fmt_pct(t.min())} a {c.fmt_pct(t.max())}")
    if resumo:
        c.leitura(
            "<b>Leitura:</b> a parcela no perfil varia pouco entre os grupos ("
            + "; ".join(resumo)
            + "). Gênero, gênero de jogo e idade não indicam quem está no perfil; o que indica são "
            "as horas de jogo e de estudo, que a escola pode perguntar e acompanhar."
        )

c.aviso(
    "<b>Uso responsável:</b> o perfil serve para oferecer apoio, nunca para rotular o estudante. "
    "Ele indica onde há mais chance de nota baixa, não o motivo: a análise é correlacional e os "
    "dados são simulados."
)

st.markdown("#### Como usar o perfil")
st.markdown(
    """
- **Coordenação e orientação:** levantar as horas de jogo e de estudo (questionário semestral) e
  priorizar conversas de acompanhamento com quem combina mais de 5 h de jogo e menos de 4 h de estudo.
- **Pais e estudantes:** o foco é aumentar as horas de estudo e organizar a rotina; reduzir o jogo
  sozinho, sem estudo, não aparece associado a notas altas.
- **Revisão:** acompanhar a cada semestre se a taxa do perfil e a taxa de baixo desempenho mudam.
"""
)
