from enum import Enum
from typing import Callable, Dict, List


class TaskType(Enum):
    HR_RESUME_SCREENING = "hr_resume_screening"
    SALES_FOLLOWUP = "sales_followup"
    SLACK_REPORT = "slack_report"
    INVOICE_CHASE = "invoice_chase"
    SOCIAL_MEDIA = "social_media"
    SUPPORT_TICKETS = "support_tickets"
    GENERIC = "generic"


def detect_task_type(task_description: str) -> TaskType:
    t = (task_description or "").lower()
    if any(w in t for w in ["resume", "screen", "candidate", "hiring", "applicant", "cv"]):
        return TaskType.HR_RESUME_SCREENING
    if any(w in t for w in ["follow up", "followup", "lead", "prospect", "cold email", "outreach"]):
        return TaskType.SALES_FOLLOWUP
    if any(w in t for w in ["slack", "report", "summary", "weekly", "daily update"]):
        return TaskType.SLACK_REPORT
    if any(w in t for w in ["invoice", "payment", "overdue", "billing", "chase"]):
        return TaskType.INVOICE_CHASE
    if any(w in t for w in ["instagram", "twitter", "social media", "post", "caption", "linkedin"]):
        return TaskType.SOCIAL_MEDIA
    if any(w in t for w in ["ticket", "support", "helpdesk", "classify", "customer issue"]):
        return TaskType.SUPPORT_TICKETS
    return TaskType.GENERIC


def get_questions_for_task(task_type: TaskType) -> List[str]:
    questions: Dict[TaskType, List[str]] = {
        TaskType.HR_RESUME_SCREENING: [
            "What is your HR email inbox to scan? (e.g. hr@company.com)",
            "What are your screening criteria? (e.g. Python, 3 years exp, CS degree)",
            "What email should candidates receive replies FROM?",
            "What is your company name?",
        ],
        TaskType.SALES_FOLLOWUP: [
            "Which email account has your leads? (e.g. sales@company.com)",
            "How many days of no reply before sending follow-up?",
            "What product or service should the follow-up promote?",
            "What is your company name?",
        ],
        TaskType.SLACK_REPORT: [
            "Which Slack channel should I post to? (e.g. #sales)",
            "What data source should I pull from? (Google Sheets URL or describe)",
            "What day and time should this run? (e.g. Every Monday 9AM)",
            "What metrics are most important to include?",
        ],
        TaskType.INVOICE_CHASE: [
            "Which email account receives invoice notifications?",
            "How many days overdue before sending a reminder?",
            "What email should reminders be sent FROM?",
            "What is your company name?",
        ],
        TaskType.SOCIAL_MEDIA: [
            "Which platform should I create content for? (Instagram/Twitter/LinkedIn)",
            "What is your brand or product about?",
            "What tone should the content have? (Professional/Casual/Energetic)",
            "How many posts should I create per week?",
        ],
        TaskType.SUPPORT_TICKETS: [
            "Where do support tickets come in? (Email/Slack/Zendesk)",
            "What categories should tickets be classified into?",
            "What email or channel should urgent tickets be escalated to?",
            "What is your company name?",
        ],
        TaskType.GENERIC: [
            "What email or tool should this agent connect to?",
            "What specific rules or criteria should the agent follow?",
            "Where should the agent send its output or notifications?",
            "What is your company name?",
        ],
    }
    return questions.get(task_type, questions[TaskType.GENERIC])


def get_workflow_nodes_for_task(task_type: TaskType) -> List[dict]:
    nodes: Dict[TaskType, List[dict]] = {
        TaskType.HR_RESUME_SCREENING: [
            {"id": "1", "label": "Scan HR Inbox", "desc": "Read emails from last 7 days", "type": "tool", "tool": "gmail"},
            {"id": "2", "label": "Extract Resume Data", "desc": "Parse candidate info from each email", "type": "llm"},
            {"id": "3", "label": "Score Each Candidate", "desc": "AI rates against your criteria 1-10", "type": "llm"},
            {"id": "4", "label": "Accept or Reject Decision", "desc": "Score >= 6 accepts, below rejects", "type": "condition"},
            {"id": "5", "label": "Draft Personalized Email", "desc": "Write unique email for each candidate", "type": "llm"},
            {"id": "6", "label": "Safety Guardrails", "desc": "Verify recipients and content safety", "type": "guardrail"},
            {"id": "7", "label": "Send Emails via Gmail", "desc": "Deliver acceptance and rejection emails", "type": "tool", "tool": "gmail"},
            {"id": "8", "label": "Save Results to Database", "desc": "Log all results and emails sent", "type": "memory"},
        ],
        TaskType.SALES_FOLLOWUP: [
            {"id": "1", "label": "Scan Sales Inbox", "desc": "Find emails with no reply in X days", "type": "tool", "tool": "gmail"},
            {"id": "2", "label": "Extract Lead Info", "desc": "Get name, company, last interaction", "type": "llm"},
            {"id": "3", "label": "Check Reply Status", "desc": "Confirm no reply received", "type": "condition"},
            {"id": "4", "label": "Draft Follow-up Email", "desc": "Personalized email mentioning product", "type": "llm"},
            {"id": "5", "label": "Safety Check", "desc": "Verify not already followed up today", "type": "guardrail"},
            {"id": "6", "label": "Send Follow-up", "desc": "Send via Gmail MCP", "type": "tool", "tool": "gmail"},
            {"id": "7", "label": "Update CRM Log", "desc": "Record follow-up sent", "type": "memory"},
        ],
        TaskType.SLACK_REPORT: [
            {"id": "1", "label": "Fetch Data Source", "desc": "Pull data from Sheets or database", "type": "tool", "tool": "sheets"},
            {"id": "2", "label": "Analyze Metrics", "desc": "Calculate key numbers and trends", "type": "llm"},
            {"id": "3", "label": "Generate Summary", "desc": "Write concise report with insights", "type": "llm"},
            {"id": "4", "label": "Format for Slack", "desc": "Structure as readable Slack message", "type": "llm"},
            {"id": "5", "label": "Safety Check", "desc": "Ensure no sensitive data exposed", "type": "guardrail"},
            {"id": "6", "label": "Post to Slack", "desc": "Send to designated channel", "type": "tool", "tool": "slack"},
            {"id": "7", "label": "Save Report Log", "desc": "Store report for history", "type": "memory"},
        ],
        TaskType.INVOICE_CHASE: [
            {"id": "1", "label": "Scan Invoice Inbox", "desc": "Find overdue payment emails", "type": "tool", "tool": "gmail"},
            {"id": "2", "label": "Extract Invoice Details", "desc": "Get amount, due date, client info", "type": "llm"},
            {"id": "3", "label": "Check Overdue Status", "desc": "Compare due date vs today", "type": "condition"},
            {"id": "4", "label": "Draft Reminder Email", "desc": "Professional payment reminder", "type": "llm"},
            {"id": "5", "label": "Safety Check", "desc": "Verify correct client and amount", "type": "guardrail"},
            {"id": "6", "label": "Send Reminder", "desc": "Email payment reminder to client", "type": "tool", "tool": "gmail"},
            {"id": "7", "label": "Log Chase Attempt", "desc": "Record reminder sent in database", "type": "memory"},
        ],
        TaskType.SOCIAL_MEDIA: [
            {"id": "1", "label": "Load Brand Context", "desc": "Read brand guidelines and past posts", "type": "memory"},
            {"id": "2", "label": "Generate Post Ideas", "desc": "AI creates content concepts", "type": "llm"},
            {"id": "3", "label": "Write Post Copy", "desc": "Draft captions and hashtags", "type": "llm"},
            {"id": "4", "label": "Content Review", "desc": "Check tone, length, brand alignment", "type": "condition"},
            {"id": "5", "label": "Safety Guardrails", "desc": "Scan for inappropriate content", "type": "guardrail"},
            {"id": "6", "label": "Schedule or Post", "desc": "Publish to selected platform", "type": "tool", "tool": "social"},
            {"id": "7", "label": "Save Content Log", "desc": "Record all posts created", "type": "memory"},
        ],
        TaskType.SUPPORT_TICKETS: [
            {"id": "1", "label": "Fetch New Tickets", "desc": "Read incoming support emails", "type": "tool", "tool": "gmail"},
            {"id": "2", "label": "Classify Issue", "desc": "AI categorizes ticket type", "type": "llm"},
            {"id": "3", "label": "Check Urgency", "desc": "Determine priority level", "type": "condition"},
            {"id": "4", "label": "Draft Response", "desc": "Generate helpful reply", "type": "llm"},
            {"id": "5", "label": "Safety Check", "desc": "Review response before sending", "type": "guardrail"},
            {"id": "6", "label": "Send Reply", "desc": "Email response to customer", "type": "tool", "tool": "gmail"},
            {"id": "7", "label": "Log Ticket", "desc": "Save ticket and response to database", "type": "memory"},
        ],
    }
    return nodes.get(task_type, nodes[TaskType.HR_RESUME_SCREENING])


def _load_runner(module_path: str, fn_name: str) -> Callable:
    try:
        module = __import__(module_path, fromlist=[fn_name])
        return getattr(module, fn_name)
    except Exception:
        from backend.core.agents.generic_agent import run_generic_agent

        return run_generic_agent


def get_agent_runner(task_type: TaskType):
    if task_type == TaskType.HR_RESUME_SCREENING:
        return _load_runner("backend.core.agents.hr_resume_agent", "run_hr_agent")
    if task_type == TaskType.SALES_FOLLOWUP:
        return _load_runner("backend.core.agents.sales_followup_agent", "run_sales_agent")
    if task_type == TaskType.SLACK_REPORT:
        return _load_runner("backend.core.agents.slack_report_agent", "run_slack_agent")
    if task_type == TaskType.INVOICE_CHASE:
        return _load_runner("backend.core.agents.invoice_agent", "run_invoice_agent")
    if task_type == TaskType.SOCIAL_MEDIA:
        return _load_runner("backend.core.agents.social_media_agent", "run_social_agent")
    if task_type == TaskType.SUPPORT_TICKETS:
        return _load_runner("backend.core.agents.support_agent", "run_support_agent")
    return _load_runner("backend.core.agents.generic_agent", "run_generic_agent")
