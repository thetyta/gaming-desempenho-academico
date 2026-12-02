"""Funções compartilhadas pelo dashboard: dados, filtros, formatação e estilo."""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Constantes do padrão visual do projeto
# ---------------------------------------------------------------------------
DESTAQUE = "#D78438"   # única cor de destaque
CINZA = "#B9BEC6"      # demais marcas
AZUL_REF = "#1F4E79"   # só para linhas de referência
TEXTO = "#262730"
TEXTO_SEC = "#5F6670"
GRADE = "#E6E8EB"
FONTE_GRAF = "Source Sans, Source Sans 3, Source Sans Pro, Arial, sans-serif"

RODAPE = (
    "Fonte: Kaggle, Gaming vs Academic Performance (aiexplorer77). "
    "Dados simulados. A análise mostra associação, não causa."
)

ARQUIVO = (
    Path(__file__).parent
    / "dados"
    / "Base_Final_AliceDalPaz_AnthonySilva_GabrielFerri_JoaoCanello.csv"
)

ORDEM_USO = ["Leve", "Moderado", "Excessivo"]
ROTULO_USO = {
    "Leve": "Leve (até 2 h)",
    "Moderado": "Moderado (mais de 2 h a 5 h)",
    "Excessivo": "Excessivo (mais de 5 h)",
}
ORDEM_ESTUDO = ["Insuficiente", "Médio", "Alto"]
ROTULO_ESTUDO = {
    "Insuficiente": "Insuficiente (menos de 4 h)",
    "Médio": "Médio (4 h a 7 h)",
    "Alto": "Alto (mais de 7 h)",
}

# Filtros da barra lateral: chave do estado, coluna, rótulo, ordem das opções
FILTROS = [
    ("f_genero", "genero", "Gênero", ["Feminino", "Masculino", "Outro"]),
    ("f_genero_jogo", "genero_jogo", "Gênero de jogo", ["Casual", "FPS", "RPG"]),
    ("f_faixa_etaria", "faixa_etaria", "Faixa etária",
     ["16 a 18 anos", "19 a 21 anos", "22 a 24 anos"]),
    ("f_nivel_estudo", "nivel_estudo", "Nível de estudo", ORDEM_ESTUDO),
    ("f_nivel_estresse", "nivel_estresse", "Nível de estresse", ["Baixo", "Médio", "Alto"]),
]


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
@st.cache_data
def carregar_base() -> pd.DataFrame:
    return pd.read_csv(ARQUIVO)


def filtros_ativos() -> dict:
    ativos = {}
    for chave, coluna, rotulo, _ in FILTROS:
        sel = st.session_state.get(chave) or []
        if sel:
            ativos[rotulo] = sel
    return ativos


def base_filtrada() -> pd.DataFrame:
    df = carregar_base()
    for chave, coluna, _, _ in FILTROS:
        sel = st.session_state.get(chave) or []
        if sel:
            df = df[df[coluna].isin(sel)]
    return df


def tem_filtro() -> bool:
    return bool(filtros_ativos())


def descricao_recorte() -> str:
    """Texto curto da população usada nos subtítulos."""
    if not tem_filtro():
        return "todos os estudantes da base"
    partes = [f"{k.lower()}: {', '.join(v)}" for k, v in filtros_ativos().items()]
    return "recorte (" + "; ".join(partes) + ")"


# ---------------------------------------------------------------------------
# Formatação brasileira
# ---------------------------------------------------------------------------
def fmt_num(x: float, casas: int = 0) -> str:
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "sem dados"
    s = f"{x:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(x: float, casas: int = 1) -> str:
    """Recebe proporção (0 a 1) e devolve '39,6%'."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "sem dados"
    return fmt_num(100 * x, casas) + "%"


def fmt_n(n: int) -> str:
    return fmt_num(n, 0)


# ---------------------------------------------------------------------------
# Indicadores
# ---------------------------------------------------------------------------
def indicadores(df: pd.DataFrame) -> dict:
    n = len(df)
    if n == 0:
        return {"n": 0}
    return {
        "n": n,
        "taxa_baixo": df["baixo_desempenho"].mean(),
        "nota_media": df["nota"].mean(),
        "taxa_jogo_excessivo": (df["horas_jogo"] > 5).mean(),
        "taxa_estudo_insuf": (df["horas_estudo"] < 4).mean(),
        "taxa_perfil": df["jogo_alto_estudo_baixo"].mean(),
        "n_perfil": int(df["jogo_alto_estudo_baixo"].sum()),
    }


# ---------------------------------------------------------------------------
# Elementos de interface
# ---------------------------------------------------------------------------
CSS = f"""
<style>
.block-container {{ padding-top: 2.2rem; padding-bottom: 1rem; max-width: 1240px; }}
h1 {{ font-size: 2.0rem !important; line-height: 1.25 !important; }}
.intro {{ color: {TEXTO_SEC}; font-size: 1.02rem; margin: -0.4rem 0 1.0rem 0; line-height: 1.45; }}
.cards {{ display: grid; gap: 12px; margin: 0.2rem 0 1.4rem 0; }}
.card {{ border: 1px solid {GRADE}; border-radius: 10px; padding: 14px 16px 12px 16px;
        background: #FFFFFF; }}
.card.principal {{ border: 2px solid {DESTAQUE}; background: #FDF6EF; }}
.card .rot {{ font-size: 0.92rem; font-weight: 600; color: {TEXTO}; line-height: 1.25; }}
.card .val {{ font-size: 2.0rem; font-weight: 700; color: {TEXTO}; line-height: 1.15; margin: 6px 0 4px 0; }}
.card.principal .val {{ font-size: 2.9rem; }}
.card .ref {{ font-size: 0.84rem; color: {TEXTO_SEC}; line-height: 1.3; }}
.gtit {{ font-size: 1.22rem; font-weight: 700; color: {TEXTO}; line-height: 1.3; margin: 0.6rem 0 0.1rem 0; }}
.gsub {{ font-size: 0.95rem; color: {TEXTO_SEC}; line-height: 1.35; margin-bottom: 0.2rem; }}
.leitura {{ font-size: 0.98rem; color: {TEXTO}; background: #F5F6F8; border-radius: 8px;
           padding: 10px 14px; margin: 0.2rem 0 1rem 0; line-height: 1.45; }}
.aviso {{ font-size: 1.0rem; color: {TEXTO}; border-left: 4px solid {AZUL_REF};
         background: #EEF3F8; border-radius: 6px; padding: 10px 14px; margin: 0.6rem 0 1rem 0;
         line-height: 1.45; }}
table.tabela {{ width: 100%; border-collapse: collapse; font-size: 0.95rem; margin: 0.2rem 0 0.6rem 0; }}
table.tabela th {{ text-align: left; background: #F5F6F8; color: {TEXTO}; padding: 8px 10px;
                   border-bottom: 2px solid {GRADE}; font-weight: 700; }}
table.tabela td {{ padding: 8px 10px; border-bottom: 1px solid {GRADE}; vertical-align: top;
                   color: {TEXTO}; line-height: 1.4; }}
table.tabela td:first-child {{ font-weight: 600; }}
.rodape {{ font-size: 0.85rem; color: {TEXTO_SEC}; border-top: 1px solid {GRADE};
          padding-top: 10px; margin-top: 2rem; }}
.nfiltro {{ font-size: 0.95rem; background: #FDF6EF; border: 1px solid {DESTAQUE};
           border-radius: 8px; padding: 8px 10px; margin: 0.2rem 0 0.6rem 0; color: {TEXTO}; }}
</style>
"""


def aplicar_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def intro(texto: str) -> None:
    st.markdown(f'<div class="intro">{texto}</div>', unsafe_allow_html=True)


def cabecalho_grafico(titulo: str, subtitulo: str) -> None:
    st.markdown(
        f'<div class="gtit">{titulo}</div><div class="gsub">{subtitulo}</div>',
        unsafe_allow_html=True,
    )


def leitura(texto: str) -> None:
    st.markdown(f'<div class="leitura">{texto}</div>', unsafe_allow_html=True)


def aviso(texto: str) -> None:
    st.markdown(f'<div class="aviso">{texto}</div>', unsafe_allow_html=True)


def tabela(df: pd.DataFrame, larguras: list[str]) -> None:
    """Tabela HTML com quebra de linha (st.dataframe corta textos longos)."""
    import html as _html
    cab = "".join(f'<th style="width:{w}">{_html.escape(str(col))}</th>'
                  for col, w in zip(df.columns, larguras))
    linhas = "".join(
        "<tr>" + "".join(f"<td>{_html.escape(str(v))}</td>" for v in row) + "</tr>"
        for row in df.itertuples(index=False)
    )
    st.markdown(f'<table class="tabela"><thead><tr>{cab}</tr></thead><tbody>{linhas}</tbody></table>',
                unsafe_allow_html=True)


def cards(lista: list[dict], colunas: str) -> None:
    """lista: dicts com rot, val, ref e principal (bool). colunas: grid-template-columns."""
    html = [f'<div class="cards" style="grid-template-columns: {colunas};">']
    for c in lista:
        classe = "card principal" if c.get("principal") else "card"
        html.append(
            f'<div class="{classe}"><div class="rot">{c["rot"]}</div>'
            f'<div class="val">{c["val"]}</div><div class="ref">{c["ref"]}</div></div>'
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def sem_dados(df: pd.DataFrame, minimo: int = 30) -> bool:
    """Interrompe a página quando o recorte é pequeno demais."""
    if len(df) == 0:
        st.warning("Nenhum estudante atende aos filtros escolhidos. Ajuste os filtros na barra lateral.")
        st.stop()
    if len(df) < minimo:
        st.warning(
            f"O recorte tem só {fmt_n(len(df))} estudantes. Os resultados ficam instáveis; "
            "amplie os filtros para uma leitura confiável."
        )
    return False


# ---------------------------------------------------------------------------
# Plotly
# ---------------------------------------------------------------------------
def layout_base(fig: go.Figure, altura: int, **kw) -> go.Figure:
    margem = kw.pop("margin", dict(l=10, r=20, t=10, b=10))
    fig.update_layout(
        height=altura,
        separators=",.",
        font=dict(family=FONTE_GRAF, size=14, color=TEXTO),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=margem,
        showlegend=False,
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=GRADE,
                        font=dict(family=FONTE_GRAF, size=13, color=TEXTO)),
        **kw,
    )
    fig.update_xaxes(showgrid=False, linecolor=GRADE, tickfont=dict(color=TEXTO_SEC),
                     title_font=dict(color=TEXTO_SEC, size=14), zeroline=False,
                     automargin=True, title_standoff=12)
    fig.update_yaxes(automargin=True, title_standoff=10, showgrid=True, gridcolor=GRADE, gridwidth=1, linecolor=GRADE,
                     tickfont=dict(color=TEXTO_SEC), title_font=dict(color=TEXTO_SEC, size=14),
                     zeroline=False)
    return fig


def mostrar(fig: go.Figure) -> None:
    st.plotly_chart(fig, width="stretch", theme=None,
                    config={"displayModeBar": False})


def correlacao_parcial(df: pd.DataFrame, coluna: str,
                       controles=("horas_jogo", "horas_estudo")) -> float:
    """Correlação entre os resíduos da nota e da variável após regredir nos controles."""
    X = np.column_stack([np.ones(len(df))] + [df[c].to_numpy(float) for c in controles])

    def residuo(y):
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        return y - X @ b

    rx = residuo(df[coluna].to_numpy(float))
    ry = residuo(df["nota"].to_numpy(float))
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def barras_taxa(rotulos, valores, ns, destaque, media, rot_media, altura=300) -> go.Figure:
    """Barras horizontais de taxa (0 a 1) com rótulo direto e linha de referência."""
    eixo_y = [f"{r}<br><span style='font-size:12px;color:{TEXTO_SEC}'>n = {fmt_n(n)}</span>"
              for r, n in zip(rotulos, ns)]
    fig = go.Figure(
        go.Bar(
            y=eixo_y, x=valores, orientation="h", width=0.42,
            marker=dict(color=[DESTAQUE if d else CINZA for d in destaque], cornerradius=4),
            customdata=np.column_stack([list(rotulos), list(ns)]),
            hovertemplate="<b>%{x:.1%}</b> abaixo de 60<br>%{customdata[0]}"
                          "<br>n = %{customdata[1]}<extra></extra>",
        )
    )
    for y, v in zip(eixo_y, valores):
        fig.add_annotation(x=v, y=y, text=f"<b>{fmt_pct(v)}</b>", showarrow=False,
                           xanchor="left", xshift=6, bgcolor="rgba(255,255,255,0.9)",
                           borderpad=2, font=dict(size=15, color=TEXTO))
    fig.add_shape(type="line", yref="paper", y0=0, y1=1, x0=media, x1=media, layer="below",
                  line=dict(color=AZUL_REF, width=2))
    fig.add_annotation(x=media, y=1.0, yref="paper", yanchor="bottom", showarrow=False,
                       text=f"{rot_media}: {fmt_pct(media)}", xanchor="left", xshift=4,
                       font=dict(color=AZUL_REF, size=13))
    layout_base(fig, altura, margin=dict(l=10, r=20, t=34, b=10))
    fig.update_xaxes(title_text="Estudantes com nota abaixo de 60", tickformat=".0%",
                     range=[0, 1.16], showgrid=True, gridcolor=GRADE,
                     tickvals=[0, 0.25, 0.5, 0.75, 1.0])
    fig.update_yaxes(autorange="reversed", showgrid=False, title_text="",
                     tickfont=dict(size=14, color=TEXTO))
    return fig


def aviso_filtro_estresse() -> None:
    """Ressalva exibida quando o filtro de nível de estresse está ativo."""
    if st.session_state.get("f_nivel_estresse"):
        st.warning(
            "Filtro de nível de estresse ativo. Na base, o estresse foi gerado por regra a partir "
            "das horas (baixo = jogo acima de 5 h; alto = estudo acima de 7 h e sono abaixo de 6 h), "
            "então este recorte elimina faixas inteiras de jogo, estudo e sono. Os títulos dos "
            "gráficos descrevem a base completa e podem não valer para este recorte."
        )
