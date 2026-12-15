Markdown
# 📊 Dashboard IDHM - Índice de Desenvolvimento Humano Municipal (2010)

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-3F4F75?logo=plotly&logoColor=white)
![Gemini](https://img.shields.io/badge/AI-Google%20Gemini-8E75B2?logo=googlegemini&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

Dashboard interativo em formato **One Page** desenvolvido em **Python** e **Streamlit** para Análise Exploratória de Dados (EDA) dos **5.564 municípios brasileiros** com base nos dados do **Índice de Desenvolvimento Humano Municipal (IDHM)** de 2010, equipado com **visualização geoespacial**, **diagnósticos dinâmicos gerados por IA** e **Assistente Analítico (Google Gemini)**.

🔗 **Acesse o Dashboard Online:** https://idhm2010.streamlit.app/

<img width="2551" height="907" alt="Dashboard IDHM 2010" src="https://github.com/user-attachments/assets/0e788fb0-4781-4a5a-8189-a3128c4afc73" />

---

## 📌 Sobre o Projeto e Metodologia

O **IDHM** adapta a metodologia do IDH Global ao contexto brasileiro e à disponibilidade de indicadores nacionais, avaliando o desenvolvimento humano em escala de `0` a `1` a partir de três dimensões fundamentais:

- **IDHM Educação:** Escolaridade da população adulta e fluxo escolar da população jovem.
- **IDHM Longevidade:** Expectativa de vida ao nascer.
- **IDHM Renda:** Renda municipal per capita.

A partir da média geométrica desses três pilares, os municípios são agrupados em faixas de desenvolvimento definidas pelo [PNUD Brasil](https://www.undp.org/pt/brazil/o-que-%C3%A9-o-idhm):
- **Alto Desenvolvimento Humano:** `>= 0,800`
- **Médio Desenvolvimento Humano:** `0,500` a `0,799`
- **Baixo Desenvolvimento Humano:** `<= 0,499`

---

## 🔍 Principais Insights da Análise

- **Concentração na faixa intermediária:** Dos 5.564 municípios analisados, **98,6% (5.488)** encontram-se na faixa de *Médio Desenvolvimento Humano*. Apenas **44 municípios (0,8%)** atingiram o *Alto Desenvolvimento* e **32 (0,6%)** permanecem no *Baixo Desenvolvimento*.
- **Educação como principal gargalo:** Apresenta a menor média nacional (`0,559`), a maior amplitude (`~0,21` a `0,82`) e o maior desvio padrão (`0,09`), sendo o pilar que mais puxa o índice geral para baixo.
- **Longevidade consolidada:** Lidera entre os três pilares com média `0,802` e baixa dispersão (`std = 0,04`), demonstrando avanços mais homogêneos no território nacional mesmo em municípios de renda menor.
- **Contraste espacial Norte–Sul:** Estados do **Centro-Sul** concentram médias superiores a `0,68`, enquanto **Norte e Nordeste** predominam na faixa entre `0,56` e `0,64`, com maior déficit no indicador educacional.
- **Liderança estadual:** O **Distrito Federal** lidera todos os indicadores e é a única unidade da federação com média geral classificada como *Alto Desenvolvimento Humano* (`0,824`).

---

## ⚙️ Funcionalidades do Dashboard

- **Filtros dinâmicos em cascata:** Seleção por **Estado (UF)**, **Classe de IDHM** e **Município**, atualizando todos os indicadores, gráficos, análises textuais e o contexto do chatbot em tempo real.
- **Análises Dinâmicas com IA (Google Gemini):** Os quatro blocos de diagnóstico textual (*Principais Insights*, *Diagnóstico Estatístico*, *Análise Comparativa entre Estados* e *Leitura Espacial*) são reescritos automaticamente via saída estruturada (`JSON`) com cache (`@st.cache_data`) toda vez que os filtros são alterados.
- **KPIs Principais:** Contagem de municípios filtrados e médias do IDHM Geral, Educação, Longevidade e Renda.
- **Correlação entre os Pilares (`Scatterplots`):** Gráficos de dispersão comparando diretamente **Renda × Educação**, **Renda × Longevidade** e **Educação × Longevidade**, segmentados por classe de desenvolvimento.
- **Distribuição e Estatística Descritiva:** Gráfico de barras com proporções por classe acompanhado de tabela estatística completa (média, desvio padrão, quartis, mínimo e máximo).
- **Ranking Comparativo por Estado (UF):** Grade 2×2 comparando o desempenho médio dos estados em escala padronizada (`0` a `1`) nos quatro indicadores.
- **Distribuição Espacial por Estado (Mapa Coroplético):** Mapa interativo do Brasil em escala semântica divergente (`RdYlGn` — vermelho, amarelo e verde) com seletor dinâmico entre IDHM Geral, Educação, Longevidade e Renda.
- **Assistente Analítico com IA (Google Gemini):** Chatbot integrado via *Tool Calling* (`google-genai`) que consulta os dados filtrados na tela para responder perguntas em linguagem natural sobre rankings, estados e municípios.

---

## 📂 Estrutura do Repositório

```text
idhm_2010/
├── data/
│   ├── IDH_2010.xls               # Base de dados original
│   └── idhm_2010_tratado.csv      # Dataset limpo e classificado usado no app
├── notebook/
│   └── IDHM.ipynb                 # Notebook com toda a Análise Exploratória (EDA)
├── .gitignore                     # Arquivos e pastas ignorados no versionamento (inclui secrets.toml)
├── idhm.py                        # Aplicação principal do dashboard Streamlit
├── LICENSE                        # Licença MIT
├── README.md                      # Documentação do projeto
└── requirements.txt               # Dependências Python do projeto
```

---

## 🚀 Como Executar Localmente

1. **Clone este repositório:**
   ```bash
   git clone [https://github.com/edkiriyama/idhm_2010.git](https://github.com/edkiriyama/idhm_2010.git)
   cd idhm_2010
   ```

2. **Crie e ative um ambiente virtual (`venv`):**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure sua chave de API do Google Gemini (para as Análises Dinâmicas e o Assistente Analítico):**
   Crie o arquivo `.streamlit/secrets.toml` na raiz do projeto com sua chave gerada no [Google AI Studio](https://aistudio.google.com/apikey):
   ```toml
   GEMINI_API_KEY = "SUA_CHAVE_AQUI"
   ```
   *(Caso não configure o arquivo, também é possível inserir a chave diretamente no campo seguro exibido na barra lateral ao abrir o app).*

5. **Execute o dashboard:**
   ```bash
   streamlit run idhm.py
   ```

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python
- **Framework Web:** Streamlit
- **Manipulação de Dados:** Pandas, NumPy e Tabulate
- **Visualização de Dados e Mapas:** Plotly Express, Seaborn e Matplotlib
- **Inteligência Artificial:** Google GenAI SDK (`gemini-3.5-flash-lite` com Structured Outputs JSON e Function/Tool Calling)
