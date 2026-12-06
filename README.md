# 🚲 Seoul Bike Data Analysis & AI Insights (`project`)

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)
![Data Science](https://img.shields.io/badge/Data%20Science-Analysis%20%26%20AI-orange?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Concluído-brightgreen?style=for-the-badge)

Um projeto completo de análise de dados e inteligência analítica focado na predição e estudo de demanda de compartilhamento de bicicletas (Seoul Bike Data), explorando padrões sazonais, climáticos e operacionais através de scripts em Python.

---

## 🎯 Qual problema resolve?
Sistemas de compartilhamento de bicicletas urbanas enfrentam grandes desafios para prever a demanda com base em fatores climáticos, horários e sazonalidade. Este projeto resolve essa necessidade ao analisar dados reais de locação em Seul, processando variáveis meteorológicas e temporais por meio de scripts automatizados para gerar insights preditivos, relatórios executivos e visualizações gráficas de alto impacto.

---

## 🚀 Funcionalidades e Análises

* **Inspeção e Limpeza de Dados:** Scripts automatizados para validação, verificação de integridade e tratamento do dataset bruto de bicicletas.
* **Análise Sazonal e Horária:** Investigação de como o fluxo de aluguéis varia ao longo do dia nas diferentes estações do ano.
* **Impacto de Feriados:** Comparação estatística entre a demanda em dias úteis/feriados versus dias normais.
* **Correlação Térmica:** Estudo aprofundado da influência da temperatura e condições climáticas no volume de locações.
* **Geração de Relatórios e Gráficos:** Exportação automática de gráficos analíticos de alta qualidade (`.png`) e bases de dados consolidadas (`.csv`).

---

## 📂 Estrutura do Projeto

* `project/`
  * `requirements.txt` — Dependências e bibliotecas Python necessárias para execução.
  * `README.md` — Documentação original do projeto de dados.
  * `report.md` — Relatório executivo completo com os resultados e conclusões da análise.
  * `scripts/`
    * `check_data.py` — Script para verificação e integridade dos dados brutos.
    * `analysis.py` — Script principal de processamento estatístico e geração de gráficos.
  * `outputs/` — Gráficos gerados (`.png`) e arquivos de dados consolidados (`.csv`).
  * `data/raw/` — Dataset bruto original (`SeoulBikeData.csv`, `bike_days.csv`, `bike_hours.csv`).[cite: 7]

---

## 🛠️ Como Usar

### Pré-requisitos
* Python 3.8 ou superior instalado na máquina.
* Gerenciador de pacotes `pip`.

### Passo a passo

1. Baixe e descompacte o projeto em sua máquina.
2. Abra o terminal na pasta do projeto (`project/`).
3. Instale as dependências listadas no arquivo `requirements.txt`:
   ```bash
   pip install -r requirements.txt
