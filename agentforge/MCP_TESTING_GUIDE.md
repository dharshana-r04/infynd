# 🚀 MCP Connection UI - Quick Start Testing Guide

## The Complete User Flow

```
╔════════════════════════════════════════════════════════════════════════╗
║                    USER TYPES TASK                                     ║
║              "Send daily emails to team and                            ║
║               post updates to Slack"                                   ║
╚════════════════════════════════════════════════════════════════════════╝
                              ↓
╔════════════════════════════════════════════════════════════════════════╗
║               BACKEND: Intent Parsed                                    ║
║        parse_intent() → tools_needed: ["gmail", "slack"]              ║
╚════════════════════════════════════════════════════════════════════════╝
                              ↓
╔════════════════════════════════════════════════════════════════════════╗
║            FRONTEND: MCPConnectPanel Injected                          ║
║        (appears as agent message bubble in chat)                       ║
║                                                                         ║
║  ┌──────────────────────────────────────────────────────────────────┐ ║
║  │ 🔗 Connect Your Tools                                            │ ║
║  │ This agent needs access to these tools                           │ ║
║  │ before I can build your workflow.                                │ ║
║  │                                                                  │ ║
║  │ REQUIRED:                                                        │ ║
║  │ ┌──────────────────────┐  ┌──────────────────────┐              │ ║
║  │ │ 📧 Gmail             │  │ 💬 Slack             │              │ ║
║  │ │ Read & send emails   │  │ Post messages        │              │ ║
║  │ │ [Connect →]          │  │ [Connect →]          │              │ ║
║  │ └──────────────────────┘  └──────────────────────┘              │ ║
║  │                                                                  │ ║
║  │ OTHER AVAILABLE:                                                 │ ║
║  │ [📊 Sheets🔜] [📝 Notion🔜] [🔶 HubSpot🔜]                     │ ║
║  │ [🎯 Jira🔜] [🐦 Twitter🔜] [📸 Instagram🔜]                   │ ║
║  │ [💚 WhatsApp🔜] [📅 Calendar🔜]                                │ ║
║  │                                                                  │ ║
║  │ [Continue to Build Agent →]  ← disabled                         │ ║
║  └──────────────────────────────────────────────────────────────────┘ ║
╚════════════════════════════════════════════════════════════════════════╝
                              ↓
        USER CLICKS "Connect →" ON FIRST TOOL (Gmail)
                              ↓
╔════════════════════════════════════════════════════════════════════════╗
║                  ANIMATION SEQUENCE                                    ║
║                                                                         ║
║  ┌──────────────────────┐                                             ║
║  │ 📧 Gmail             │  Button shows: ⟳ Connecting...            ║
║  │ Read & send emails   │                                             ║
║  │ [⟳ Connecting...]    │  (spinner rotating)                        ║
║  └──────────────────────┘                                             ║
║                                         (1.5s passes)                  ║
║  ┌──────────────────────┐                                             ║
║  │ 📧 Gmail             │  Card turns green                           ║
║  │ Read & send emails   │  Checkmark appears: ✅                     ║
║  │ [✅ Connected]       │  Button disabled                            ║
║  └──────────────────────┘  (all animated)                             ║
╚════════════════════════════════════════════════════════════════════════╝
                              ↓
        USER CLICKS "Connect →" ON SECOND TOOL (Slack)
                              ↓
              (Same animation sequence repeats)
                              ↓
╔════════════════════════════════════════════════════════════════════════╗
║              ALL REQUIRED TOOLS CONNECTED ✅                           ║
║                                                                         ║
║  Bottom of MCPConnectPanel:                                            ║
║  [Continue to Build Agent →]  ← NOW ENABLED                           ║
║   (Gradient animation, clickable)                                      ║
╚════════════════════════════════════════════════════════════════════════╝
                              ↓
        USER CLICKS "Continue to Build Agent →"
                              ↓
╔════════════════════════════════════════════════════════════════════════╗
║              onAllConnected() Fires                                    ║
║                                                                         ║
║  1. MCPConnectPanel hidden                                             ║
║  2. Agent message appears: "✅ Tools connected!"                       ║
║  3. Building animation: (1.5s delay)                                   ║
║  4. Workflow preview appears ↓                                         ║
╚════════════════════════════════════════════════════════════════════════╝
                              ↓
╔════════════════════════════════════════════════════════════════════════╗
║              WORKFLOW PREVIEW WITH CONNECTED TOOLS BAR                 ║
║                                                                         ║
║  🔗 Connected: [📧 Gmail ✅] [💬 Slack ✅]                            ║
║                                                                         ║
║  [Workflow graph with nodes and edges]                                │ ║
║                                                                         ║
║  Tools needed: [gmail] [slack]                                        │ ║
║  Trigger: Manual                                                      │ ║
║  [🚀 Deploy Agent] [🧪 Test run]                                     │ ║
╚════════════════════════════════════════════════════════════════════════╝
```

---

## 🧪 How to Test

### Test 1: Live UI Testing

**Step 1: Start Backend**
```bash
cd D:\INFERRA_AI\agentforge
python start.py
```
Wait for: "Uvicorn running on 0.0.0.0:8000"

**Step 2: Start Frontend (new terminal)**
```bash
cd D:\INFERRA_AI\agentforge\frontend
npm run dev
```
Wait for: "Local: http://localhost:5173"

**Step 3: Open Browser**
```
http://localhost:5173
```

**Step 4: Test the Flow**
```
Type in chat: "Send weekly emails to customers and post to Slack"

Expected:
  1. MCPConnectPanel appears with Gmail & Slack required
  2. Click Gmail "Connect →"
  3. Button shows spinner, then turns green
  4. Click Slack "Connect →"
  5. Button shows spinner, then turns green
  6. "Continue to Build Agent →" button becomes enabled
  7. Click it
  8. Success message appears
  9. Workflow preview shows connected tools bar
```

### Test 2: API Testing (Terminal)

**Get all tools**
```bash
curl http://localhost:8000/mcp/tools
```
Expected: List of 10 tools (gmail, slack available; sheets, notion, etc coming_soon)

**Connect a tool**
```bash
curl -X POST http://localhost:8000/mcp/connect \
  -H "Content-Type: application/json" \
  -d '{"tool":"gmail","agent_id":"test-agent-123"}'
```
Expected:
```json
{
  "status": "connected",
  "tool": "gmail",
  "tool_display": "Gmail",
  "icon": "📧",
  "message": "📧 Gmail connected successfully!"
}
```

**Check connection status**
```bash
curl "http://localhost:8000/mcp/status?agent_id=test-agent-123"
```
Expected:
```json
{
  "agent_id": "test-agent-123",
  "connections": [{"tool": "gmail", "status": "connected", "connected_at": "..."}],
  "connected_count": 1
}
```

**Try a coming_soon tool**
```bash
curl -X POST http://localhost:8000/mcp/connect \
  -H "Content-Type: application/json" \
  -d '{"tool":"sheets","agent_id":"test-agent-123"}'
```
Expected:
```json
{
  "status": "coming_soon",
  "tool": "sheets",
  "tool_display": "Google Sheets",
  "icon": "📊",
  "message": "📊 Google Sheets is coming soon!"
}
```

### Test 3: Database Persistence

After connecting tools in the UI:
```bash
sqlite3 ./data/agentforge.db "SELECT * FROM mcp_connections;"
```
Expected: Rows showing connected tools with agent_id and timestamp

---

## ✅ Verification Checklist

- [ ] MCPConnectPanel appears as agent message bubble
- [ ] Tool cards show with correct icons and descriptions
- [ ] Required tools have glowing yellow border
- [ ] Connect buttons are clickable
- [ ] Clicking Connect shows spinner animation
- [ ] After ~1.5s, card turns green with checkmark
- [ ] All required tools must be connected before Continue enabled
- [ ] Continue button has gradient animation when enabled
- [ ] Clicking Continue hides panel and shows workflow
- [ ] Connected tools bar appears above workflow
- [ ] Workflow shows correct nodes and edges
- [ ] Test & Deploy buttons work

---

## 🐛 Troubleshooting

### MCPConnectPanel doesn't appear
- Check: Did you type a task that requires tools?
- Try: "Send email and post to Slack" (clearly needs both)
- Check browser console for errors

### Buttons don't respond
- Check: Backend is running (python start.py)
- Check: /mcp/tools endpoint is accessible
- Check: Open http://localhost:8000/mcp/tools in browser

### Tools show as "undefined"
- Run: `npm run build` in frontend directory
- Restart: npm run dev
- Clear browser cache (Ctrl+Shift+Del)

### Animation is jerky
- This is normal on slower machines
- CSS animations are set to 0.3-1.5s
- Check: Browser GPU acceleration enabled

### Connections not saving
- Check: SQLite file exists at ./data/agentforge.db
- Check: mcp_connections table created (see DB Persistence test)
- Check: Agent ID is consistent in requests

---

## 📊 Database Structure

```sql
CREATE TABLE mcp_connections (
    id TEXT PRIMARY KEY,
    agent_id TEXT NOT NULL,
    tool_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'connected',
    is_mock BOOLEAN DEFAULT 1,
    connected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(agent_id, tool_name)
)
```

---

## 🎨 Component Hierarchy

```
ChatBuilder
├── MCPConnectPanel (when showMcpPanel=true)
│   ├── Tool Card (for each required tool)
│   │   ├── Icon + Name
│   │   ├── Description
│   │   └── Connect Button
│   ├── Optional Tools (badges)
│   └── Continue Button
├── Workflow Card (when mcpPhase="connected")
│   ├── Connected Tools Bar
│   ├── ReactFlow Graph
│   ├── Meta Row (tools, trigger, buttons)
│   └── Control Buttons
└── Message List
    ├── User messages
    └── Agent messages
        ├── MCP Connect Panel (special render)
        └── Regular text messages
```

---

## 🔄 State Machine Diagram

```
                    ┌─────────────┐
                    │   INITIAL   │
                    │   PHASE     │
                    └──────┬──────┘
                           │ user types task
                           ▼
                    ┌─────────────┐
                    │  PARSING    │ (onBuild)
                    │  INTENT     │
                    └──────┬──────┘
                           │
              ┌────────────┴────────────┐
              │                         │
         NO TOOLS                    tools_needed>0
              │                         │
              ▼                         ▼
        ┌─────────────┐         ┌──────────────────┐
        │   DIRECT    │         │ MCP_CONNECTING   │
        │  WORKFLOW   │         │ showMcpPanel     │
        └─────────────┘         │ (MCPConnectPanel)│
                                └────────┬─────────┘
                                         │ user connects
                                         │ all tools
                                         ▼
                                ┌────────────────────┐
                                │ MCP_CONNECTED      │
                                │ hide panel, wait   │
                                │ 1.5s for animation │
                                └────────┬───────────┘
                                         │ animation done
                                         ▼
                                ┌────────────────────┐
                                │  WORKFLOW_PREVIEW  │
                                │ show connected bar │
                                │ enable test/deploy │
                                └────────────────────┘
```

---

## 📞 Support

If you encounter issues:

1. Check browser console (F12)
2. Check backend logs (terminal where you ran python start.py)
3. Verify both servers are running (8000 and 5173)
4. Clear frontend cache: `npm run build && npm run dev`
5. Reset database: `rm ./data/agentforge.db`, restart

---

## 🎉 Success Indicators

**When everything works:**

✅ Type task requiring multiple tools  
✅ MCPConnectPanel appears in chat  
✅ Tool cards show with correct icons  
✅ Connect buttons animate to green  
✅ Continue button activates when all connected  
✅ Workflow preview shows connected tools bar  
✅ Connections persist in database  
✅ Status endpoint returns active connections  

**You're good to go!** 🚀
