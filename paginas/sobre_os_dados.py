"""Página 4: Sobre os dados (indicadores, faixas, limitações e tratamento)."""

import pandas as pd
import streamlit as st

import comum as c

base = c.carregar_base()
ind = c.indicadores(base)

st.title("Sobre os dados")
c.intro(
    "Definição dos indicadores, faixas usadas nos gráficos, limitações e tratamento da base. "
    "Os valores de referência abaixo são da base completa (sem filtros)."
)

c.aviso(
    "<b>Dados simulados.</b> A própria descrição da base no Kaggle informa que os dados são "
    "simulados. O painel é um exercício analítico: os resultados não podem ser generalizados para "
    "uma escola real e mostram associação, não causa."
)

# ---------------------------------------------------------------------------
st.markdown("### Indicadores")
indicadores = pd.DataFrame(
    [
        ["Taxa de baixo desempenho (principal)",
         "estudantes com nota < 60 ÷ estudantes do grupo",
         f"média geral {c.fmt_pct(ind['taxa_baixo'])}; comparação entre faixas de jogo, estudo e perfil",
         "Coordenação e orientação: decidir em quais perfis priorizar o acompanhamento"],
        ["Nota média por faixa de jogo",
         "soma das notas ÷ estudantes da faixa (faixas de meia hora de jogo)",
         f"média geral {c.fmt_num(ind['nota_media'], 1)}",
         "Coordenação, pais e estudantes: ver a partir de quantas horas de jogo a nota média cai"],
        ["Taxa de jogo excessivo",
         "estudantes com mais de 5 h de jogo por dia ÷ total",
         f"base completa {c.fmt_pct(ind['taxa_jogo_excessivo'])}",
         "Orientação: dimensionar ações sobre rotina e uso de jogos"],
        ["Taxa de estudo insuficiente",
         "estudantes com menos de 4 h de estudo por dia ÷ total",
         f"base completa {c.fmt_pct(ind['taxa_estudo_insuf'])}",
         "Coordenação: planejar monitorias e apoio à organização do estudo"],
        ["Taxa do perfil de risco",
         "estudantes com mais de 5 h de jogo e menos de 4 h de estudo ÷ total",
         f"base completa {c.fmt_pct(ind['taxa_perfil'])} (n = {c.fmt_n(ind['n_perfil'])})",
         "Coordenação e orientação: tamanho do público prioritário do acompanhamento"],
    ],
    columns=["Indicador", "Fórmula", "Referência de comparação", "Quem usa e para decidir o quê"],
)
c.tabela(indicadores, ["20%", "24%", "24%", "32%"])
st.caption(
    "Periodicidade proposta: semestral (a base é um recorte único, sem data; numa escola real, "
    "o levantamento de horas seria repetido a cada semestre). Corte de baixo desempenho: nota "
    "abaixo de 60, escolhido pelo grupo, porque a base não define aprovação."
)

# ---------------------------------------------------------------------------
st.markdown("### Dicionário das faixas")
faixas = pd.DataFrame(
    [
        ["Uso de jogo", "Leve", "até 2 h de jogo por dia", c.fmt_n((base.uso_jogo == "Leve").sum())],
        ["Uso de jogo", "Moderado", "mais de 2 h a 5 h", c.fmt_n((base.uso_jogo == "Moderado").sum())],
        ["Uso de jogo", "Excessivo", "mais de 5 h", c.fmt_n((base.uso_jogo == "Excessivo").sum())],
        ["Nível de estudo", "Insuficiente", "menos de 4 h de estudo por dia",
         c.fmt_n((base.nivel_estudo == "Insuficiente").sum())],
        ["Nível de estudo", "Médio", "4 h a 7 h", c.fmt_n((base.nivel_estudo == "Médio").sum())],
        ["Nível de estudo", "Alto", "mais de 7 h", c.fmt_n((base.nivel_estudo == "Alto").sum())],
        ["Faixa etária", "16 a 18 / 19 a 21 / 22 a 24 anos", "idade informada na base",
         " / ".join(c.fmt_n((base.faixa_etaria == f).sum())
                    for f in ["16 a 18 anos", "19 a 21 anos", "22 a 24 anos"])],
        ["Nível de estresse", "Baixo / Médio / Alto",
         "gerado por regra na base: alto = estudo > 7 h e sono < 6 h; baixo = jogo > 5 h; médio = resto",
         " / ".join(c.fmt_n((base.nivel_estresse == f).sum()) for f in ["Baixo", "Médio", "Alto"])],
        ["Baixo desempenho", "sim / não", "nota abaixo de 60",
         f"{c.fmt_n(int(base.baixo_desempenho.sum()))} sim"],
        ["Perfil de risco", "sim / não", "mais de 5 h de jogo e menos de 4 h de estudo",
         f"{c.fmt_n(int(base.jogo_alto_estudo_baixo.sum()))} sim"],
        ["Sono insuficiente", "sim / não", "menos de 6 h de sono",
         f"{c.fmt_n(int(base.sono_insuficiente.sum()))} sim"],
    ],
    columns=["Variável", "Categoria", "Definição", "Estudantes"],
)
c.tabela(faixas, ["16%", "22%", "44%", "18%"])

# ---------------------------------------------------------------------------
col1, col2 = st.columns(2, gap="large")
with col1:
    st.markdown("### Limitações")
    st.markdown(
        """
- **Dados simulados:** a descrição da base informa que os dados foram gerados; horas de jogo,
  estudo e sono têm distribuição quase uniforme, outro sinal de simulação.
- **Sem contexto:** a base não informa período, país nem instituição.
- **Correlacional:** o painel mostra associação, não causa. Nenhum gráfico permite dizer que o
  jogo provoca a nota baixa.
- **Nota de corte 60:** escolhida pelo grupo; a base não define aprovação.
- **Sem dimensão de tempo:** é um recorte único, então não há série histórica nem comparação
  entre períodos.
- **Variáveis derivadas:** nível de estresse foi gerado a partir das horas; tempo de reação,
  dependência e uso de dispositivos são quase cópias das horas de jogo.
"""
    )
with col2:
    st.markdown("### Tratamento dos dados")
    st.markdown(
        """
- Base original: **8.000** registros e 14 colunas, sem valores ausentes nem duplicados.
- **134** notas acima de 100 (1,7%) foram limitadas a 100.
- **107** escores de dependência negativos (1,3%) foram limitados a 0.
- **98** registros com jogo + estudo + sono acima de 24 h por dia (1,2%) foram removidos.
- Base final: **7.902** estudantes. Colunas traduzidas, estresse codificado e faixas criadas
  para o painel; o identificador do estudante não entra nas análises.
"""
    )

st.markdown("### Fonte")
st.markdown(
    "Kaggle, *Gaming vs Academic Performance*, publicado por aiexplorer77: "
    "https://www.kaggle.com/datasets/aiexplorer77/gaming-vs-academic-performance. "
    "Projeto ABEX VI (Projeto Integrado III), Sistemas de Informação, UNO. Grupo: Alice Botton "
    "Dal Paz, Anthony Guilherme Cazuni da Silva, Gabriel Henrique Robette Ferri e João Vitor Canello."
)
