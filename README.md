# AgentFlow AI — Intelligent Customer Discovery Platform

AgentFlow AI is a reusable, stateful, and highly extensible **Agentic AI Platform** designed for B2B customer discovery and prospect intelligence. It utilizes a **Planner Agent** to dynamically orchestrate specialized research, monitoring, and enrichment agents, pauses for **Human-in-the-Loop (HITL) approval**, and outputs a structured and qualified target prospect report.

This platform was built as a hackathon submission demonstrating advanced multi-agent systems and real-time visualization.

---

## Key Features

1. **Dynamic Planner-Based Orchestration:** The **Planner Agent** analyzes the business goal and dynamically designs an execution roadmap, mapping sub-tasks to specialized agents.
2. **Specialized Agent Fleet:**
   - **Trigger Monitor:** Searches news and web signals (funding, hiring, expansions) for target keywords.
   - **ICP Matcher:** Qualifies and scores candidate companies (1-100) based on custom ideal customer criteria.
   - **Company Enrichment:** Gathers detailed firmographic data (employees, revenue, tech stack).
   - **Contact Discovery:** Identifies target personas and discovers emails/phones (via Hunter.io or pattern generation).
   - **Summarizer Agent:** Compiles insights into an executive summary and recommended outreach actions.
3. **Shared Memory Store:** Thread-safe, JSON-persisted shared memory context, allowing agents to write/read progress and avoid redundant computation.
4. **Human-in-the-Loop (HITL) Gate:** Execution automatically pauses at the final gate. Users review findings via the UI, approve to finalize the prospect campaign, or reject and provide feedback for re-planning.
5. **Real-time Live Pipeline Visualizer:** Built-in Server-Sent Events (SSE) stream updates the UI in real-time, allowing users to watch agents work.
6. **Robust Error-Handling & Fallback Mode:** To guarantee flawless live demonstrations (e.g. rate limits or missing API keys), the LLM layer degrades gracefully to contextual synthetic data without crashing the pipeline.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Next.js Frontend                         │
│  ┌──────────┐ ┌──────────────┐ ┌────────────┐ ┌──────────┐ │
│  │Dashboard │ │Workflow      │ │Agent       │ │HITL      │ │
│  │          │ │Configurator  │ │Visualizer  │ │Inbox     │ │
│  └──────────┘ └──────────────┘ └────────────┘ └──────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │ REST API + SSE (real-time)
┌─────────────────────▼───────────────────────────────────────┐
│                   FastAPI Backend                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Agent Flow Orchestrator                 │   │
│  │  ┌────────┐                                         │   │
│  │  │Planner │──┬──▶ Trigger Monitor Agent             │   │
│  │  │Agent   │  ├──▶ ICP Matcher Agent                 │   │
│  │  │        │  ├──▶ Company Enrichment Agent           │   │
│  │  │        │  ├──▶ Contact Discovery Agent            │   │
│  │  │        │  └──▶ Summarizer Agent                   │   │
│  │  └────────┘                                         │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │Shared Memory │  │Tool Registry │  │Config Engine     │   │
│  │(JSON/File)   │  │(Extensible)  │  │(ICP, Personas)   │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
  DuckDuckGo     NewsAPI.org    Hunter.io
  (Web Search)   (News/Triggers) (Email Finder)
```

---

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── agents/          # Specialized agent implementations
│   │   ├── api/             # API Router (REST & SSE Stream)
│   │   ├── graph/           # Workflow pipeline engine
│   │   ├── tools/           # Custom tool wrappers (Search, Hunter.io)
│   │   ├── config.py        # Settings & LLM configurations
│   │   ├── main.py          # FastAPI application bootstrap
│   │   ├── memory.py        # Shared memory implementation
│   │   └── models.py        # Pydantic schemas
│   ├── data/                # Persisted workflow JSON stores
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── app/             # Next.js Pages (Dashboard, Config, Detail)
│   │   ├── components/      # UI Cards, Stats, Visualizer, HitlInbox
│   │   └── lib/             # API client methods
│   ├── package.json
│   └── next.config.mjs
└── .env.example             # Template for API keys
```

---

## Setup & Running Locally

### Prerequisites
- Node.js (v18+)
- Python (v3.9+)

### 1. Configure Environment Variables
Copy `.env.example` in the root folder to `.env` and fill in your API keys (if left blank, the platform runs in robust offline fallback mode):
```bash
cp .env.example .env
```

### 2. Start the FastAPI Backend
```bash
cd backend
python -m venv venv
# On Windows
.\venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
python app/main.py
```
The backend server runs on `http://127.0.0.1:8000`.

### 3. Start the Next.js Frontend
In a new terminal window:
```bash
cd frontend
npm install
npm run dev
```
The web dashboard runs on `http://localhost:3000`.

---

## Demonstration Flow

1. **Dashboard Overview:** View historical research cycles and metrics (Active Cycles, Approval Rate).
2. **New Workflow Configuration:**
   - Define custom research objectives.
   - Adjust ICP boundaries (Industries, Employee count, Revenue, Growth Signals, Tech Stack).
   - Configure trigger keywords (e.g. `funding`, `hiring customer support`).
3. **Live Execution Visualizer:** Watch the Planner Agent create the roadmap and see each specialized agent activate, complete, and stream log outputs.
4. **HITL Review:** Review target companies, ICP scores, and decision-maker contact details (emails, phone, LinkedIn profiles). Provide rejection feedback or hit **Approve & Execute**.
