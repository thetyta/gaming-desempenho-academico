# Dashboard: Tempo de jogo e desempenho acadêmico

Dashboard da AV2 do projeto ABEX VI (UNO, Sistemas de Informação). Grupo: Alice Botton Dal Paz,
Anthony Guilherme Cazuni da Silva, Gabriel Henrique Robette Ferri e João Vitor Canello.

Base: Kaggle, *Gaming vs Academic Performance* (aiexplorer77), 7.902 estudantes após o tratamento.
Os dados são simulados e a análise é correlacional (mostra associação, não causa).

## Estrutura

```
app.py                 ponto de entrada: navegação, filtros da barra lateral e rodapé
comum.py               leitura da base, filtros, indicadores, formatação e estilo dos gráficos
paginas/               uma página por arquivo (cada uma com URL própria)
  visao_geral.py       indicadores e os três gráficos principais
  perfil_risco.py      perfil de risco (jogo > 5 h e estudo < 4 h)
  outros_fatores.py    sono e frequência x variáveis que repetem as horas
  sobre_os_dados.py    indicadores, faixas, limitações e tratamento
dados/                 base final em CSV (lida pelo app)
capturas/              capturas de tela de cada página
analise/               notebook final, artigo e bases (ver abaixo)
.streamlit/config.toml tema claro e cor de destaque
requirements.txt       dependências
```

## Análise (pasta `analise/`)

- `Analise_AliceDalPaz_AnthonySilva_GabrielFerri_JoaoCanello.ipynb`: notebook final executado (tratamento, análise exploratória, ponto de virada,
  origem do nível de estresse, indicadores e Machine Learning).
- `Artigo_AliceDalPaz_AnthonySilva_GabrielFerri_JoaoCanello.docx` / `.pdf`: artigo final da AV2.
- `Base_Original_AliceDalPaz_AnthonySilva_GabrielFerri_JoaoCanello.csv`: CSV do Kaggle sem alteração (lido pelo notebook).
- `Base_Final_AliceDalPaz_AnthonySilva_GabrielFerri_JoaoCanello.csv`: base tratada usada no painel e nos modelos (gerada pelo notebook).

Para reproduzir, abra o notebook dentro de `analise/` e execute todas as células
(pandas, numpy, matplotlib, seaborn, scikit-learn).

## Como rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate          # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

O navegador abre em http://localhost:8501.

## Como publicar no Streamlit Community Cloud

1. Entre em https://share.streamlit.io com a conta do GitHub e clique em **Create app** (ou **New app**).
2. Escolha **Deploy a public app from GitHub**, selecione o repositório, a branch (`main`) e, em
   **Main file path**, o arquivo `app.py`.
3. Em **App URL**, defina o subdomínio `gaming-desempenho-academico`, para que o link fique
   https://gaming-desempenho-academico.streamlit.app.
4. Em **Advanced settings**, escolha Python 3.12 (ou a versão mais recente oferecida) e clique em **Deploy**.
5. A cada novo envio (push) para o GitHub, o app é atualizado sozinho.

Se o app ficar algum tempo sem acesso, o Community Cloud o coloca em espera; basta abrir o link e
clicar no botão para reativá-lo.
