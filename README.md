
# Multi-Agent AI Business Intelligence Analyst

An AI-powered Business Intelligence application that uses multiple AI agents to analyze CSV and Excel datasets and generate business insights.

## Project Overview

This project uses a multi-agent workflow built with LangGraph. Users can upload business datasets, ask questions in natural language, and receive analytical insights, visualizations, and AI-generated reports.

## Key Features

- Upload CSV and Excel datasets.
- Explore dataset structure and statistics.
- Ask business questions in natural language.
- Generate SQL queries using an AI agent.
- Calculate business KPIs and performance metrics.
- Generate interactive Plotly visualizations.
- Create AI-powered business reports.

## Technology Stack

- Python
- LangGraph
- LangChain
- Groq LLM API
- Pandas
- SQLite
- Plotly
- Streamlit

## Project Architecture

The application uses multiple specialized agents:

1. Supervisor Agent
2. Data Analyst Agent
3. SQL Agent
4. BI Analyst Agent
5. Visualization Agent
6. Report Writer Agent

## Local Setup

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd MULTI_AI_AGENT_BI_ANALYST
```

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

Run the Streamlit application:

```bash
streamlit run frontend/app.py
```

## API Key Security

Never commit your `.env` file or expose your API key publicly.

## Deployment

This application is intended for deployment on Streamlit Community Cloud.

## Disclaimer

This is a portfolio and demonstration project. Validate analytical results before using them for business decisions.

## 🚀 Live Project Demo

[Click here to explore the Multi-Agent AI BI Analyst](https://multiaagentbianalyst-kqb8liazsfqfspv8v3mxm.streamlit.app)
