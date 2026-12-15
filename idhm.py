import json
import requests
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
from google import genai
from google.genai import types

# 1. Configuração da página
st.set_page_config(
    page_title="IDHM - Índice de Desenvolvimento Humano",
    page_icon="📊",
    layout="wide"
)

# 2. Carregamento dos dados e malha geográfica com Cache
@st.cache_data
def carregar_dados():
    df = pd.read_csv("data/idhm_2010_tratado.csv")
    return df

@st.cache_data
def carregar_geojson_brasil():
    url = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

df = carregar_dados()

ordem_classes = [
    'Alto Desenvolvimento Humano',
    'Médio Desenvolvimento Humano',
    'Baixo Desenvolvimento Humano'
]

# 3. Barra Lateral: Filtros Dinâmicos e Chave da API
st.sidebar.header("Filtros")

estados_disponiveis = ["Todos os estados"] + sorted(df['uf'].dropna().unique().tolist())
estado_selecionado = st.sidebar.selectbox("Estado (UF)", estados_disponiveis)

df_temp_classe = df if estado_selecionado == "Todos os estados" else df[df['uf'] == estado_selecionado]
classes_presentes = [c for c in ordem_classes if c in df_temp_classe['classe'].unique()]
classes_disponiveis = ["Todas as classes"] + classes_presentes
classe_selecionada = st.sidebar.selectbox("Classe de IDHM", classes_disponiveis)

df_temp_mun = df_temp_classe if classe_selecionada == "Todas as classes" else df_temp_classe[df_temp_classe['classe'] == classe_selecionada]
municipios_disponiveis = ["Todos os municípios"] + sorted(df_temp_mun['municipio'].dropna().unique().tolist())
municipio_selecionado = st.sidebar.selectbox("Município", municipios_disponiveis)

# Aplicação dos filtros no DataFrame principal
df_filtrado = df.copy()
if estado_selecionado != "Todos os estados":
    df_filtrado = df_filtrado[df_filtrado['uf'] == estado_selecionado]
if classe_selecionada != "Todas as classes":
    df_filtrado = df_filtrado[df_filtrado['classe'] == classe_selecionada]
if municipio_selecionado != "Todos os municípios":
    df_filtrado = df_filtrado[df_filtrado['municipio'] == municipio_selecionado]

# Leitura da chave da API Gemini (Secrets ou input na barra lateral)
api_key = st.secrets.get("GEMINI_API_KEY", None)
if api_key:
    api_key = api_key.strip()
else:
    st.sidebar.divider()
    api_key = st.sidebar.text_input(
        "🔑 Google Gemini API Key",
        type="password",
        help="Cole sua chave do Google AI Studio para ativar as análises dinâmicas e o chatbot."
    )
    if api_key:
        api_key = api_key.strip()

# Agregação por Estado (UF) no recorte filtrado (usada nos rankings, mapa e resumo da IA)
def classificar_idhm(valor):
    if valor >= 0.800:
        return 'Alto Desenvolvimento Humano'
    elif valor >= 0.500:
        return 'Médio Desenvolvimento Humano'
    else:
        return 'Baixo Desenvolvimento Humano'

if len(df_filtrado) > 0:
    df_idhm_estado = (
        df_filtrado.groupby('uf', as_index=False)[['idhm', 'idhm_educacao', 'idhm_longevidade', 'idhm_renda']]
        .mean()
    )
    df_idhm_estado['classe'] = df_idhm_estado['idhm'].apply(classificar_idhm)
else:
    df_idhm_estado = pd.DataFrame(columns=['uf', 'idhm', 'idhm_educacao', 'idhm_longevidade', 'idhm_renda', 'classe'])

# 4. Motor de Análises Dinâmicas com IA (Cacheado por recorte filtrado)
@st.cache_data(show_spinner=False)
def gerar_analises_dinamicas(resumo_json: str, chave_api: str) -> dict | None:
    """Gera os 4 blocos de análise textual do dashboard em uma única chamada estruturada ao Gemini."""
    if not chave_api:
        return None
    try:
        client = genai.Client(api_key=chave_api)
        prompt = f"""
        Você é um cientista de dados especialista em indicadores socioeconômicos brasileiros (IDHM 2010).
        Com base EXCLUSIVAMENTE nos dados resumidos do filtro atual abaixo, gere 4 blocos curtos de análise em Markdown (3 a 4 bullet points cada, usando **negrito** nos termos-chave e crases nos números, ex: `0,750`).
        Seja objetivo, analítico e adapte o texto exatamente ao recorte filtrado (se for apenas 1 estado, 1 classe ou 1 município, comente especificamente sobre esse recorte).

        Dados do recorte atual:
        {resumo_json}

        Retorne APENAS um JSON válido com estas exatas 4 chaves (strings em Markdown com bullet points `* `):
        {{
            "insights_correlacao": "...",
            "diagnostico_estatistico": "...",
            "analise_estados": "...",
            "leitura_espacial": "..."
        }}
        """
        resposta = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2
            )
        )
        return json.loads(resposta.text)
    except Exception:
        return None

if len(df_filtrado) > 0:
    corr_matrix = df_filtrado[['idhm_educacao', 'idhm_longevidade', 'idhm_renda']].corr() if len(df_filtrado) > 1 else None
    dist_classes = df_filtrado['classe'].value_counts().to_dict()
    top_estados = (
        df_idhm_estado.sort_values(by='idhm', ascending=False)[['uf', 'idhm', 'idhm_educacao', 'idhm_longevidade', 'idhm_renda']]
        .head(5)
        .to_dict(orient='records')
    )
    base_estados = (
        df_idhm_estado.sort_values(by='idhm', ascending=True)[['uf', 'idhm', 'idhm_educacao', 'idhm_longevidade', 'idhm_renda']]
        .head(5)
        .to_dict(orient='records')
    )

    resumo_filtro = {
        "filtros_ativos": {
            "estado": estado_selecionado,
            "classe": classe_selecionada,
            "municipio": municipio_selecionado
        },
        "total_municipios": int(len(df_filtrado)),
        "estados_presentes": df_filtrado['uf'].unique().tolist(),
        "distribuicao_classes": dist_classes,
        "estatisticas": {
            "idhm_geral": {
                "media": round(float(df_filtrado['idhm'].mean()), 3),
                "min": round(float(df_filtrado['idhm'].min()), 3),
                "max": round(float(df_filtrado['idhm'].max()), 3),
                "std": round(float(df_filtrado['idhm'].std()), 3) if len(df_filtrado) > 1 else 0.0
            },
            "educacao": {
                "media": round(float(df_filtrado['idhm_educacao'].mean()), 3),
                "min": round(float(df_filtrado['idhm_educacao'].min()), 3),
                "max": round(float(df_filtrado['idhm_educacao'].max()), 3),
                "std": round(float(df_filtrado['idhm_educacao'].std()), 3) if len(df_filtrado) > 1 else 0.0
            },
            "longevidade": {
                "media": round(float(df_filtrado['idhm_longevidade'].mean()), 3),
                "min": round(float(df_filtrado['idhm_longevidade'].min()), 3),
                "max": round(float(df_filtrado['idhm_longevidade'].max()), 3),
                "std": round(float(df_filtrado['idhm_longevidade'].std()), 3) if len(df_filtrado) > 1 else 0.0
            },
            "renda": {
                "media": round(float(df_filtrado['idhm_renda'].mean()), 3),
                "min": round(float(df_filtrado['idhm_renda'].min()), 3),
                "max": round(float(df_filtrado['idhm_renda'].max()), 3),
                "std": round(float(df_filtrado['idhm_renda'].std()), 3) if len(df_filtrado) > 1 else 0.0
            },
        },
        "correlacoes": {
            "renda_educacao": round(float(corr_matrix.loc['idhm_renda', 'idhm_educacao']), 3) if corr_matrix is not None else None,
            "renda_longevidade": round(float(corr_matrix.loc['idhm_renda', 'idhm_longevidade']), 3) if corr_matrix is not None else None,
            "educacao_longevidade": round(float(corr_matrix.loc['idhm_educacao', 'idhm_longevidade']), 3) if corr_matrix is not None else None,
        },
        "top_5_estados_no_filtro": top_estados,
        "ultimos_5_estados_no_filtro": base_estados
    }

    with st.spinner("🤖 Atualizando análises com IA para os filtros selecionados..."):
        analises_ia = gerar_analises_dinamicas(json.dumps(resumo_filtro, ensure_ascii=False), api_key)
else:
    analises_ia = None

# 5. Cabeçalho e Metodologia
st.title("IDHM - Índice de Desenvolvimento Humano")

with st.expander("ℹ️ O que é o IDHM? (Clique para expandir a metodologia)"):
    st.markdown("""
    **Links importantes:** [PNUD Brasil - O que é o IDHM](https://www.undp.org/pt/brazil/o-que-%C3%A9-o-idhm)
    
    O **Índice de Desenvolvimento Humano Municipal (IDHM)** é uma medida composta de indicadores de três dimensões do desenvolvimento humano: **longevidade, educação e renda**. O índice varia de `0` a `1` — quanto mais próximo de `1`, maior o desenvolvimento humano.
    
    O IDHM brasileiro segue as mesmas três dimensões do IDH Global, mas vai além: adequa a metodologia global ao contexto brasileiro e à disponibilidade de indicadores nacionais.
    """)

# KPIs Principais
if len(df_filtrado) > 0:
    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    kpi1.metric("Municípios", f"{len(df_filtrado):,}".replace(",", "."))
    kpi2.metric("IDHM Médio", f"{df_filtrado['idhm'].mean():.3f}")
    kpi3.metric("IDHM Educação", f"{df_filtrado['idhm_educacao'].mean():.3f}")
    kpi4.metric("IDHM Longevidade", f"{df_filtrado['idhm_longevidade'].mean():.3f}")
    kpi5.metric("IDHM Renda", f"{df_filtrado['idhm_renda'].mean():.3f}")
else:
    st.warning("Nenhum município encontrado para a combinação de filtros selecionada.")

st.divider()

# 6. Seção: Correlação entre os Pilares do IDHM (Scatterplots)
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
    st.markdown("#### Principais Insights ✨")
    if analises_ia and analises_ia.get("insights_correlacao"):
        st.markdown(analises_ia["insights_correlacao"])
    else:
        st.markdown("""
        * **Renda × Educação (Relação mais forte):** Apresenta a nuvem mais estreita e inclinada; maiores níveis de renda municipal caminham diretamente junto com melhores índices educacionais.
        * **Renda × Longevidade:** Mesmo municípios com Renda baixa (`0,40` a `0,55`) já atingem patamares intermediários de Longevidade (`0,67` a `0,80`), mostrando que avanços básicos de saúde superam a geração de renda local.
        * **Educação × Longevidade:** Exibe maior dispersão vertical — para uma mesma faixa de longevidade (ex.: `0,75`), a educação varia amplamente de `0,25` a `0,65`, confirmando a educação como o maior gargalo estrutural.
        * **Alto Desenvolvimento (verde):** Exige desempenho simultaneamente elevado nos três eixos (Renda > `0,80`, Longevidade > `0,85` e Educação > `0,73`).
        """)

st.divider()

# 7. Seção: Distribuição por Classe e Estatística Descritiva
st.subheader("Distribuição por Classe e Estatística Descritiva")

if len(df_filtrado) > 0:
    proporcao_sec2 = [1.0, 1.3, 1.0]
    col_graf2, col_tab2, col_texto2 = st.columns(proporcao_sec2, gap="medium")

    with col_graf2:
        contagem_classes = (
            df_filtrado['classe']
            .value_counts()
            .reindex(ordem_classes)
            .dropna()
            .reset_index()
        )
        contagem_classes.columns = ['Classe', 'Quantidade']
        contagem_classes['Percentual'] = (contagem_classes['Quantidade'] / contagem_classes['Quantidade'].sum()) * 100
        contagem_classes['Texto'] = contagem_classes.apply(
            lambda r: f"{int(r['Quantidade']):,}".replace(",", ".") + f" ({r['Percentual']:.1f}%)", axis=1
        )

        cores_barras = {
            'Alto Desenvolvimento Humano': '#2ca02c',
            'Médio Desenvolvimento Humano': '#1f77b4',
            'Baixo Desenvolvimento Humano': '#ff7f0e'
        }

        fig_bar_classe = px.bar(
            contagem_classes,
            x='Classe',
            y='Quantidade',
            color='Classe',
            color_discrete_map=cores_barras,
            text='Texto',
            title="Municípios por Faixa de IDHM"
        )
        fig_bar_classe.update_traces(textposition='outside', cliponaxis=False)
        fig_bar_classe.update_layout(
            showlegend=False,
            xaxis_title="",
            yaxis_title="Nº de Municípios",
            height=380,
            margin=dict(t=40, b=20, l=10, r=10)
        )
        st.plotly_chart(fig_bar_classe, use_container_width=True)

    with col_tab2:
        st.markdown("#### Resumo Estatístico")
        colunas_stats = {
            'idhm': 'IDHM Geral',
            'idhm_educacao': 'Educação',
            'idhm_longevidade': 'Longevidade',
            'idhm_renda': 'Renda'
        }
        df_stats = df_filtrado[list(colunas_stats.keys())].rename(columns=colunas_stats).describe().round(3)
        df_stats.index = ['Contagem', 'Média', 'Desvio Padrão', 'Mínimo', '25% (Q1)', '50% (Mediana)', '75% (Q3)', 'Máximo']
        st.dataframe(df_stats, use_container_width=True, height=318)

    with col_texto2:
        st.markdown("#### Diagnóstico Estatístico ✨")
        if analises_ia and analises_ia.get("diagnostico_estatistico"):
            st.markdown(analises_ia["diagnostico_estatistico"])
        else:
            st.markdown("""
            * **Concentração na faixa Média:** No panorama nacional, **98,6% dos municípios (`5.488`)** estão no nível Médio; **Alto (`44`)** e **Baixo (`32`)** representam juntos menos de **1,5%**.
            * **Educação como gargalo:** Apresenta a menor média (`0,56`), o piso mais crítico (`0,21`) e a maior dispersão (`std = 0,09`) entre todos os pilares.
            * **Longevidade consolidada:** Lidera com média `0,80`, menor desigualdade (`std = 0,04`) e piso elevado (`0,67`).
            * **Equilíbrio média × mediana:** A proximidade entre média e `50%` em todos os pilares indica distribuições sem distorções extremas.
            """)

st.divider()

# 8. Seção: Ranking Médio por Estado (UF)
st.subheader("Ranking Médio por Estado (UF)")

if len(df_idhm_estado) > 0:
    indicadores_uf = [
        ('idhm', 'IDHM Geral'),
        ('idhm_educacao', 'IDHM - Educação'),
        ('idhm_longevidade', 'IDHM - Longevidade'),
        ('idhm_renda', 'IDHM - Renda')
    ]

    fig_uf = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=[titulo for _, titulo in indicadores_uf],
        vertical_spacing=0.09,
        horizontal_spacing=0.11
    )

    posicoes = [(1, 1), (1, 2), (2, 1), (2, 2)]

    for (col_ind, titulo), (row_idx, col_idx) in zip(indicadores_uf, posicoes):
        df_ord = df_idhm_estado.sort_values(by=col_ind, ascending=True)
        fig_uf.add_trace(
            go.Bar(
                x=df_ord[col_ind],
                y=df_ord['uf'],
                orientation='h',
                marker=dict(
                    color=df_ord[col_ind],
                    colorscale='YlGnBu',
                    cmin=0.45,
                    cmax=0.90
                ),
                text=df_ord[col_ind],
                texttemplate=' %{x:.3f}',
                textposition='outside',
                textfont=dict(size=11.5),
                cliponaxis=False,
                name=titulo,
                showlegend=False
            ),
            row=row_idx,
            col=col_idx
        )
        fig_uf.update_xaxes(range=[0, 1.08], row=row_idx, col=col_idx)
        fig_uf.update_yaxes(dtick=1, tickfont=dict(size=11), row=row_idx, col=col_idx)

    altura_uf = max(420, len(df_idhm_estado) * 36)
    fig_uf.update_layout(
        height=altura_uf,
        uniformtext_minsize=11,
        uniformtext_mode='show',
        margin=dict(l=10, r=30, t=40, b=20)
    )
    st.plotly_chart(fig_uf, use_container_width=True)

    st.markdown("#### Análise Comparativa entre Estados ✨")
    if analises_ia and analises_ia.get("analise_estados"):
        st.markdown(analises_ia["analise_estados"])
    else:
        st.markdown("""
        * **Destaque único no Alto Desenvolvimento:** O **Distrito Federal** lidera todos os indicadores e é a única UF com média geral acima de `0,80` (**Alto Desenvolvimento Humano**).
        * **Polarização Regional:** Os estados do **Sul, Sudeste e Centro-Oeste** ocupam as 11 primeiras posições no IDHM geral, enquanto **Norte e Nordeste** concentram as menores médias (entre `0,56` e `0,64`).
        * **Escala padronizada (0 a 1):** Ao comparar os gráficos na mesma escala, fica visível que a **Longevidade** mantém patamar elevado em todo o país, enquanto **Educação** e **Renda** explicam a maior parte da distância entre o topo e a base do ranking.
        """)

st.divider()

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
        st.markdown("#### Leitura Espacial e Regional ✨")
        if analises_ia and analises_ia.get("leitura_espacial"):
            st.markdown(analises_ia["leitura_espacial"])
        else:
            st.markdown("""
            * **Contraste Norte–Sul imediato:** A escala semântica evidencia a divisão territorial — estados do **Centro-Sul** concentram-se nos tons **amarelo-esverdeados** (acima de `0,68`), enquanto **Norte e Nordeste** predominam em tons **alaranjados/avermelhados** (`0,56` a `0,64`).
            * **Destaque do Distrito Federal:** Aparece em **verde escuro** no centro do país como a única unidade federativa na faixa de **Alto Desenvolvimento Humano** (`0,824`).
            * **Mudança de camada (Educação vs. Longevidade):** Ao alternar o seletor acima para **Longevidade**, o mapa inteiro fica predominantemente **verde** (`> 0,76`). Já em **Educação**, o Norte e o Nordeste ficam em **vermelho intenso**, apontando visualmente o principal gargalo regional.
            """)

st.divider()

# 10. Seção: Assistente IA (Converse com os Dados via Gemini - Sem roubo de foco no carregamento)
st.subheader("🤖 Assistente Analítico (Converse com os Dados)")
st.caption("Faça perguntas em linguagem natural sobre municípios, estados, rankings ou comparações com base nos filtros ativos.")

if not api_key:
    st.info("Configure `GEMINI_API_KEY` em `.streamlit/secrets.toml` (ou insira sua chave na barra lateral) para ativar o assistente e as análises dinâmicas.")
else:
    client = genai.Client(api_key=api_key)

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

    resumo_contexto = f"""
    Você é um analista de dados especialista no Índice de Desenvolvimento Humano Municipal (IDHM 2010 - Brasil).
    Responda sempre em português, de forma clara, objetiva e baseada exclusivamente nos dados fornecidos.

    Contexto atual dos filtros aplicados no dashboard:
    - Estado selecionado: {estado_selecionado}
    - Classe selecionada: {classe_selecionada}
    - Município selecionado: {municipio_selecionado}
    - Total de municípios filtrados: {len(df_filtrado)}
    - Média IDHM Geral: {df_filtrado['idhm'].mean():.3f}
    - Média IDHM Educação: {df_filtrado['idhm_educacao'].mean():.3f}
    - Média IDHM Longevidade: {df_filtrado['idhm_longevidade'].mean():.3f}
    - Média IDHM Renda: {df_filtrado['idhm_renda'].mean():.3f}

    Sempre que o usuário perguntar sobre municípios específicos, rankings, maiores/menores valores ou filtros por estado/classe, utilize a ferramenta `consultar_dados_idhm` antes de responder.
    """

    if "mensagens_chat" not in st.session_state:
        st.session_state.mensagens_chat = [
            {
                "role": "assistant",
                "content": "Olá! Posso ajudar você a explorar os dados do IDHM 2010. Pergunte, por exemplo: *'Quais os 5 municípios com maior IDHM Educação?'* ou *'Compare os piores municípios de São Paulo'*."
            }
        ]

    _, col_chat_btn = st.columns([5, 1])
    with col_chat_btn:
        if st.button("🗑️ Limpar chat", use_container_width=True):
            st.session_state.mensagens_chat = [st.session_state.mensagens_chat[0]]
            st.rerun()

    for msg in st.session_state.mensagens_chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    with st.form("form_chat_idhm", clear_on_submit=True):
        col_input, col_envio = st.columns([6, 1])
        with col_input:
            pergunta = st.text_input(
                "Pergunta",
                placeholder="Digite sua pergunta sobre os dados do IDHM...",
                label_visibility="collapsed"
            )
        with col_envio:
            enviado = st.form_submit_button("Enviar", use_container_width=True)

    if enviado and pergunta.strip():
        st.session_state.mensagens_chat.append({"role": "user", "content": pergunta})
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

            st.session_state.mensagens_chat.append({"role": "assistant", "content": texto_resposta})
            st.rerun()
