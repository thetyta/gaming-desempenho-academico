"""Dashboard ABEX VI: Tempo de jogo e desempenho acadêmico.

Rodar localmente:  streamlit run app.py
"""

import streamlit as st

import comum

st.set_page_config(
    page_title="Tempo de jogo e desempenho acadêmico",
    page_icon=":material/sports_esports:",
    layout="wide",
    initial_sidebar_state="expanded",
)
comum.aplicar_css()

paginas = [
    st.Page("paginas/visao_geral.py", title="Visão geral", default=True),
    st.Page("paginas/perfil_risco.py", title="Perfil de risco", url_path="perfil-de-risco"),
    st.Page("paginas/outros_fatores.py", title="Outros fatores", url_path="outros-fatores"),
    st.Page("paginas/sobre_os_dados.py", title="Sobre os dados", url_path="sobre-os-dados"),
]
navegacao = st.navigation(paginas, position="sidebar")

# ---------------------------------------------------------------------------
# Filtros (barra lateral, valem para todas as páginas)
# ---------------------------------------------------------------------------
base = comum.carregar_base()


def limpar_filtros():
    for chave, *_ in comum.FILTROS:
        st.session_state[chave] = []


with st.sidebar:
    st.markdown("### Filtros")
    st.caption("Sem seleção, o filtro considera todos.")
    for chave, coluna, rotulo, opcoes in comum.FILTROS:
        st.multiselect(rotulo, opcoes, key=chave, placeholder="Todos")
        if coluna == "nivel_estresse":
            st.caption(
                "Atenção: o nível de estresse da base foi gerado a partir das horas de "
                "jogo, estudo e sono. Use só como recorte; ele não explica a nota."
            )
    filtrada = comum.base_filtrada()
    st.markdown(
        f'<div class="nfiltro"><b>{comum.fmt_n(len(filtrada))}</b> de '
        f'{comum.fmt_n(len(base))} estudantes no recorte</div>',
        unsafe_allow_html=True,
    )
    st.button("Limpar filtros", on_click=limpar_filtros, width="stretch")

navegacao.run()

st.markdown(f'<div class="rodape">{comum.RODAPE}</div>', unsafe_allow_html=True)
