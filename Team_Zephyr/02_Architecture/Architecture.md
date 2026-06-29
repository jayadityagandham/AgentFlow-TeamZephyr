# Architecture Document

## High-Level Architecture
AgentFlow is built on a decoupled, client-server architecture combining a modern React-based frontend with a Python/FastAPI backend that orchestrates a multi-agent AI workflow.

### 1. Frontend (Client)
- **Framework:** Next.js (React)
- **Styling & UI:** Tailwind CSS, Shadcn UI components, Lucide React icons
- **State & Data Fetching:** React Hooks, Server-Sent Events (SSE) for real-time workflow status streaming.
- **Role:** Provides an intuitive dashboard to create workflows, define Ideal Customer Profiles (ICP), and monitor real-time AI agent progress. It also handles the Human-in-the-Loop (HITL) approval process.

### 2. Backend (Server)
- **Framework:** FastAPI (Python)
- **Execution Engine:** Asynchronous event loop handling concurrent agent executions and HTTP requests.
- **Role:** Exposes RESTful endpoints for workflow creation, polling, and approval. It acts as the orchestrator for the multi-agent AI pipeline.

### 3. Multi-Agent AI Pipeline
The core logic is driven by a series of specialized AI agents:
1. **PlannerAgent:** Generates the execution plan based on the ICP and objective.
2. **TriggerMonitor:** Searches for business triggers (e.g., funding, hiring).
3. **ICPMatcher:** Qualifies and scores companies against the ICP.
4. **CompanyEnrichment:** Gathers detailed information about the qualified companies.
5. **ContactDiscovery:** Finds key decision-makers within the target companies.
6. **Summarizer:** Compiles an executive summary and recommended actions.
7. **OutreachAgent:** Drafts personalized outreach emails based on the context.

## Key Design Decisions
1. **Event-Driven Streaming (SSE):** To provide a seamless user experience for long-running AI tasks, we used Server-Sent Events to stream agent logs to the frontend in real-time.
2. **Human-in-the-Loop (HITL):** We intentionally paused the workflow before the `OutreachAgent` executes. This allows human verification of the AI's research before any automated actions are taken, ensuring high quality and relevance.
3. **Modular Agent Architecture:** By separating the AI tasks into specialized agents, we improved the predictability of the LLM outputs and made the system easier to debug and extend.
4. **Shared Memory State:** Agents communicate and share context through a `SharedMemory` module, ensuring that later agents (like the OutreachAgent) have full access to the research conducted by earlier agents (like CompanyEnrichment).
