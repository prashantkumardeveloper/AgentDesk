<div align="center">

![AgentDesk Banner](docs/images/banner.svg)

# AgentDesk — Multi-Agent AI Customer Support Platform

**An intelligent, full-stack customer support platform powered by a central Router Agent, specialized Billing, Technical Support, and FAQ (RAG) agents, tool calling, and automated Human Escalation.**

[![Next.js](https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-4F46E5?style=for-the-badge)](https://langchain-ai.github.io/langgraph/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-API-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Motor-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel-black?style=for-the-badge&logo=vercel)](https://agentdesk-lemon.vercel.app)

</div>

---

## 🚀 Live Demo

**AgentDesk is live!**

[Visit AgentDesk – Live Application](https://agentdesk-lemon.vercel.app)

AgentDesk is deployed on **Vercel** using **Vercel Services** (`vercel.json`), serving both the **Next.js 15 App Router** frontend and the **FastAPI + LangGraph** Python serverless backend under unified same-origin `/api/*` routing (with interactive OpenAPI Swagger docs at `/docs`). The live deployment currently runs in transparent **Demo Mode** with an in-memory **Demo Store** so anyone can test multi-agent routing, RAG knowledge retrieval, analytics, and ticket escalation immediately without external API keys.

---

## Table of Contents

- [Live Demo](#-live-demo)
- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [Key Features](#key-features)
- [Multi-Agent Architecture](#multi-agent-architecture)
- [Technology Stack](#technology-stack)
- [Application Screenshots](#application-screenshots)
- [Project Folder Structure](#project-folder-structure)
- [Installation & Local Setup](#installation--local-setup)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [Agent Workflow Explanation](#agent-workflow-explanation)
- [Database Structure](#database-structure)
- [Testing Instructions](#testing-instructions)
- [Future Improvements](#future-improvements)
- [Developer Contact Information](#developer-contact-information)

---

## Project Overview

**AgentDesk** is a production-quality SaaS customer support platform built from scratch using **Next.js (App Router)**, **FastAPI**, **LangGraph**, **Google Gemini API**, **RAG (Retrieval-Augmented Generation)**, and **MongoDB**.

Instead of relying on a single monolithic prompt, AgentDesk decomposes customer support into a coordinated team of specialized AI agents orchestrated through a typed LangGraph state graph. Every incoming customer query is classified by the **Router Agent**, delegated to the right specialist (**Billing Agent**, **Technical Support Agent**, or **FAQ Agent**), enriched with real tool calls and knowledge retrieval, and seamlessly escalated to the **Human Escalation System** whenever human intervention is required.

---

## Problem Statement

Traditional customer support chatbots fail in real SaaS environments because:
1. **Single-prompt bots lack specialization** — billing policy, API diagnostics, and documentation QA require distinct prompts, guardrails, and tools.
2. **Hallucinated actions create risk** — generic bots may falsely claim a refund or payment was processed.
3. **Zero observability** — support teams cannot see *why* a bot routed a query or *which* tools it called.
4. **Broken human handoffs** — customers repeat themselves when escalated because conversation context and priority aren't preserved.

AgentDesk solves all four problems with deterministic-safe tool execution, transparent agent activity tracing, automated ticket creation with full transcript context, and a clean Demo Mode fallback when external API keys or MongoDB are unavailable.

---

## Key Features

- **Customer Support Chat Workspace (`/chat`)**:
  - Real-time conversational UI with customer persona switching, conversation history, typing indicators, loading states, and error handling.
  - Per-message attribution showing which specialized agent handled the query, confidence score, LLM mode (`Gemini` vs `Demo Mode`), expandable tool call records, and retrieved KB sources.
  - Live **Agent Activity Panel** displaying all 5 agents' statuses and step-by-step execution trace with millisecond latencies.
  - Prominent **Human Escalation Banner** displaying auto-generated Ticket IDs (`TKT-XXXX`) and queue assignments.
- **Agent Dashboard (`/agents`)**:
  - Live status, roles, bound tools, execution counts, average confidence, and real-time multi-agent activity stream.
- **Admin Analytics Dashboard (`/analytics`)**:
  - KPI cards (Total Conversations, Resolved Queries, Escalated Queries, AI Resolution Rate).
  - Interactive **Recharts** visualizations for 7-day Resolution Rate Trends and Agent Usage Analytics.
  - Agent Performance Breakdown table and Recent Support Tickets feed.
- **Support Ticket Management (`/tickets`)**:
  - Automatically generated escalation tickets + manual ticket creation modal.
  - Status (`open`, `in_progress`, `resolved`, `closed`) and priority (`low`, `medium`, `high`, `urgent`) filters, full attached conversation context, and resolution notes workflow.
- **Modular RAG Knowledge Base (`/knowledge-base`)**:
  - Hybrid **TF-IDF + vector cosine similarity** search across FAQs, technical runbooks, billing policies, and security docs, plus live article creation & re-indexing.
- **Provider Abstraction & Transparent Demo Mode**:
  - Supports **Google Gemini (`gemini-2.5-flash`)** when `GEMINI_API_KEY` is configured, and gracefully operates in clearly labeled **Demo Mode** with deterministic domain logic when offline or unconfigured.
- **Modern SaaS UI/UX**:
  - Inspired by Linear, Intercom, and Stripe Dashboard with responsive desktop/mobile layouts, light & dark modes, and centralized developer branding.
- **Authentication, RBAC & Security Hardening**:
  - User registration (`/signup`), email/password login (`/login`), password reset (`/forgot-password`, `/reset-password`), email verification, and logout backed by `scrypt` password hashing, HMAC-signed HTTP-only session cookies, and server-side session storage.
  - Role-Based Access Control (`customer` vs `admin`): customers access only their own conversations and tickets; admins access Analytics, Agent Dashboard, Ticket Management, Knowledge Base publishing, and User Management (`/admin/users`).
  - Sliding-window rate limiting on auth & chat endpoints, strict backend ownership checks (`403 Forbidden`), and HTTP security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`).

---

## Multi-Agent Architecture

![AgentDesk Multi-Agent Architecture](docs/images/architecture.svg)

### Orchestration Flow (Mermaid)

```mermaid
flowchart TD
    User["Customer Query (Next.js Chat UI)"] --> API["FastAPI REST Gateway (/api/chat)"]
    API --> Router["Router Agent\n(Intent Classification & Escalation Detection)"]

    Router -->|"billing_and_payments"| Billing["Billing Agent\n(Payments, Invoices, Subscriptions)"]
    Router -->|"technical_troubleshooting"| Technical["Technical Support Agent\n(Diagnostics & Runbooks)"]
    Router -->|"knowledge_base_faq"| FAQ["FAQ Agent\n(Hybrid RAG Retrieval)"]
    Router -->|"explicit_human_escalation"| Escalation["Human Escalation System\n(Ticket Creation & SLA Handoff)"]

    Billing -->|"Mock Billing Tools"| Tools["Support Toolbox\n(Customer, Payment, Invoice, Diagnostics, Ticket)"]
    Technical -->|"Diagnostics + Tech KB"| Tools
    Technical -->|"KB Lookup"| KB["Knowledge Base & RAG Engine\n(TF-IDF + Cosine Similarity)"]
    FAQ -->|"Semantic Retrieval"| KB

    Billing -->|"Refund / Dispute Handoff"| Escalation
    Technical -->|"Outage / Lockout Handoff"| Escalation
    Escalation -->|"Persist Ticket & Context"| DB[("MongoDB / Local Demo Store")]
    Billing --> DB
    Technical --> DB
    FAQ --> DB
```

---

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS 3, Lucide Icons, Recharts |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2, Pydantic Settings, Uvicorn |
| **AI & Orchestration** | LangGraph (`StateGraph`), Google Gemini API (`google-genai`), Provider Abstraction (`GeminiProvider` / `DemoLLMProvider`), Hybrid TF-IDF + Cosine Vector RAG |
| **Database** | MongoDB (`motor` async driver + `pymongo`) with zero-config Local Demo Store fallback |
| **Testing & Quality** | Pytest, Vitest, React Testing Library, Ruff, ESLint, TypeScript (`tsc --noEmit`) |

---

## Application Screenshots

> All screenshots below were captured locally from the running Next.js + FastAPI application.

### 1. Landing Page (`/`)
![AgentDesk Landing Page](docs/images/landing.png)

### 2. Customer Support Chat & Live Agent Activity Panel (`/chat`)
![Customer Support Chat and Agent Activity Panel](docs/images/chat.png)

### 3. Agent Dashboard (`/agents`)
![Agent Dashboard](docs/images/agents.png)

### 4. Admin Analytics Dashboard (`/analytics`)
![Analytics Dashboard](docs/images/analytics.png)

### 5. Support Tickets Management (`/tickets`)
![Support Tickets Management](docs/images/tickets.png)

### 6. Knowledge Base & Hybrid RAG Search (`/knowledge-base`)
![Knowledge Base Semantic Search](docs/images/knowledge-base.png)

### 7. Settings & System Runtime Status (`/settings`)
![Settings and About Page](docs/images/settings.png)

---

## Project Folder Structure

```text
AgentDesk/
├── backend/
│   ├── app/
│   │   ├── agents/              # Router, Billing, Technical, FAQ, and Escalation agents
│   │   ├── api/                 # FastAPI REST endpoints (/api/*)
│   │   ├── core/                # Settings, logging, Gemini/Demo LLM provider abstraction
│   │   ├── database/            # Async MongoDB + Demo Store repository & realistic seed data
│   │   ├── models/              # Pydantic v2 schemas & request/response contracts
│   │   ├── orchestration/       # LangGraph StateGraph multi-agent coordinator
│   │   ├── services/            # Modular RAG KnowledgeService & AnalyticsService
│   │   ├── tools/               # Functional billing, diagnostic, KB, and ticket tools
│   │   └── main.py              # FastAPI app factory & lifespan initialization
│   ├── tests/                   # Pytest API integration & multi-agent test suite
│   ├── pyproject.toml           # Ruff & Pytest configuration
│   └── requirements.txt         # Pinned minimum backend dependencies
├── frontend/
│   ├── src/
│   │   ├── __tests__/           # Vitest & React Testing Library tests
│   │   ├── app/                 # Next.js App Router pages (/, /chat, /agents, /analytics, /tickets, /knowledge-base, /settings)
│   │   ├── components/          # AppShell, SiteFooter, ThemeProvider, FormattedText
│   │   ├── config/              # Centralized developer & site metadata (src/config/site.ts)
│   │   ├── lib/                 # Typed REST API client
│   │   └── types/               # Shared TypeScript interfaces
│   ├── .env.example
│   ├── package.json
│   ├── tailwind.config.ts
│   └── tsconfig.json
├── docs/
│   └── images/                  # Custom SVG banner, architecture diagram, and genuine screenshots
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

---

## Installation & Local Setup

### Prerequisites
- **Python 3.11+**
- **Node.js 20+** and **npm**
- *(Optional)* **Google Gemini API Key** — application runs in transparent Demo Mode if omitted.
- *(Optional)* **MongoDB** URI — application falls back to a persistent Local Demo Store if omitted.

### 1. Clone the Repository
```bash
git clone https://github.com/prashantkumardeveloper/AgentDesk.git
cd AgentDesk
```

### 2. Backend Setup (FastAPI + LangGraph)
```bash
cd backend
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
The backend API and interactive Swagger docs will be available at:
- API Base: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`

### 3. Frontend Setup (Next.js App Router)
Open a new terminal from the project root:
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your browser.

---

## Environment Variables

Copy `.env.example` to `.env` (or `backend/.env` and `frontend/.env.local`) and customize as needed:

| Variable | Description | Default |
| :--- | :--- | :--- |
| `LLM_PROVIDER` | AI provider (`gemini` or `demo`) | `gemini` |
| `GEMINI_API_KEY` | Google Gemini API key (leave empty for Demo Mode) | `""` |
| `GEMINI_MODEL` | Gemini model name | `gemini-2.5-flash` |
| `MONGODB_URI` | MongoDB connection string (leave empty for Demo Store) | `""` |
| `MONGODB_DB_NAME` | Target MongoDB database name | `agentdesk` |
| `CORS_ORIGINS` | Allowed frontend origins | `http://localhost:3000,http://127.0.0.1:3000` |
| `NEXT_PUBLIC_API_URL` | Backend base URL used by Next.js | `http://localhost:8000` |
| `AUTH_SECRET` | Secret key for HMAC-signed session cookies | `""` |
| `ADMIN_EMAILS` | Comma-separated emails granted `admin` role on signup | `developer.prashant.kumar@gmail.com,admin@agentdesk.ai` |
| `GOOGLE_CLIENT_ID` | Optional Google OAuth client ID | `""` |
| `GOOGLE_CLIENT_SECRET` | Optional Google OAuth client secret | `""` |

---

## API Documentation

Interactive OpenAPI/Swagger documentation is served automatically at `/docs` and `/redoc`.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Returns backend health, active LLM mode (`gemini`/`demo`), DB mode (`mongodb`/`demo_store`), and KB count |
| `GET` | `/api/customers` | Lists mock customer profiles for testing personas |
| `POST` | `/api/chat` | Sends a customer message through the LangGraph multi-agent pipeline |
| `GET` | `/api/conversations` | Lists all conversations ordered by recent activity |
| `POST` | `/api/conversations` | Creates a new customer conversation |
| `GET` | `/api/conversations/{id}` | Fetches conversation metadata, messages, and execution trace |
| `DELETE` | `/api/conversations/{id}` | Deletes a conversation and its messages/activity |
| `GET` | `/api/tickets` | Lists support tickets (supports `status_filter` and `priority`) |
| `POST` | `/api/tickets` | Creates a support ticket manually |
| `PATCH` | `/api/tickets/{id}` | Updates ticket status, priority, or resolution notes |
| `GET` | `/api/agents/status` | Returns roster status, tools, and metrics for all 5 agents |
| `GET` | `/api/agents/activity` | Lists recent multi-agent orchestration steps |
| `GET` | `/api/analytics` | Returns KPI metrics, 7-day trend, agent usage, and recent tickets |
| `GET` | `/api/knowledge-base` | Lists Knowledge Base articles |
| `POST` | `/api/knowledge-base/search` | Hybrid TF-IDF + cosine similarity retrieval |
| `POST` | `/api/knowledge-base` | Adds and indexes a new Knowledge Base article |

---

## Agent Workflow Explanation

1. **Router Agent (`app/agents/router_agent.py`)**:
   Receives the query and recent conversation history, classifies intent (`billing`, `technical`, `faq`, or `escalation`), computes confidence, and detects immediate escalation signals (explicit human requests, outages, security issues, repeated unresolved turns).
2. **Billing Agent (`app/agents/billing_agent.py`)**:
   Calls `get_customer_details`, `check_payment_status`, `get_invoices`, and `check_subscription_status`. Reports exact mock payment/invoice IDs and strictly **never claims to process live payments or refunds**. If an actual refund or duplicate charge dispute is requested, it hands off to the Human Escalation System.
3. **Technical Support Agent (`app/agents/technical_agent.py`)**:
   Runs `run_account_diagnostics` to inspect account health/recent error signals (e.g., `HTTP 429`, `504 Webhook Timeout`) and queries `search_technical_kb` for grounded runbooks.
4. **FAQ Agent (`app/agents/faq_agent.py`)**:
   Uses `search_faqs` backed by `KnowledgeService` to retrieve top-scoring documentation snippets with source citations (`KB-001`..`KB-012`) and relevance scores.
5. **Human Escalation System (`app/agents/escalation_agent.py`)**:
   Determines queue (`Billing Operations`, `Tier-2 Enterprise Engineering`, `Tier-2 Security Support`, `Tier-2 Human Support`), assigns priority, invokes `create_support_ticket` (`TKT-XXXX`) with full transcript context, and marks the conversation escalated via `escalate_conversation`.

---

## Database Structure

When `MONGODB_URI` is configured, AgentDesk stores documents across the following collections (and mirrors the exact schema in the local Demo Store when running offline):

- `customers`: Customer profiles, plan tier, subscription status, MRR, and recent diagnostic signals.
- `payments` & `invoices`: Mock billing records clearly flagged with `is_mock: true`.
- `conversations`: Session metadata, active agent, escalation flag, and linked `ticket_id`.
- `messages`: Full message history including `agent_type`, `confidence`, `tool_calls`, `sources`, and `llm_mode`.
- `tickets`: Support tickets (`TKT-XXXX`), priority, status, assigned queue, escalation reason, and conversation transcript context.
- `agent_activity`: Granular orchestration trace steps with latencies (`duration_ms`) and actions.
- `knowledge_base`: Indexed FAQ, technical, billing, and security articles.

---

## Testing Instructions

### Backend Tests (Pytest + Ruff)
```bash
cd backend
.\.venv\Scripts\pytest.exe -v
.\.venv\Scripts\ruff.exe check app
```

### Frontend Tests, Typecheck, Lint & Build
```bash
cd frontend
npm run typecheck
npm test
npm run lint
npm run build
```

---

## Future Improvements

- Real-time WebSocket / SSE streaming of token-by-token agent reasoning and tool calls.
- Role-based authentication (RBAC) for customer portal vs. internal support agents.
- Live webhook notifications (Slack / Email / PagerDuty) when Urgent tickets are created.
- Vector database adapter (MongoDB Atlas Vector Search or Qdrant) for large-scale enterprise KBs.

---

## Developer Contact Information

<div align="left">

**Designed & Developed by Prashant Kumar**  
*Building intelligent AI-powered solutions.*

- **Developer:** Prashant Kumar
- **Email:** [developer.prashant.kumar@gmail.com](mailto:developer.prashant.kumar@gmail.com)
- **Mobile:** [+91 8102985206](tel:+918102985206)
- **GitHub:** [https://github.com/prashantkumardeveloper/AgentDesk](https://github.com/prashantkumardeveloper/AgentDesk)

</div>
