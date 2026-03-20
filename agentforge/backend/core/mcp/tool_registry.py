# Comprehensive MCP tools registry
MCP_TOOLS = {
    "gmail": {
        "name": "Gmail",
        "icon": "📧",
        "description": "Read & send emails",
        "status": "available",
        "actions": ["read_emails", "send_email", "create_draft", "label_email"],
    },
    "slack": {
        "name": "Slack",
        "icon": "💬",
        "description": "Post messages to channels",
        "status": "available",
        "actions": ["post_message", "send_dm", "create_thread"],
    },
    "sheets": {
        "name": "Google Sheets",
        "icon": "📊",
        "description": "Read & write spreadsheets",
        "status": "coming_soon",
        "actions": [],
    },
    "notion": {
        
        "name": "Notion",
        "icon": "📝",
        "description": "Create & manage pages",
        "status": "coming_soon",
        "actions": [],
    },
    "hubspot": {
        "name": "HubSpot",
        "icon": "🔶",
        "description": "Manage contacts & deals",
        "status": "coming_soon",
        "actions": [],
    },
    "jira": {
        "name": "Jira",
        "icon": "🎯",
        "description": "Create & track issues",
        "status": "coming_soon",
        "actions": [],
    },
    "twitter": {
        "name": "Twitter",
        "icon": "🐦",
        "description": "Post & engage",
        "status": "coming_soon",
        "actions": [],
    },
    "instagram": {
        "name": "Instagram",
        "icon": "📸",
        "description": "Share & engage",
        "status": "coming_soon",
        "actions": [],
    },
    "whatsapp": {
        "name": "WhatsApp",
        "icon": "💚",
        "description": "Send messages",
        "status": "coming_soon",
        "actions": [],
    },
    "calendar": {
        "name": "Google Calendar",
        "icon": "📅",
        "description": "Schedule & manage events",
        "status": "coming_soon",
        "actions": [],
    },
}


def discover_tools() -> list[str]:
    return [
        "gmail_read_emails",
        "gmail_send_email",
        "slack_post_message",
        "jira_create_ticket",
    ]


def is_tool_allowed(tool_name: str, allowed_tools: list[str]) -> bool:
    return tool_name in allowed_tools
