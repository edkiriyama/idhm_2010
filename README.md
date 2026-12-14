# 📊 Dashboard IDHM - Índice de Desenvolvimento Humano Municipal (2010)

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-3F4F75?logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

Dashboard interativo em formato **One Page** desenvolvido em **Python** e **Streamlit** para Análise Exploratória de Dados (EDA) dos **5.564 municípios brasileiros** com base nos dados do **Índice de Desenvolvimento Humano Municipal (IDHM)** de 2010.

🔗 **Acesse o Dashboard Online:** *(https://idhm2010.streamlit.app/)*
<img width="1916" height="906" alt="image" src="https://github.com/user-attachments/assets/b54b1b96-92c7-4421-b7f8-8339b8cf4a67" />


---

## 📌 Sobre o Projeto e Metodologia

O **IDHM** adapta a metodologia do IDH Global ao contexto brasileiro e à disponibilidade de indicadores nacionais, avaliando o desenvolvimento humano em escala de `0` a `1` a partir de três dimensões fundamentais:

* **IDHM Educação:** Escolaridade da população adulta e fluxo escolar da população jovem.
* **IDHM Longevidade:** Expectativa de vida ao nascer.
* **IDHM Renda:** Renda municipal per capita.

A partir da média geométrica desses três pilares, os municípios são agrupados em faixas de desenvolvimento definidas pelo [PNUD Brasil](https://www.undp.org/pt/brazil/o-que-%C3%A9-o-idhm):
* **Alto Desenvolvimento Humano:** `>= 0,800`
* **Médio Desenvolvimento Humano:** `0,500` a `0,799`
* **Baixo Desenvolvimento Humano:** `<= 0,499`

---

## 🔍 Principais Insights da Análise

* **Concentração na faixa intermediária:** Dos 5.564 municípios analisados, **98,6% (5.488)** encontram-se na faixa de *Médio Desenvolvimento Humano*. Apenas **44 municípios (0,8%)** atingiram o *Alto Desenvolvimento* e **32 (0,6%)** permanecem no *Baixo Desenvolvimento*.
* **Educação como principal gargalo:** Apresenta a menor média nacional (`0,559`), a maior amplitude (`0,21` a `0,82`) e o maior desvio padrão (`0,09`), sendo o pilar que mais puxa o índice geral para baixo.
* **Longevidade consolidada:** Lidera entre os três pilares com média `0,802` e baixa dispersão (`std = 0,04`), demonstrando avanços mais homogêneos no território.
* **Desigualdade econômica (Renda bimodal):** A distribuição da renda municipal (`média = 0,643`) apresenta dois picos distintos (próximos a `0,57` e `0,71`), refletindo a disparidade regional entre Norte/Nordeste e Centro-Sul.
* **Liderança estadual:** O **Distrito Federal** lidera todos os indicadores e é a única unidade da federação com média geral classificada como *Alto Desenvolvimento Humano* (`0,824`).

---

## ⚙️ Funcionalidades do Dashboard

* **Filtros dinâmicos em cascata:** Seleção por **Estado (UF)**, **Classe de IDHM** e **Município**, atualizando todos os indicadores e gráficos em tempo real.
* **KPIs Principais:** Contagem de municípios filtrados e médias do IDHM Geral, Educação, Longevidade e Renda.
* **Matriz de Correlação e Densidade (`Pairplot`):** Cruzamento multivariado entre os três pilares segmentado por classe de desenvolvimento.
* **Distribuição e Estatística Descritiva:** Gráfico de barras com proporções por classe acompanhado de tabela estatística completa (média, desvio padrão, quartis, mínimo e máximo).
* **Ranking Comparativo por Estado (UF):** Grade 2×2 comparando o desempenho médio dos estados em escala padronizada (`0` a `1`) nos quatro indicadores.

---

## 📂 Estrutura do Repositório

```text
idhm_2010/
├── data/
│   ├── IDH_2010.xls               # Base de dados original
│   └── idhm_2010_tratado.csv      # Dataset limpo e classificado usado no app
├── notebook/
│   └── IDHM.ipynb                 # Notebook com toda a Análise Exploratória (EDA)
├── .gitignore                     # Arquivos e pastas ignorados no versionamento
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
   * **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   * **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute o dashboard:**
   ```bash
   streamlit run idhm.py
   ```

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python
* **Framework Web:** Streamlit
* **Manipulação de Dados:** Pandas e NumPy
* **Visualização de Dados:** Plotly Express, Seaborn e Matplotlib
