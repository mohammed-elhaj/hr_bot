# Arabic HR Assistant: a tool-calling agent with RAG

[![tests](https://github.com/mohammed-elhaj/hr_bot/actions/workflows/tests.yml/badge.svg)](https://github.com/mohammed-elhaj/hr_bot/actions/workflows/tests.yml)

An Arabic-first HR assistant for employees and HR admins. Employees chat in Arabic or English: the agent answers policy questions from the company's own documents, checks vacation balances, files vacation requests and opens support tickets. Admins upload policy documents and review tickets from a dashboard.

It is a full-stack app: a **LangChain structured-chat agent on Gemini** behind a **Flask API**, with a **React + TypeScript** frontend, packaged with **Docker** and Gunicorn.

## What the agent can do

| Tool | What it does | Backed by |
|---|---|---|
| `PolicyQuery` | Answers HR policy questions from uploaded documents | RAG: OpenAI embeddings + ChromaDB |
| `CheckVacationBalance` | Looks up an employee's annual, used and remaining days | `vacations.csv` |
| `CreateVacationRequest` | Files an annual, sick or emergency leave request (`VT-…`) | `tickets.csv` |
| `CreateSupportTicket` | Opens a support ticket (`ST-…`), only after the user confirms | `tickets.csv` |

The system prompt makes the agent check the balance before filing leave, ask for explicit approval before opening a ticket, and reuse details from the conversation history, which is stored per employee.

## Architecture

```mermaid
flowchart LR
    subgraph Frontend [React + TypeScript]
        E[Employee chat]
        A[Admin dashboard]
    end
    subgraph Backend [Flask API]
        API["/api/chat, /api/admin/*, /api/employee/*"]
        AG[LangChain structured-chat agent<br/>Gemini 2.0 Flash]
        H[(Chat history<br/>per employee)]
    end
    subgraph Tools
        R[PolicyQuery<br/>RAG]
        V[CheckVacationBalance]
        T[CreateVacationRequest]
        S[CreateSupportTicket]
    end
    D[(ChromaDB<br/>policy chunks)]
    C[(CSV: vacations, tickets)]

    E --> API
    A --> API
    API --> AG
    AG <--> H
    AG --> R & V & T & S
    R --> D
    V & T & S --> C
    A -- upload PDF/DOCX --> D
```

Document ingestion splits PDF, DOCX and TXT files with separators that respect Arabic punctuation (`؟`, `،`), embeds the chunks with `text-embedding-ada-002` and stores one Chroma collection per document, so admins can switch documents on and off.

## Tech stack

- **Agent & RAG:** LangChain (structured-chat agent, `StructuredTool`), Gemini 2.0 Flash, OpenAI embeddings, ChromaDB
- **Backend:** Python, Flask, pandas, Gunicorn
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Framer Motion
- **Deployment:** Docker, Gunicorn (container listens on `$PORT`, as Cloud Run expects)
- **Testing:** pytest, GitHub Actions

## Repository layout

The app lives in `Desktop/HR/HR_Chatbot-main/`:

```
HR_Chatbot-main/
├── backend/
│   ├── app.py              # Flask API and static file serving
│   ├── agent.py            # HRAgent: Gemini + tools + prompt
│   ├── rag_system.py       # document processing, embeddings, Chroma
│   ├── tools/              # the four agent tools
│   └── tests/              # pytest suite for the tools (no API keys needed)
├── frontend/               # React + TypeScript app (Vite)
├── scripts/seed_demo_data.py
├── Dockerfile
└── .env.example
```

## Run it locally

You need Python 3.10+, Node 18+, a Gemini API key and an OpenAI API key.

**Backend** (serves the API on port 5000):

```bash
cd Desktop/HR/HR_Chatbot-main
python scripts/seed_demo_data.py          # demo vacation balances for users 1001, 1002, 9001
cp .env.example backend/.env              # then add your API keys
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

**Frontend** (in a second terminal; Vite forwards `/api` calls to the backend):

```bash
cd Desktop/HR/HR_Chatbot-main/frontend
npm install
npm run dev
```

Sign in with the demo users `user1` (employee 1001), `user2` (employee 1002) or `admin`. This is a demo login with mock users, not real authentication.

## Tests

The tool tests run without API keys or LLM packages:

```bash
cd Desktop/HR/HR_Chatbot-main/backend
pip install pandas pytest
pytest -q tests
```

They cover vacation balance lookups and updates, inclusive day counting for leave requests (including rejecting an end date before the start date), ticket status updates and support ticket IDs. GitHub Actions runs them on every push.

## Limitations

- Users are mocked and there is no real authentication.
- CSV files stand in for an HR database; they are fine for a demo, not for concurrent writes.
- Answer quality hasn't been measured with an evaluation set yet.
