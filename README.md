# 🧠 ResearchMind AI — Multi-Agent Research & Reporting Platform

An autonomous multi-agent system that takes a **research question**, dispatches **6 specialized AI agents** to search, analyze, synthesize, and generate a **professional cited report** — end to end, with zero human intervention.

[![LangGraph](https://img.shields.io/badge/LangGraph-Agent_Orchestration-blue)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-REST_+_SSE-009688)]()
[![Next.js](https://img.shields.io/badge/Next.js_14-Frontend-black)]()
[![Groq](https://img.shields.io/badge/Groq-llama3--70b-orange)]()
[![100% Free](https://img.shields.io/badge/Hosting-100%25_Free-green)]()

---

## ✨ What It Does

1. **You ask a research question** → choose depth (quick/detailed), format, and optional domain filters
2. **Orchestrator Agent** decomposes it into 3–5 sub-questions
3. **Web Search + Document Analyst** run in **parallel** (LangGraph fan-out)
4. **Synthesis Agent** cross-references findings, flags contradictions
5. **Writer Agent** drafts a structured Markdown report with citations
6. **Critic Agent** reviews and sends back for revision (up to 2 cycles)
7. **Final report** is streamed to your browser in real-time via SSE, saved to Supabase, and shareable via URL

---

## 🏗 Architecture

```
┌──────────────────────────────────────────────────────┐
│                    Next.js Frontend                   │
│   QueryForm → SSE Stream → AgentStatusPanel          │
│                          → ReportViewer              │
└──────────────┬───────────────────────────────────────┘
               │ POST /research  +  GET /stream/{id}
┌──────────────▼───────────────────────────────────────┐
│                   FastAPI Backend                      │
│  ┌─────────────────────────────────────────────────┐ │
│  │              LangGraph StateGraph                │ │
│  │                                                  │ │
│  │  orchestrator ──┬── web_search  ──┐              │ │
│  │                 └── doc_analyst ──┤  (parallel)  │ │
│  │                                   ▼              │ │
│  │                            synthesizer           │ │
│  │                                   ▼              │ │
│  │                       writer ⇄ critic (2x max)  │ │
│  │                                   ▼              │ │
│  │                                 END              │ │
│  └─────────────────────────────────────────────────┘ │
│                                                       │
│  Supabase (Postgres)  │  ChromaDB  │  Redis Cache    │
└───────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Free API keys (see below)

### 1. Clone & setup backend

```bash
cd backend
cp .env.example .env
# Fill in your API keys in .env

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Setup frontend

```bash
cd frontend
cp .env.example .env.local
npm install
```

### 3. Setup Supabase

1. Create a free project at [supabase.com](https://supabase.com)
2. Go to SQL Editor → paste and run `supabase/schema.sql`
3. Copy your project URL and anon key into `backend/.env`

### 4. Run locally

```bash
# Terminal 1 — Backend
cd backend
PYTHONPATH=.. uvicorn backend.api.main:app --reload --port 8000

# Terminal 2 — Frontend
cd frontend
npm run dev
```

Open **http://localhost:3000** and start researching!

---

## 🔑 Free API Keys

| Service | URL | Free Tier |
|---------|-----|-----------|
| **Groq** | [groq.com](https://groq.com) | 30 req/min — llama3-70b |
| **Tavily** | [tavily.com](https://tavily.com) | 1,000 searches/month |
| **Supabase** | [supabase.com](https://supabase.com) | 500MB DB + Auth |
| **Redis Cloud** | [redis.com](https://redis.com) | 30MB free |
| **ChromaDB** | Runs locally | Open source |

---

## 📁 Project Structure

```
researchmind/
├── backend/
│   ├── agents/
│   │   ├── orchestrator.py      # LangGraph supervisor
│   │   ├── web_search.py        # Tavily + DuckDuckGo fallback
│   │   ├── doc_analyst.py       # URL/document parsing & extraction
│   │   ├── synthesizer.py       # Cross-reference & contradiction detection
│   │   ├── writer.py            # Markdown report generation
│   │   ├── critic.py            # Quality review agent
│   │   └── llm.py               # Shared Groq LLM instance
│   ├── graph/
│   │   ├── state.py             # AgentState TypedDict
│   │   ├── builder.py           # StateGraph construction
│   │   └── runner.py            # Async graph execution + streaming
│   ├── api/
│   │   ├── main.py              # FastAPI app + CORS
│   │   ├── routes/
│   │   │   ├── research.py      # POST /research, GET /stream/{id}
│   │   │   └── reports.py       # GET /reports, GET /reports/{id}
│   │   └── streaming.py         # SSE event formatter
│   ├── db/
│   │   ├── supabase_client.py   # Supabase CRUD
│   │   └── models.py            # Pydantic request/response models
│   ├── vector/
│   │   └── chroma_store.py      # ChromaDB vector store
│   ├── cache/
│   │   └── redis_client.py      # Redis state cache + pub/sub
│   ├── config.py                # Environment settings
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app/
│   │   ├── layout.tsx           # Root layout + nav
│   │   ├── page.tsx             # Home — query input
│   │   ├── research/[id]/
│   │   │   └── page.tsx         # Live agent status + report
│   │   └── reports/
│   │       └── page.tsx         # Report history
│   ├── components/
│   │   ├── QueryForm.tsx        # Research question form
│   │   ├── AgentStatusPanel.tsx # Real-time agent activity feed
│   │   └── ReportViewer.tsx     # Markdown viewer + download
│   ├── lib/
│   │   ├── sse.ts               # SSE client hook
│   │   └── utils.ts             # Utilities
│   ├── package.json
│   └── Dockerfile
├── supabase/
│   └── schema.sql               # Database schema
├── docker-compose.yml
├── render.yaml                  # Render.com deploy blueprint
└── README.md
```

---

## 🌐 Deployment (100% Free)

### Backend → Render.com

1. Push to GitHub
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your repo, set root to `/` and use `render.yaml`
4. Add environment variables (API keys)

### Frontend → Vercel

1. Go to [vercel.com](https://vercel.com) → New Project
2. Import your repo, set root directory to `frontend`
3. Set `NEXT_PUBLIC_API_URL` env var to your Render backend URL

### Database → Supabase

Already handled in Quick Start step 3.

---

## 🧪 Key Technical Patterns

| Pattern | Implementation |
|---------|---------------|
| **LangGraph Supervisor** | `graph/builder.py` — StateGraph with conditional edges |
| **Parallel Fan-Out** | Orchestrator → [web_search, doc_analyst] run simultaneously |
| **Self-Correction Loop** | Critic → Writer feedback loop (max 2 iterations) |
| **SSE Streaming** | Real-time agent status via `sse-starlette` |
| **Structured Output** | All LLM calls return Pydantic-validated JSON |
| **Graceful Degradation** | Tavily → DuckDuckGo fallback on quota exhaustion |
| **Vector RAG** | ChromaDB for document embeddings |
| **State Caching** | Redis for SSE reconnect resilience |

---

## 📝 Resume Bullet Point

> **ResearchMind AI** — Built a multi-agent AI research platform using **LangGraph** (supervisor pattern), **LangChain**, **FastAPI**, and **Next.js 14**. System autonomously orchestrates 6 specialized agents (search, analysis, synthesis, writing, critique) with parallel fan-out, self-correction loops, SSE streaming, and vector RAG. Deployed on Render + Vercel (free tier).

---

## 📄 License

MIT
