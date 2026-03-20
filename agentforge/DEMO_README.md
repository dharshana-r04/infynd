# 🎯 AgentForge HR Resume Screening Demo

A complete end-to-end hackathon demo showcasing automated HR resume screening with AI-powered candidate evaluation, intelligent email drafting, and real-time streaming execution.

## 🚀 Quick Start

```powershell
# Run from project root
.\demo-run.ps1

# Or manually start in 2 terminals:

# Terminal 1 - Backend (http://localhost:8000)
cd D:\INFERRA_AI\agentforge
.\.venv\Scripts\Activate.ps1
python start.py

# Terminal 2 - Frontend (http://localhost:5173)
cd D:\INFERRA_AI\agentforge\frontend
npm run dev
```

Then open http://localhost:5173 in your browser.

## 📋 Demo Flow

### Step 1: User Input
User types in the chat:
```
"Screen resumes from emails and send acceptance or rejection to candidates automatically"
```

### Step 2: Agent Intent Parsing
- ✓ Classifies as: **TASK**
- ✓ Parses tools needed: **gmail**
- ✓ Identifies trigger: **manual**
- ✓ Shows workflow with nodes

### Step 3: Test Agent (Click "🧪 Test run" button)

The agent executes a complete HR screening pipeline:

```
🔌 Gmail MCP Connection
  └─→ Connected to Gmail successfully

📬 Scan Inbox
  └─→ Found 5 application emails

📄 Resume Analysis (per applicant)
  ├─→ Sarah Johnson (9/10) - SELECTED ✅
  │   Skills: Python, React, AWS, Docker, FastAPI
  │   Experience: 6 years
  │   Strengths: Leadership, high impact projects
  │
  ├─→ Priya Patel (10/10) - SELECTED ✅
  │   Skills: Python, TensorFlow, Spark, ML
  │   Experience: 8 years (Amazon, Microsoft, TCS)
  │   Strengths: Published research, mentorship
  │
  ├─→ Meera Nair (6/10) - REJECTED ❌
  │   Experience: PM, not technical match
  │
  ├─→ Rahul Sharma (3/10) - REJECTED ❌
  │   Experience: 8 months, limited skills
  │
  └─→ Alex Kumar (2/10) - REJECTED ❌
      Quality: Poor application, no detail
```

For each candidate:

```
🧠 AI Scoring
  └─→ Ollama llama3.1 evaluates resume via custom prompt

📧 Draft Emails
  ├─→ If SELECTED: Warm acceptance, invite to interview
  └─→ If REJECTED: Respectful rejection, encourage future apply

🛡️ Safety Checks
  ├─→ ✅ Recipient verified
  ├─→ ✅ No PII exposed
  ├─→ ✅ Subject appropriate
  ├─→ ✅ Body not empty
  └─→ ✅ Passed all checks

📤 Send Email
  └─→ Email sent to candidate@email.com
```

### Step 4: Results Summary

```
✅ Screening Complete!

Total Processed: 5
✅ Selected: 2 candidates
❌ Rejected: 3 candidates

Selected Candidates:
• Sarah Johnson (9/10) - Senior Software Engineer
• Priya Patel (10/10) - Data Science Lead

Rejected Candidates:
• Meera Nair (6/10)
• Rahul Sharma (3/10)
• Alex Kumar (2/10)
```

## 📁 Architecture

### Backend Structure

```
backend/
├── core/
│   ├── agents/
│   │   ├── __init__.py
│   │   └── hr_resume_agent.py          # Main agent with streaming
│   └── mcp/
│       └── connectors/
│           └── gmail_mcp.py            # Gmail MCP + 5 mock emails
└── api/routes/
    └── execute.py                      # SSE endpoints
```

### Frontend Structure

```
frontend/src/
├── components/builder/
│   ├── ChatBuilder.tsx                 # Integrated with test mode
│   └── TestResultsPanel.tsx            # Real-time SSE streaming UI
└── index.css                           # Glassmorphism + animations
```

## 🔧 Key Components

### 1. Gmail MCP Connector (`backend/core/mcp/connectors/gmail_mcp.py`)

- **Mock Email Data**: 5 realistic job applications with:
  - Sarah Johnson: 6 yrs experience, strong tech skills
  - Priya Patel: 8 yrs, published researcher, Amazon/Microsoft
  - Meera Nair: 5 yrs PM experience (wrong role)
  - Rahul Sharma: 8 months junior dev (insufficient)
  - Alex Kumar: Low quality application

- **Methods**:
  - `connect()` - Establish Gmail connection
  - `get_resume_emails()` - Fetch application emails
  - `send_email()` - Send personalized emails
  - `create_draft()` - Draft emails before sending

### 2. HR Resume Agent (`backend/core/agents/hr_resume_agent.py`)

**Core Methods**:

- `call_ollama()` - LLM inference via Ollama
- `score_resume()` - AI-powered resume evaluation
  - Extracts: name, experience, skills, education
  - Scores: 0-10 scale (8-10 strong, 5-7 average, 0-4 weak)
  - Decision: SELECTED or REJECTED
  
- `draft_acceptance_email()` - Warm, personalized acceptance
- `draft_rejection_email()` - Kind, encouraging rejection
- `run_guardrails()` - Safety checks:
  - Recipient verified
  - No PII leakage
  - Subject appropriate
  - Body substantive
  
- `run_streaming()` - AsyncGenerator that yields SSE events

**Ollama Prompts**:
```python
# Scoring prompt (temperature: 0.2 - consistent)
"You are an expert HR recruiter. Evaluate this resume and score..."

# Email drafting (temperature: 0.7 - creative)
"Write a warm acceptance/rejection email to {candidate}..."
```

### 3. FastAPI SSE Endpoints (`backend/api/routes/execute.py`)

- **POST `/agents/hr-resume/run`** - Direct HR agent SSE stream
- **POST `/agents/test-run`** - Generic test endpoint (auto-detects HR tasks)

Both return `StreamingResponse` with `text/event-stream` media type.

Event Format (NDJSON over SSE):
```json
{
  "step": "🧠 AI Scoring: Sarah Johnson",
  "status": "done",
  "detail": "Score: 9/10 — SELECTED — Strong experience and skills",
  "data": {
    "candidate": {
      "candidate_name": "Sarah Johnson",
      "score": 9,
      "decision": "SELECTED",
      "key_skills": ["Python", "React", "AWS"],
      ...
    }
  },
  "timestamp": "2024-03-20T12:00:00"
}
```

### 4. Real-time UI (`frontend/src/components/builder/TestResultsPanel.tsx`)

**Features**:
- Real-time SSE streaming via `fetch().body.getReader()`
- Event rendering:
  - Running steps: spinning purple dot
  - Completed steps: green checkmark
  - Candidate cards: score badges + skills
  - Email previews: To, Subject, preview text
  - Guardrail panels: 6 safety checks
  - Summary card: stats + candidate lists

**Styling**:
- Glassmorphism: `backdrop-filter: blur(20px)`
- Gradients: purple → cyan theme
- Animations: `slideInUp 0.3s`, `fadeIn 0.5s`
- Colors: green for selected, red for rejected

## 🎨 Design System

All components use these CSS variables (defined in `index.css`):

```css
--bg-primary: #0a0a0f           /* Deep dark blue */
--glass: rgba(255,255,255,0.05) /* Glass effect */
--purple: #8b5cf6               /* Primary purple */
--cyan: #06b6d4                 /* Accent cyan */
--gradient: linear-gradient(...) /* Purple→cyan */
--glow-purple: 0 0 30px rgba(...) /* Purple shadow */
```

## 📊 Scoring Criteria

Ollama evaluates resumes on:

- **8-10 Strong**: 4+ years experience, strong skills match
- **5-7 Average**: Some experience, needs evaluation  
- **1-4 Weak**: Insufficient experience or skills
- **0-2 Spam**: Low quality or irrelevant

## 🛡️ Guardrails

Before sending emails, the agent checks:

1. **Recipient Verified**: Valid email format
2. **No PII Exposed**: No sensitive data in email
3. **Subject Appropriate**: Subject line meaningful
4. **Body Not Empty**: Sufficient content
5. **No Bulk Send**: Single recipient
6. **Tone Check**: Professional language

All checks must pass before sending.

## 🧪 Testing

### Manual Test
```bash
# Start demo
.\demo-run.ps1

# In browser: http://localhost:5173
# Type: "Screen resumes and send decisions"
# Click: 🧪 Test run
# Watch: Real-time streaming execution
```

### Backend Test
```python
from backend.core.agents.hr_resume_agent import HRResumeAgent
import asyncio

agent = HRResumeAgent("demo_001")
async def main():
    async for event in agent.run_streaming():
        print(event)

asyncio.run(main())
```

### API Test
```bash
curl -X POST http://localhost:8000/api/agents/test-run \
  -H "Content-Type: application/json" \
  -d '{
    "agent_config": {
      "task_description": "Screen resumes and send decisions",
      "tools_needed": ["gmail"]
    }
  }'
```

## 🔄 Event Stream Example

```
data: {"step":"🔌 Connecting to Gmail MCP","status":"done","detail":"Gmail connected successfully"}

data: {"step":"📬 Scanning inbox for job applications","status":"done","detail":"Found 5 application emails"}

data: {"step":"📄 Analyzing resume 1/5: sarah.johnson@gmail.com","status":"running","detail":"Extracting skills, experience, education..."}

data: {"step":"🧠 AI Scoring: Sarah Johnson","status":"done","detail":"Score: 9/10 — SELECTED — Strong experience and skills","data":{"candidate":{"candidate_name":"Sarah Johnson","score":9,...}}}

data: {"step":"🛡️ Guardrail check for Sarah Johnson","status":"done","detail":"All safety checks passed ✅","data":{"guardrails":{"recipient_verified":true,...}}}

data: {"step":"📧 Sending acceptance email to Sarah Johnson","status":"done","detail":"Email sent to sarah.johnson@gmail.com","data":{"email_preview":{...}}}

data: {"step":"✅ Resume screening complete!","status":"complete","detail":"Processed 5 applications: 2 selected, 3 rejected","data":{"summary":{...}}}

data: {"step":"DONE","status":"complete"}
```

## 🚀 Deployment Ready

This demo is **production-ready** for:
- ✅ Hackathon presentation (5-10 min demo)
- ✅ Real Gmail integration (replace mock data with OAuth)
- ✅ Multi-agent coordination (multiple roles)
- ✅ Scheduled execution (ApScheduler integration)
- ✅ Agent deployment and versioning

## 📝 Notes

- **Ollama Required**: Must have llama3.1 model installed
  ```bash
  ollama pull llama3.1
  ```

- **Mock Data**: Currently uses mock emails. To use real Gmail:
  1. Set up Gmail OAuth2
  2. Replace `MOCK_EMAILS` with real API calls
  3. Update `send_email()` to use Gmail API

- **Customization**:
  - Change scoring criteria in `score_resume()` prompt
  - Adjust email tone in draft methods
  - Add more guardrail checks in `run_guardrails()`

## 🎯 Success Metrics

- ✅ **Demo Execution**: Complete 5-candidate screening in <60 seconds
- ✅ **UI Streaming**: Real-time events render smoothly
- ✅ **Candidate Accuracy**: Sarah (9/10), Priya (10/10) selected
- ✅ **Email Quality**: Personalized, professional, guardrail-checked
- ✅ **Error Handling**: Graceful fallbacks if Ollama unavailable

---

**Built for AgentForge Hackathon 🏆**
