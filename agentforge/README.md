# AgentForge

No-code AI Agent Builder scaffold with FastAPI backend, LangGraph-inspired orchestration modules, RAG pipeline stubs, MCP connector stubs, and a React chat-style builder frontend.

## Quick start

1. Copy .env.example to .env
2. Start stack:

```bash
docker compose up --build
```

3. Open:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000/docs

## Backend local run

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

## Frontend local run

```bash
cd frontend
npm install
npm run dev
```
