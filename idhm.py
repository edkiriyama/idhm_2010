import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt
import requests
from google import genai
from google.genai import types

# 1. Configuração da página
st.set_page_config(
    page_title="IDHM - Índice de Desenvolvimento Humano",
    page_icon="📊",
    layout="wide"
)

# 2. Carregamento dos dados com Cache
@st.cache_data
def carregar_dados():
    # Ajuste o caminho caso o arquivo esteja dentro de uma subpasta 
    df = pd.read_csv("data/idhm_2010_tratado.csv")
    return df

df = carregar_dados()

# Ordem hierárquica padrão para filtros e gráficos
ordem_classes = [
    'Alto Desenvolvimento Humano',
    'Médio Desenvolvimento Humano',
    'Baixo Desenvolvimento Humano'
]

# 3. Barra Lateral (Filtros em Cascata)
st.sidebar.header('Filtros')

df_filtrado = df.copy()

# Filtro 1: Estado (UF)
ufs_disponiveis = sorted(df_filtrado['uf'].unique())
categorias_uf = st.sidebar.multiselect(
    'Estado (UF)', 
    options=ufs_disponiveis,
    placeholder="Todos os estados"
)
if categorias_uf:
    df_filtrado = df_filtrado[df_filtrado['uf'].isin(categorias_uf)]

# Filtro 2: Classe de IDHM (ordenado de Alto para Baixo)
classes_disponiveis = [c for c in ordem_classes if c in df_filtrado['classe'].unique()]
categorias_classe = st.sidebar.multiselect(
    'Classe de IDHM', 
    options=classes_disponiveis,
    placeholder="Todas as classes"
)
if categorias_classe:
    df_filtrado = df_filtrado[df_filtrado['classe'].isin(categorias_classe)]

# Filtro 3: Município
municipios_disponiveis = sorted(df_filtrado['municipio'].unique())
categorias_municipio = st.sidebar.multiselect(
    'Município', 
    options=municipios_disponiveis,
    placeholder="Todos os municípios"
)
if categorias_municipio:
    df_filtrado = df_filtrado[df_filtrado['municipio'].isin(categorias_municipio)]

# 4. Cabeçalho e Metodologia
st.title("IDHM - Índice de Desenvolvimento Humano")

with st.expander("ℹ️ O que é o IDHM? (Clique para expandir a metodologia)", expanded=False):
    st.markdown("""
    **Links importantes:** [PNUD Brasil - O que é o IDHM](https://www.undp.org/pt/brazil/o-que-%C3%A9-o-idhm)

    O **Índice de Desenvolvimento Humano Municipal (IDHM)** é uma medida composta de indicadores de três dimensões do desenvolvimento humano: **longevidade, educação e renda**. O índice varia de 0 a 1 — quanto mais próximo de 1, maior o desenvolvimento humano.

    O IDHM brasileiro segue as mesmas três dimensões do IDH Global, mas vai além: adequa a metodologia global ao contexto brasileiro e à disponibilidade de indicadores nacionais. Embora meçam os mesmos fenômenos, os indicadores levados em conta no IDHM são mais adequados para avaliar o desenvolvimento dos municípios brasileiros. Assim, o IDHM — incluindo seus três componentes (**IDHM Longevidade**, **IDHM Educação** e **IDHM Renda**) — conta um pouco da história dos municípios em três importantes dimensões do desenvolvimento humano durante duas décadas da história brasileira.
    """)

st.divider()

# 5. Linha de KPIs (Métricas Principais)
col1, col2, col3, col4, col5 = st.columns(5)

total_municipios = len(df_filtrado)
media_idhm = df_filtrado['idhm'].mean() if total_municipios > 0 else 0
media_edu = df_filtrado['idhm_educacao'].mean() if total_municipios > 0 else 0
media_long = df_filtrado['idhm_longevidade'].mean() if total_municipios > 0 else 0
media_renda = df_filtrado['idhm_renda'].mean() if total_municipios > 0 else 0

with col1:
    st.metric(label="Municípios", value=f"{total_municipios:,}".replace(",", "."))

with col2:
    st.metric(label="IDHM Médio", value=f"{media_idhm:.3f}")

with col3:
    st.metric(label="IDHM Educação", value=f"{media_edu:.3f}")

with col4:
    st.metric(label="IDHM Longevidade", value=f"{media_long:.3f}")

with col5:
    st.metric(label="IDHM Renda", value=f"{media_renda:.3f}")

st.divider()

# 6. Seção: Correlação entre os Pilares do IDHM
st.subheader("Correlação entre os Pilares do IDHM")

proporcao_sec1 = [1.8, 1.0]
col_graf1, col_texto1 = st.columns(proporcao_sec1, gap="large")

with col_graf1:
    if len(df_filtrado) > 1:
        paleta_classes = {
            'Alto Desenvolvimento Humano': '#2ca02c',
            'Médio Desenvolvimento Humano': '#1f77b4',
            'Baixo Desenvolvimento Humano': '#ff7f0e'
        }

        fig_scatter, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))

        # Gráfico 1: Renda x Educação
        sns.scatterplot(
            data=df_filtrado,
            x='idhm_educacao',
            y='idhm_renda',
            hue='classe',
            hue_order=ordem_classes,
            palette=paleta_classes,
            alpha=0.65,
            s=25,
            ax=axes[0],
            legend=False
        )
        axes[0].set_title('Renda × Educação', fontsize=11.5, fontweight='bold')
        axes[0].set_xlabel('IDHM Educação', fontsize=9.5)
        axes[0].set_ylabel('IDHM Renda', fontsize=9.5)
        axes[0].grid(True, linestyle='--', alpha=0.3)

        # Gráfico 2: Renda x Longevidade
        sns.scatterplot(
            data=df_filtrado,
            x='idhm_longevidade',
            y='idhm_renda',
            hue='classe',
            hue_order=ordem_classes,
            palette=paleta_classes,
            alpha=0.65,
            s=25,
            ax=axes[1],
            legend=False
        )
        axes[1].set_title('Renda × Longevidade', fontsize=11.5, fontweight='bold')
        axes[1].set_xlabel('IDHM Longevidade', fontsize=9.5)
        axes[1].set_ylabel('IDHM Renda', fontsize=9.5)
        axes[1].grid(True, linestyle='--', alpha=0.3)

        # Gráfico 3: Educação x Longevidade
        sns.scatterplot(
            data=df_filtrado,
            x='idhm_longevidade',
            y='idhm_educacao',
            hue='classe',
            hue_order=ordem_classes,
            palette=paleta_classes,
            alpha=0.65,
            s=25,
            ax=axes[2],
            legend=True
        )
        axes[2].set_title('Educação × Longevidade', fontsize=11.5, fontweight='bold')
        axes[2].set_xlabel('IDHM Longevidade', fontsize=9.5)
        axes[2].set_ylabel('IDHM Educação', fontsize=9.5)
        axes[2].grid(True, linestyle='--', alpha=0.3)

        # Legenda única centralizada abaixo dos três gráficos
        handles, labels = axes[2].get_legend_handles_labels()
        axes[2].get_legend().remove()
        fig_scatter.legend(
            handles,
            labels,
            loc='lower center',
            ncol=3,
            frameon=False,
            bbox_to_anchor=(0.5, -0.08),
            fontsize=9.5
        )

        plt.tight_layout()
        st.pyplot(fig_scatter, use_container_width=True)
        plt.close(fig_scatter)
    else:
        st.info("Selecione mais de um município nos filtros para visualizar os gráficos de dispersão.")

with col_texto1:
    st.markdown("#### Principais Insights")
    st.markdown("""
    * **Renda × Educação (Relação mais forte):** Apresenta a nuvem mais estreita e inclinada; maiores níveis de renda municipal caminham diretamente junto com melhores índices educacionais.
    * **Renda × Longevidade:** Mesmo municípios com Renda baixa (`0,40` a `0,55`) já atingem patamares intermediários de Longevidade (`0,67` a `0,80`), mostrando que avanços básicos de saúde superam a geração de renda local.
    * **Educação × Longevidade:** Exibe maior dispersão vertical — para uma mesma faixa de longevidade (ex.: `0,75`), a educação varia amplamente de `0,25` a `0,65`, confirmando a educação como o maior gargalo estrutural.
    * **Alto Desenvolvimento (verde):** Exige desempenho simultaneamente elevado nos três eixos (Renda > `0,80`, Longevidade > `0,85` e Educação > `0,73`).
    """)

st.divider()

# 7. Seção: Distribuição por Classe e Estatística Descritiva
st.subheader("Distribuição por Classe e Estatística Descritiva")

col_dist, col_desc, col_analise2 = st.columns([1.1, 1.2, 1], gap="medium")

with col_dist:
    st.markdown("#### Municípios por Classe")
    if len(df_filtrado) > 0:
        contagem_classes = (
            df_filtrado['classe']
            .value_counts()
            .reindex(ordem_classes, fill_value=0)
            .reset_index()
        )
        contagem_classes.columns = ['Classe', 'Quantidade']
        contagem_classes['Percentual'] = (contagem_classes['Quantidade'] / len(df_filtrado) * 100).round(1)
        contagem_classes['Texto'] = contagem_classes.apply(
            lambda r: f"{r['Quantidade']:,}".replace(",", ".") + f" ({r['Percentual']}%)", axis=1
        )

        fig_bar = px.bar(
            contagem_classes,
            x='Quantidade',
            y='Classe',
            orientation='h',
            text='Texto',
            color='Classe',
            color_discrete_map={
                'Alto Desenvolvimento Humano': '#2ca02c',
                'Médio Desenvolvimento Humano': '#1f77b4',
                'Baixo Desenvolvimento Humano': '#ff7f0e'
            }
        )
        fig_bar.update_traces(textposition='outside', cliponaxis=False)
        fig_bar.update_layout(
            showlegend=False,
            xaxis_title="Nº de Municípios",
            yaxis_title="",
            height=280,
            margin=dict(l=0, r=60, t=10, b=10)
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.warning("Nenhum dado encontrado para os filtros selecionados.")

with col_desc:
    st.markdown("#### Estatística Descritiva")
    if len(df_filtrado) > 0:
        cols_numericas = {
            'idhm': 'IDHM',
            'idhm_educacao': 'Educação',
            'idhm_longevidade': 'Longevidade',
            'idhm_renda': 'Renda'
        }
        df_desc = df_filtrado[list(cols_numericas.keys())].rename(columns=cols_numericas).describe().round(2)
        df_desc.index = ['Contagem', 'Média', 'Desvio Padrão', 'Mínimo', '25% (Q1)', 'Mediana (50%)', '75% (Q3)', 'Máximo']
        
        st.dataframe(df_desc, use_container_width=True, height=318)

with col_analise2:
    st.markdown("#### Diagnóstico Estatístico")
    st.markdown("""
    * **Concentração na faixa Média:** No panorama nacional, **98,6%** dos municípios (`5.488`) estão no nível Médio; **Alto** (`44`) e **Baixo** (`32`) representam juntos menos de **1,5%**.
    * **Educação como gargalo:** Apresenta a menor média (`0,56`), o piso mais crítico (`0,21`) e a maior dispersão (`std = 0,09`) entre todos os pilares.
    * **Longevidade consolidada:** Lidera com média `0,80`, menor desigualdade (`std = 0,04`) e piso elevado (`0,67`).
    * **Equilíbrio média × mediana:** A proximidade entre média e `50%` em todos os pilares indica distribuições sem distorções extremas.
    """)

st.divider()

# 8. Seção: Ranking Médio por Estado (UF)
st.subheader("Ranking Médio por Estado (UF)")

if len(df_filtrado) > 0:
    colunas_media = ['idhm', 'idhm_educacao', 'idhm_longevidade', 'idhm_renda']
    df_idhm_estado = df_filtrado.groupby('uf', as_index=False)[colunas_media].mean().round(3)

    def idhm_class(row):
        if row['idhm'] >= 0.8:
            return 'Alto Desenvolvimento Humano'
        elif row['idhm'] <= 0.499:
            return 'Baixo Desenvolvimento Humano'
        else:
            return 'Médio Desenvolvimento Humano'

    df_idhm_estado['classe'] = df_idhm_estado.apply(idhm_class, axis=1)

    def plot_ranking_uf(df_estado, coluna, titulo):
        df_ord = df_estado.sort_values(by=coluna, ascending=False)
        paleta = sns.color_palette('mako', len(df_ord)).as_hex()
        
        fig = px.bar(
            df_ord,
            x='uf',
            y=coluna,
            color='uf',
            color_discrete_sequence=paleta,
            hover_data={'classe': True, coluna: ':.3f'},
            title=titulo
        )
        fig.update_layout(
            showlegend=False,
            xaxis_title="",
            yaxis_title="Média",
            yaxis_range=[0, 1],
            xaxis_tickangle=-45,
            height=340,
            margin=dict(l=10, r=10, t=40, b=10)
        )
        return fig

    col_uf1, col_uf2 = st.columns(2, gap="medium")
    with col_uf1:
        st.plotly_chart(plot_ranking_uf(df_idhm_estado, 'idhm', '1. IDHM Geral por Estado'), use_container_width=True)
    with col_uf2:
        st.plotly_chart(plot_ranking_uf(df_idhm_estado, 'idhm_longevidade', '2. IDHM - Longevidade por Estado'), use_container_width=True)

    col_uf3, col_uf4 = st.columns(2, gap="medium")
    with col_uf3:
        st.plotly_chart(plot_ranking_uf(df_idhm_estado, 'idhm_educacao', '3. IDHM - Educação por Estado'), use_container_width=True)
    with col_uf4:
        st.plotly_chart(plot_ranking_uf(df_idhm_estado, 'idhm_renda', '4. IDHM - Renda (Riqueza) por Estado'), use_container_width=True)

    st.markdown("#### Análise Comparativa entre Estados")
    st.markdown("""
    * **Destaque único no Alto Desenvolvimento:** O **Distrito Federal** lidera todos os indicadores e é a única UF com média geral acima de `0,80` (**Alto Desenvolvimento Humano**).
    * **Polarização Regional:** Os estados do **Sul, Sudeste e Centro-Oeste** ocupam as 11 primeiras posições no IDHM geral, enquanto **Norte e Nordeste** concentram as menores médias (entre `0,56` e `0,64`).
    * **Escala padronizada (0 a 1):** Ao comparar os gráficos na mesma escala, fica visível que a **Longevidade** mantém patamar elevado em todo o país, enquanto **Educação** e **Renda** explicam a maior parte da distância entre o topo e a base do ranking.
    """)

st.divider()

# Função com cache para carregar a malha geográfica (GeoJSON) dos estados brasileiros
@st.cache_data
def carregar_geojson_brasil():
    url = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

# 9. Seção: Distribuição Espacial por Estado (Mapa Coroplético)
st.subheader("Distribuição Espacial por Estado (UF)")

if len(df_filtrado) > 0:
    proporcao_mapa = [1.6, 1.0]
    col_mapa, col_analise_mapa = st.columns(proporcao_mapa, gap="large")

    with col_mapa:
        opcoes_mapa = {
            'IDHM Geral': 'idhm',
            'IDHM - Educação': 'idhm_educacao',
            'IDHM - Longevidade': 'idhm_longevidade',
            'IDHM - Renda': 'idhm_renda'
        }
        indicador_selecionado = st.radio(
            "Selecione o indicador para visualizar no mapa:",
            options=list(opcoes_mapa.keys()),
            horizontal=True
        )
        coluna_mapa = opcoes_mapa[indicador_selecionado]

        try:
            geojson_br = carregar_geojson_brasil()

            fig_mapa = px.choropleth(
                df_idhm_estado,
                geojson=geojson_br,
                locations='uf',
                featureidkey='properties.name',
                color=coluna_mapa,
                color_continuous_scale='RdYlGn',
                range_color=[0.45, 0.90],
                hover_name='uf',
                hover_data={
                    'uf': False,
                    'classe': True,
                    'idhm': ':.3f',
                    'idhm_educacao': ':.3f',
                    'idhm_longevidade': ':.3f',
                    'idhm_renda': ':.3f'
                },
                labels={
                    'idhm': 'IDHM Geral',
                    'idhm_educacao': 'Educação',
                    'idhm_longevidade': 'Longevidade',
                    'idhm_renda': 'Renda',
                    'classe': 'Classificação'
                }
            )
            fig_mapa.update_geos(
                fitbounds="locations",
                visible=False
            )
            fig_mapa.update_layout(
                height=460,
                margin=dict(l=0, r=0, t=10, b=0),
                coloraxis_colorbar=dict(title=indicador_selecionado)
            )
            st.plotly_chart(fig_mapa, use_container_width=True)

        except Exception as e:
            st.error(f"Não foi possível carregar a malha geográfica do mapa: {e}")

    with col_analise_mapa:
        st.markdown("#### Leitura Espacial e Regional")
        st.markdown("""
        * **Contraste Norte–Sul imediato:** A escala semântica evidencia a divisão territorial — estados do **Centro-Sul** concentram-se nos tons **amarelo-esverdeados** (acima de `0,68`), enquanto **Norte e Nordeste** predominam em tons **alaranjados/avermelhados** (`0,56` a `0,64`).
        * **Destaque do Distrito Federal:** Aparece em **verde escuro** no centro do país como a única unidade federativa na faixa de **Alto Desenvolvimento Humano** (`0,824`).
        * **Mudança de camada (Educação vs. Longevidade):** Ao alternar o seletor acima para **Longevidade**, o mapa inteiro fica predominantemente **verde** (`> 0,76`). Já em **Educação**, o Norte e o Nordeste ficam em **vermelho intenso**, apontando visualmente o principal gargalo regional.
        """)

st.divider()

# 10. Seção: Assistente IA (Converse com os Dados via Gemini)
st.subheader("🤖 Assistente Analítico (Converse com os Dados)")
st.caption("Faça perguntas em linguagem natural sobre municípios, estados, rankings ou comparações com base nos filtros ativos.")

# Busca a chave nos secrets (local ou Streamlit Cloud)
api_key = st.secrets.get("GEMINI_API_KEY", None)
if not api_key:
    api_key = st.sidebar.text_input(
        "🔑 Google Gemini API Key",
        type="password",
        help="Cole sua chave do Google AI Studio para ativar o chatbot."
    )

if not api_key:
    st.info("Configure `GEMINI_API_KEY` em `.streamlit/secrets.toml` (ou nos Secrets do Streamlit Cloud) para ativar o assistente.")
else:
    client = genai.Client(api_key=api_key)

    # Ferramenta Python (Tool Calling) para consultar o DataFrame filtrado sob demanda
    def consultar_dados_idhm(
        uf: str = None,
        municipio: str = None,
        classe: str = None,
        ordenar_por: str = "idhm",
        ascendente: bool = False,
        limite: int = 10
    ) -> str:
        """Consulta e filtra a tabela de IDHM 2010 dos municípios brasileiros conforme os filtros ativos no dashboard."""
        resultado = df_filtrado.copy()
        if uf:
            resultado = resultado[resultado['uf'].str.contains(uf, case=False, na=False)]
        if municipio:
            resultado = resultado[resultado['municipio'].str.contains(municipio, case=False, na=False)]
        if classe:
            resultado = resultado[resultado['classe'].str.contains(classe, case=False, na=False)]
        if ordenar_por in resultado.columns:
            resultado = resultado.sort_values(by=ordenar_por, ascending=ascendente)

        if resultado.empty:
            return "Nenhum município encontrado com esses critérios nos filtros atuais."

        return resultado.head(min(limite, 25)).to_markdown(index=False)

    # Contexto dinâmico com as métricas dos filtros ativos
    resumo_contexto = f"""
    Você é um analista de dados especialista no Índice de Desenvolvimento Humano Municipal (IDHM 2010 - Brasil).
    Responda sempre em português, de forma clara, objetiva e baseada exclusivamente nos dados fornecidos.

    Contexto atual dos filtros aplicados no dashboard:
    - Total de municípios filtrados: {len(df_filtrado)}
    - Média IDHM Geral: {df_filtrado['idhm'].mean():.3f}
    - Média IDHM Educação: {df_filtrado['idhm_educacao'].mean():.3f}
    - Média IDHM Longevidade: {df_filtrado['idhm_longevidade'].mean():.3f}
    - Média IDHM Renda: {df_filtrado['idhm_renda'].mean():.3f}

    Sempre que o usuário perguntar sobre municípios específicos, rankings, maiores/menores valores ou filtros por estado/classe, utilize a ferramenta `consultar_dados_idhm` antes de responder.
    """

    # Inicializa o histórico da conversa na sessão
    if "mensagens_chat" not in st.session_state:
        st.session_state.mensagens_chat = [
            {
                "role": "assistant",
                "content": "Olá! Posso ajudar você a explorar os dados do IDHM 2010. Pergunte, por exemplo: *'Quais os 5 municípios com maior IDHM Educação?'* ou *'Compare os piores municípios de São Paulo'*."
            }
        ]

    # Botão para limpar histórico
    _, col_chat_btn = st.columns([5, 1])
    with col_chat_btn:
        if st.button("🗑️ Limpar chat", use_container_width=True):
            st.session_state.mensagens_chat = [st.session_state.mensagens_chat[0]]
            st.rerun()

    # Renderiza as mensagens anteriores
    for msg in st.session_state.mensagens_chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Caixa de entrada do chat
    if pergunta := st.chat_input("Digite sua pergunta sobre os dados do IDHM..."):
        st.session_state.mensagens_chat.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.markdown(pergunta)

        with st.chat_message("assistant"):
            with st.spinner("Analisando os dados..."):
                try:
                    historico_gemini = [
                        types.Content(
                            role="user" if m["role"] == "user" else "model",
                            parts=[types.Part.from_text(text=m["content"])]
                        )
                        for m in st.session_state.mensagens_chat
                    ]

                    resposta = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=historico_gemini,
                        config=types.GenerateContentConfig(
                            system_instruction=resumo_contexto,
                            tools=[consultar_dados_idhm],
                            temperature=0.2
                        )
                    )
                    texto_resposta = resposta.text
                except Exception as e:
                    texto_resposta = f"Erro ao consultar o Gemini: {e}"

                st.markdown(texto_resposta)
                st.session_state.mensagens_chat.append({"role": "assistant", "content": texto_resposta})
