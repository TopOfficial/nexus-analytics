# Nexus Analytics

**Multi-Agent AI Data Analysis System**

Nexus Analytics is an autonomous data analysis platform powered by 9 specialized AI agents. Give it any business or research question — with or without your own data — and it will hunt for data, clean it, analyze it, visualize it, and deliver a full report with sharp, data-backed insights.

Built with Python, Streamlit, and the Anthropic Claude API.

---

## Demo

> **Query:** *"What is the trend of global renewable energy adoption over the last 10 years, and which regions are leading?"*

### Charts

![Landing Page](examples/img1.png)

**Renewable Energy Share by Region (2024)**
![Renewable Energy Share by Region](examples/img3.png)

**Renewable Energy Trend by Region — Last 10 Years**
![Renewable Energy Trend by Region](examples/img4.png)

**Non-Fossil Electricity Share Heatmap by Region & Year**
![Non-Fossil Electricity Heatmap](examples/img5.png)

**Year-over-Year Change in Global Renewable Adoption**
![YoY Change](examples/img6.png)

### Insights (Rick Sanchez)

![Insights Tab](examples/img2.png)

### Full Report (Doraemon)

![Full Report](examples/img7.png)

---

## How It Works

Nexus Analytics uses an **orchestrator + specialist agent** architecture. Bruce Wayne (the orchestrator) reads your question, builds a pipeline plan, and dispatches the right agents in sequence. All agents share a single context object that grows as the analysis progresses.

### Two Modes

| Mode | Trigger | Flow |
|---|---|---|
| **Research** | Question only, no file | Full pipeline including Levi (data hunting) |
| **Uploaded Data** | CSV/Excel attached | Levi skipped, JARVIS ingests your file directly |

### The Council — Agent Roster

| Agent | Role | Responsibility |
|---|---|---|
| **Bruce Wayne** | Orchestrator | Reads the problem, builds the pipeline plan, dispatches agents |
| **Hermione Granger** | Problem Analyst | Breaks down the question into scope, KPIs, data needs, time range |
| **Levi Ackerman** | Data Hunter | Hunts for data across trusted sources (World Bank, IMF, government APIs) |
| **JARVIS** | Data Ingestor | Converts raw/scraped data or uploaded files into clean DataFrames |
| **Vinsmoke Sanji** | Data Cleaner | Handles nulls, outliers, type fixes, column standardization, multi-source alignment |
| **Sherlock Holmes** | EDA Agent | Trend analysis, correlations, anomalies, YoY growth, key findings |
| **Leonardo DaVinci** | Visualization Agent | Generates Plotly charts matched to the question type |
| **Rick Sanchez** | Insight Agent | Direct, data-backed conclusions — no fluff |
| **Doraemon** | Report Agent | Compiles full structured report (Streamlit display + PDF download) |

### Data Source Priority (Levi Ackerman)

World Bank API → IMF → Official Government Sources → Academic → Reuters / Bloomberg → Others

---

## Architecture

```
User Question / Uploaded File
         │
    Bruce Wayne (Orchestrator)
         │
         ▼
┌─────────────────────────────────────────────┐
│              Shared Context Dict             │
│  question → brief → data → clean → eda →   │
│  charts → insights → report                 │
└─────────────────────────────────────────────┘
         │
    Hermione Granger (Problem Analyst)
         │
    Levi Ackerman (Data Hunter) ← skipped if file uploaded
         │
    JARVIS (Data Ingestor)
         │
    Vinsmoke Sanji (Data Cleaner)
         │
    Sherlock Holmes (EDA Agent)
         │
    Leonardo DaVinci (Visualization Agent)
         │
    Rick Sanchez (Insight Agent)
         │
    Doraemon (Report Agent)
         │
    ┌────┴────┐
 Streamlit   PDF
  Display  Download
```

---

## Tech Stack

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Anthropic](https://img.shields.io/badge/Claude_API-claude--sonnet--4-191919?style=flat)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat&logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white)

- **AI:** Anthropic Claude API (`claude-sonnet-4-20250514`) — every agent runs on Claude
- **UI:** Streamlit with live agent progress tracking
- **Charts:** Plotly (interactive, dark-themed)
- **Data:** Pandas, NumPy, World Bank REST API
- **Scraping:** Requests, BeautifulSoup4
- **Export:** ReportLab + Kaleido (PDF with embedded charts)

---

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/TopOfficial/nexus-analytics.git
cd nexus-analytics
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment

```bash
cp .env.example .env
# Add your Anthropic API key to .env
```

### 4. Run

```bash
streamlit run app.py
```

---

## Example Queries

```
Compare Thailand GDP vs India GDP over the last 10 years
```
```
What is the trend of global renewable energy adoption over the last 10 years, and which regions are leading?
```
```
Analyze the growth of e-commerce in Southeast Asia since 2015
```
```
Where is the Thailand fashion industry heading compared to global trends?
```

---

## Project Structure

```
nexus-analytics/
├── app.py                  # Streamlit UI
├── orchestrator.py         # Bruce Wayne — pipeline controller
├── context.py              # Shared state manager
├── agents/
│   ├── hermione_granger.py
│   ├── levi_ackerman.py
│   ├── jarvis.py
│   ├── vinsmoke_sanji.py
│   ├── sherlock_holmes.py
│   ├── leonardo_davinci.py
│   ├── rick_sanchez.py
│   └── doraemon.py
├── utils/
│   ├── claude_client.py
│   └── pdf_generator.py
├── docs/
│   └── screenshots/
├── requirements.txt
└── .env.example
```

---

## Built By

**Top** — AI Engineer & Data Engineer  
Portfolio: [suriyachaubey.vercel.app](https://my-portfolio-suriyachaubey-8695s-projects.vercel.app/)  
GitHub: [@TopOfficial](https://github.com/TopOfficial)
