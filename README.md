# 🤖 ReAct AI Agent

A production-grade AI agent built on the **ReAct (Reasoning + Acting)** framework, powered by **Anthropic Claude**, LangChain, and FastAPI.

The agent reasons step-by-step and uses tools to gather accurate information before answering — going well beyond basic chatbots.

---

## 🏗️ Architecture

```
User Query
    │
    ▼
FastAPI Endpoint (/run)
    │
    ▼
ReAct Agent Loop (LangChain + Claude)
    │
    ├── Thought → what do I need to do?
    ├── Action  → select tool
    ├── Input   → call tool with params
    └── Observation → incorporate result
    │
    (repeats up to max_iterations)
    │
    ▼
Final Answer
```

## 🛠️ Tools

| Tool | Description |
|------|-------------|
| `web_search` | Search the web via Tavily API for current information |
| `summarize_document` | Summarize long text or fetch + summarize a URL |
| `generate_report` | Produce a structured markdown research report |

---

## 🚀 Quick Start

### 1. Clone & Configure

```bash
git clone https://github.com/YOUR_USERNAME/react-agent.git
cd react-agent
cp .env.example .env
# Edit .env: add ANTHROPIC_API_KEY and optionally TAVILY_API_KEY
```

### 2. Run with Docker (recommended)

```bash
docker compose up --build
```

API available at `http://localhost:8000`

### 3. Run locally

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | ✅ Yes | Get from [Anthropic Console](https://console.anthropic.com/settings/keys) |
| `TAVILY_API_KEY` | Optional | Get from [Tavily](https://tavily.com) — free tier available. Without it, web search returns mock data |
| `ANTHROPIC_MODEL` | Optional | Default: `claude-sonnet-4-5` |

---

## 📡 API Reference

### `POST /run` — Run the agent

```json
{
  "query": "Research the latest AI safety developments and generate a report.",
  "model": "claude-sonnet-4-5",
  "max_iterations": 10,
  "temperature": 0.0
}
```

**Response:**
```json
{
  "success": true,
  "query": "Research the latest AI safety developments...",
  "answer": "# AI Safety Report\n\n## Executive Summary...",
  "steps": [
    { "tool": "web_search", "input": "AI safety 2025", "observation": "..." },
    { "tool": "generate_report", "input": "TOPIC: AI Safety | INFO: ...", "observation": "..." }
  ],
  "step_count": 2
}
```

### `GET /health` — Health check
### `GET /tools` — List available tools
### `GET /docs` — Interactive Swagger UI

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

---

## 📁 Project Structure

```
react-agent/
├── app/
│   ├── main.py                  # FastAPI app & routes
│   ├── agents/
│   │   └── react_agent.py       # ReAct agent loop (Claude)
│   ├── tools/
│   │   ├── registry.py          # Tool registration
│   │   ├── web_search.py        # Tavily web search
│   │   ├── summarizer.py        # Document/URL summarizer
│   │   └── report_generator.py  # Structured report generation
│   └── models/
│       └── schemas.py           # Pydantic request/response models
├── tests/
│   ├── test_tools.py            # Unit tests
│   └── test_api.py              # API integration tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── push_to_github.sh
```

---

## ➕ Adding New Tools

1. Create `app/tools/my_tool.py` extending `BaseTool`
2. Register it in `app/tools/registry.py`
3. Add tests in `tests/test_tools.py`

---

## 🔒 Security Notes

- Non-root Docker user
- `.env` is gitignored — never commit API keys

---

## 📦 Tech Stack

**Anthropic Claude** · **LangChain** · **FastAPI** · **Tavily** · **Docker** · **Pytest**
