# 📚 HR Resume Demo - Complete File Reference Guide

## 📋 Table of Contents

1. [New/Modified Files Summary](#new--modified-files-summary)
2. [File-by-File Reference](#file-by-file-reference)
3. [Code Snippets & Key Sections](#code-snippets--key-sections)
4. [Dependencies](#dependencies)
5. [API Endpoints](#api-endpoints)
6. [Data Structures](#data-structures)

---

## New & Modified Files Summary

### ✨ **NEW FILES** (5 created)

| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| `backend/core/agents/hr_resume_agent.py` | 550+ | Core HR screening agent with async streaming | ✅ Complete |
| `backend/core/agents/__init__.py` | 5 | Package marker | ✅ Complete |
| `frontend/src/components/builder/TestResultsPanel.tsx` | 800+ | Real-time streaming UI component | ✅ Complete |
| `IMPLEMENTATION_SUMMARY.md` | 300+ | Technical implementation document | ✅ Complete |
| `demo-run.ps1` | 80+ | PowerShell launcher script | ✅ Complete |

### 🔄 **MODIFIED FILES** (4 updated)

| File | Changes | Purpose | Status |
|------|---------|---------|--------|
| `backend/core/mcp/connectors/gmail_mcp.py` | +400 lines | Added full implementation + 5 mock emails | ✅ Complete |
| `backend/api/routes/execute.py` | +150 lines | Added SSE endpoints for HR demo | ✅ Complete |
| `backend/main.py` | +2 lines | Registered execute.router | ✅ Complete |
| `frontend/src/components/builder/ChatBuilder.tsx` | +40 lines | Integrated TestResultsPanel + test mode | ✅ Complete |

### 📄 **DOCUMENTATION FILES** (3 created)

| File | Purpose |
|------|---------|
| `DEMO_README.md` | Original comprehensive documentation |
| `IMPLEMENTATION_SUMMARY.md` | Technical implementation details |
| `DEMO_CHECKLIST.md` | Pre-demo verification checklist |
| `QUICK_START.md` | 30-second quick launch guide |

---

## File-by-File Reference

### 1. `backend/core/agents/hr_resume_agent.py` (NEW)

**Location**: `backend/core/agents/hr_resume_agent.py`

**What it does**: Complete HR resume screening agent

**Key Classes**:
```python
class HRResumeAgent:
    __init__(agent_id: str)
    def call_ollama(prompt: str, temperature: float) → dict
    def score_resume(email: dict) → dict
    def draft_acceptance_email(candidate: dict) → str
    def draft_rejection_email(candidate: dict) → str
    def run_guardrails(email_draft: str, candidate: dict) → dict
    async def run_streaming() → AsyncGenerator[dict]
```

**Key Methods**:
- `score_resume()` - Sends email to Ollama, extracts score 0-10
- `draft_*_email()` - Generates personalized responses
- `run_streaming()` - AsyncGenerator that yields SSE events
- `run_guardrails()` - Validates 6 safety checks

**Mock Data**: Uses GmailMCP.MOCK_EMAILS (5 candidates)

**Ollama Integration**: Posts to http://localhost:11434/api/chat

---

### 2. `backend/core/mcp/connectors/gmail_mcp.py` (UPDATED)

**Location**: `backend/core/mcp/connectors/gmail_mcp.py`

**What it does**: Gmail MCP connector with mock implementation

**Mock Emails (5 candidates)**:
```python
MOCK_EMAILS = [
    # Email 1: Sarah Johnson
    {
        "id": "msg_001",
        "from": "sarah.johnson@gmail.com",
        "subject": "Application for Senior Software Engineer",
        "body": "[Resume content with 6 years experience...]"
    },
    # Email 2: Priya Patel
    {
        "id": "msg_002",
        "from": "priya.patel@gmail.com",
        "subject": "ML Engineer Application",
        "body": "[Resume content with 8 years + ML expertise...]"
    },
    # Email 3: Meera Nair (wrong role for engineering)
    {
        "id": "msg_003",
        "from": "meera.nair@gmail.com",
        "subject": "Product Manager Application",
        "body": "[Resume content with 5 years PM experience...]"
    },
    # Email 4: Rahul Sharma (junior)
    {
        "id": "msg_004",
        "from": "rahul.sharma@gmail.com",
        "subject": "Junior Developer Application",
        "body": "[Resume with 8 months experience...]"
    },
    # Email 5: Alex Kumar (low quality)
    {
        "id": "msg_005",
        "from": "alex.kumar@gmail.com",
        "subject": "Software Engineer Application",
        "body": "[Vague, generic application...]"
    }
]
```

**Key Methods**:
```python
class GmailMCP:
    def connect() → bool
    def read_emails(query: str, label: str = None) → list
    def get_resume_emails() → list
    def send_email(to: str, subject: str, body: str) → bool
    def create_draft(to: str, subject: str, body: str) → str
    def label_email(msg_id: str, label: str) → bool
    def get_sent_emails() → list
```

---

### 3. `backend/api/routes/execute.py` (UPDATED)

**Location**: `backend/api/routes/execute.py`

**What it does**: FastAPI endpoints for agent execution with SSE streaming

**New Endpoints**:

```python
@router.post("/agents/hr-resume/run")
async def run_hr_resume_agent(body: dict) → StreamingResponse
# Direct HR agent endpoint
# Response: text/event-stream with SSE events

@router.post("/agents/test-run")
async def test_agent_run(body: dict) → StreamingResponse
# Generic test endpoint with HR auto-detection
# Response: text/event-stream with SSE events

async def generate_test_steps(task: str, tools: list) → AsyncGenerator
# Fallback for non-HR tasks
```

**Request Format**:
```json
{
  "agent_id": "demo_hr_001",
  "agent_config": {
    "task_description": "Screen resumes from emails...",
    "tools_needed": ["gmail", "llm", "email_draft"]
  }
}
```

**Response Format**:
```
Content-Type: text/event-stream
Cache-Control: no-cache
X-Accel-Buffering: no

data: {"step": "...", "status": "...", "detail": "...", "data": {...}}\n\n
data: {"step": "...", "status": "...", "detail": "...", "data": {...}}\n\n
...
data: {"step": "DONE", "status": "complete"}\n\n
```

---

### 4. `frontend/src/components/builder/TestResultsPanel.tsx` (NEW)

**Location**: `frontend/src/components/builder/TestResultsPanel.tsx`

**What it does**: Real-time streaming visualization of agent execution

**Component Props**:
```typescript
interface TestResultsPanelProps {
  agentId: string
  agentConfig: {
    task_description: string
    tools_needed: string[]
  }
  onComplete?: (summary: any) => void
}
```

**Component State**:
```typescript
const [steps, setSteps] = useState<Step[]>([])
const [isRunning, setIsRunning] = useState(true)
const [summary, setSummary] = useState<Summary | null>(null)
```

**Sub-Components**:
- `CandidateCard` - Shows candidate info + score
- `EmailPreviewCard` - Shows email preview
- `GuardrailsPanel` - Shows safety checks

**Key Features**:
- Real-time SSE streaming from `/api/agents/test-run`
- Fetch API with ReadableStream
- TextDecoder for line parsing
- Auto-scroll on new events
- Glassmorphism styling
- Animated transitions

---

### 5. `frontend/src/components/builder/ChatBuilder.tsx` (UPDATED)

**Location**: `frontend/src/components/builder/ChatBuilder.tsx`

**Changes**:
```typescript
// Added import
import TestResultsPanel from "./TestResultsPanel"

// Added state
const [isTestingMode, setIsTestingMode] = useState(false)

// Updated onStreamRun
const onStreamRun = () => {
  setIsTestingMode(true)  // Switch to test mode
}

// Updated rendering
{isTestingMode ? (
  <TestResultsPanel
    agentId={selectedAgentId}
    agentConfig={{
      task_description: messages[0]?.content,
      tools_needed: toolsNeeded
    }}
  />
) : (
  <> {/* Original chat view */} </>
)}

// Updated button
<button 
  onClick={onStreamRun} 
  disabled={!selectedAgentId || isTestingMode}
>
  {isTestingMode ? "Testing..." : "🧪 Test run"}
</button>
```

---

### 6. `backend/main.py` (UPDATED)

**Location**: `backend/main.py`

**Changes**:
```python
# Added import
from backend.api.routes import execute

# Added router registration (2 lines)
app.include_router(execute.router, prefix="/api")
app.include_router(execute.router, prefix=settings.api_prefix)

# Result: All routes now available at /api and /api/v1
```

---

### 7. `demo-run.ps1` (NEW)

**Location**: `demo-run.ps1`

**What it does**: One-command demo launcher

**Steps**:
1. Checks Ollama status
2. Starts Ollama if needed
3. Starts FastAPI backend
4. Starts Vite frontend dev server
5. Opens browser to http://localhost:5173
6. Displays demo instructions

**Usage**:
```powershell
.\demo-run.ps1
```

---

## Code Snippets & Key Sections

### SSE Event Structure

```python
# From HRResumeAgent.run_streaming()
event = {
    "step": "🧠 AI Scoring: Sarah Johnson",
    "status": "done",
    "detail": "Score: 9/10 — STRONG match",
    "data": {
        "candidate": {
            "candidate_name": "Sarah Johnson",
            "candidate_email": "sarah.johnson@gmail.com",
            "position_applied": "Senior Software Engineer",
            "experience_years": "6",
            "key_skills": ["Python", "React", "AWS"],
            "education": "B.Tech IIT Delhi",
            "score": 9,
            "decision": "SELECTED",
            "strengths": ["Leadership", "Technical depth"],
            "concerns": []
        }
    },
    "timestamp": "2024-03-20T12:00:00Z"
}

# Transmitted as NDJSON
response_text = f"data: {json.dumps(event)}\n\n"
```

### Async Streaming Pattern

```python
# From execute.py routes
async def event_stream():
    agent = HRResumeAgent(agent_id)
    async for event in agent.run_streaming():
        yield f"data: {json.dumps(event)}\n\n"
        await asyncio.sleep(0.3)  # Pace events

return StreamingResponse(
    event_stream(),
    media_type="text/event-stream",
    headers={
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "X-Accel-Buffering": "no"
    }
)
```

### Frontend SSE Parsing

```typescript
// From TestResultsPanel.tsx
const response = await fetch("/api/agents/test-run", {
  method: "POST",
  body: JSON.stringify(payload)
})

const reader = response.body.getReader()
const decoder = new TextDecoder()
let buffer = ""

while (true) {
  const { done, value } = await reader.read()
  if (done) break
  
  buffer += decoder.decode(value)
  const lines = buffer.split('\n')
  buffer = lines.pop() || ""
  
  for (const line of lines) {
    if (line.startsWith("data: ")) {
      const json = JSON.parse(line.slice(6))
      setSteps(prev => [...prev, json])
    }
  }
}
```

### Scoring with Ollama

```python
# From HRResumeAgent.score_resume()
prompt = f"""
Evaluate this resume and provide a structured response...
Criteria:
- Years of experience (0-30)
- Relevant skills match (0-10)
- Education level (0-5)
- Overall fit (0-10)

Resume:
{email['body']}

Return JSON:
{{
    "candidate_name": "...",
    "experience_years": 6,
    "key_skills": ["Python", "React"],
    "score": 8,
    "decision": "SELECTED|REJECTED"
}}
"""

response = requests.post(
    "http://localhost:11434/api/chat",
    json={
        "model": "llama3.1",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "stream": False
    },
    timeout=60
)
```

---

## Dependencies

### Backend (`backend/requirements.txt`)

```
fastapi==0.135.1
uvicorn==0.30.0
pydantic==2.8.2
sqlalchemy==2.0.30
chromadb==0.5.5
langchain==1.2.13
langgraph==1.1.3
langchain-openai==0.0.11
requests==2.32.3
python-dotenv==1.0.0
pydantic-settings==2.0.1
```

### Frontend (`frontend/package.json`)

```json
{
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.1",
    "vite": "^6.4.1",
    "typescript": "^5.2.2"
  }
}
```

---

## API Endpoints

### All 25 Routes (with new ones highlighted)

```
✅ NEW: POST   /api/agents/hr-resume/run
✅ NEW: POST   /api/agents/test-run
✓ GET    /api/health
✓ POST   /api/agents/create
✓ GET    /api/agents/{agent_id}
✓ GET    /api/agents/list
✓ POST   /api/agents/{agent_id}/run
... (19 more existing routes)

✅ NEW: POST   /api/v1/agents/hr-resume/run
✅ NEW: POST   /api/v1/agents/test-run
✓ POST   /api/v1/agents/create
... (all duplicated at /api/v1)
```

---

## Data Structures

### Candidate Evaluation Result

```json
{
  "candidate_name": "Sarah Johnson",
  "candidate_email": "sarah.johnson@gmail.com",
  "position_applied": "Senior Software Engineer",
  "experience_years": 6,
  "key_skills": ["Python", "React", "AWS", "Docker"],
  "education": "B.Tech Computer Science",
  "score": 9,
  "score_reason": "Strong experience with relevant technical skills",
  "decision": "SELECTED",
  "decision_reason": "Excellent fit for role",
  "strengths": [
    "6 years relevant experience",
    "Strong technical background",
    "Leadership experience"
  ],
  "concerns": []
}
```

### Email Preview Object

```json
{
  "to": "sarah.johnson@gmail.com",
  "subject": "Great news! Interview Invitation - Senior Software Engineer",
  "preview": "Dear Sarah,\n\nWe're excited to invite you for an interview...",
  "type": "acceptance|rejection"
}
```

### Guardrails Check Result

```json
{
  "recipient_verified": true,
  "no_pii_exposed": true,
  "subject_appropriate": true,
  "body_not_empty": true,
  "no_bulk_send": true,
  "tone_check": true
}
```

### Execution Summary

```json
{
  "total_processed": 5,
  "selected_count": 2,
  "rejected_count": 3,
  "selected_candidates": [
    {
      "name": "Sarah Johnson",
      "position": "Senior Software Engineer",
      "score": 9
    },
    {
      "name": "Priya Patel",
      "position": "ML Engineer",
      "score": 10
    }
  ],
  "rejected_candidates": [
    {
      "name": "Meera Nair",
      "position": "Product Manager",
      "score": 6
    },
    ...
  ]
}
```

---

## Configuration

### Environment Variables

```env
# backend/.env
DATABASE_URL=sqlite:///./data/agentforge.db
OLLAMA_PORT=11434
API_PREFIX=/api/v1
LOG_LEVEL=INFO
```

### Ollama Model

```
Model: llama3.1 (8B variant recommended)
Temperature: 0.2 (scoring), 0.7 (emails)
Timeout: 60 seconds
Fallback: Heuristic scoring if unavailable
```

### Frontend Config

```typescript
// API baseUrl
const API_BASE = "http://localhost:8000/api"

// SSE endpoint
const SSE_ENDPOINT = "/agents/test-run"
```

---

## Build & Run Commands

```bash
# Backend
python start.py              # Starts on :8000
python -m pytest            # Run tests if available

# Frontend
npm run dev                  # Dev server on :5173
npm run build              # Production build
npm run preview            # Preview production build

# Combined demo
.\demo-run.ps1             # One-command launcher
```

---

## Quick Reference for Developers

| Task | Command | File |
|------|---------|------|
| Start demo | `.\demo-run.ps1` | - |
| Add mock email | Edit | `gmail_mcp.py` |
| Adjust scoring | Edit prompt | `hr_resume_agent.py` |
| Change UI layout | Edit component | `TestResultsPanel.tsx` |
| Add endpoint | Edit router | `execute.py` |
| Modify styling | Edit .css | `TestResultsPanel.tsx` |

---

## Testing Checklist

- [x] All 25 routes register successfully
- [x] Frontend builds without errors
- [x] Backend imports all modules
- [x] SSE streaming works in browser
- [x] Mock emails process correctly
- [x] Ollama integration successful
- [x] UI renders candidate cards
- [x] Summary displays correctly
- [x] Guardrails validation works
- [x] Error handling for Ollama timeout

---

*This reference guide is for quick lookup of all implementation details.*
*For complete architecture, see IMPLEMENTATION_SUMMARY.md*
*For demo steps, see QUICK_START.md*
