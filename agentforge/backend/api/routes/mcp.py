import sqlite3
import uuid
from datetime import datetime

from fastapi import APIRouter, Query

from backend.config import get_settings
from backend.core.mcp.tool_registry import MCP_TOOLS

settings = get_settings()
router = APIRouter(prefix="/mcp", tags=["mcp"])


def _get_db_connection():
    """Get a SQLite connection"""
    return sqlite3.connect(settings.sqlite_path)


def _ensure_mcp_table():
    """Ensure the mcp_connections table exists"""
    conn = _get_db_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS mcp_connections (
                id TEXT PRIMARY KEY,
                agent_id TEXT NOT NULL,
                tool_name TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'connected',
                is_mock BOOLEAN DEFAULT 1,
                connected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(agent_id, tool_name)
            )
        """)
        conn.commit()
    finally:
        conn.close()


@router.get("/tools")
async def get_tools(agent_id: str = Query("", description="Optional agent ID to check connection status")):
    """
    Get all available MCP tools and their connection status for an agent
    """
    _ensure_mcp_table()
    
    # Get connected tools for this agent
    connected = set()
    if agent_id:
        conn = _get_db_connection()
        try:
            rows = conn.execute(
                "SELECT tool_name FROM mcp_connections WHERE agent_id = ?",
                (agent_id,)
            ).fetchall()
            connected = {row[0] for row in rows}
        finally:
            conn.close()
    
    # Build tools list with connection status
    tools = []
    for key, tool in MCP_TOOLS.items():
        tools.append({
            "key": key,
            "name": tool["name"],
            "icon": tool["icon"],
            "description": tool["description"],
            "status": tool["status"],
            "connected": key in connected,
            "actions": tool.get("actions", []),
        })
    
    return {"tools": tools}


@router.post("/connect")
async def connect_tool(body: dict):
    """
    Connect an MCP tool for an agent
    """
    _ensure_mcp_table()
    
    tool_name = body.get("tool", "").lower()
    agent_id = body.get("agent_id", "temp_agent")
    
    # Validate tool exists
    tool = MCP_TOOLS.get(tool_name)
    if not tool:
        return {
            "status": "error",
            "message": f"Unknown tool: {tool_name}",
            "tool": tool_name,
        }
    
    # Check if tool is coming soon
    if tool["status"] == "coming_soon":
        return {
            "status": "coming_soon",
            "tool": tool_name,
            "tool_display": tool["name"],
            "icon": tool["icon"],
            "message": f"{tool['icon']} {tool['name']} is coming soon!",
        }
    
    # Save connection to database
    conn = _get_db_connection()
    try:
        connection_id = str(uuid.uuid4())
        conn.execute("""
            INSERT OR REPLACE INTO mcp_connections 
            (id, agent_id, tool_name, status, is_mock, connected_at)
            VALUES (?, ?, ?, 'connected', 1, ?)
        """, (connection_id, agent_id, tool_name, datetime.utcnow().isoformat()))
        conn.commit()
    finally:
        conn.close()
    
    return {
        "status": "connected",
        "tool": tool_name,
        "tool_display": tool["name"],
        "icon": tool["icon"],
        "mock": True,
        "message": f"{tool['icon']} {tool['name']} connected successfully!",
        "available_actions": tool.get("actions", []),
    }


@router.get("/status")
async def get_connection_status(agent_id: str = Query(..., description="Agent ID")):
    """
    Get MCP connection status for an agent
    """
    _ensure_mcp_table()
    
    conn = _get_db_connection()
    try:
        rows = conn.execute(
            "SELECT tool_name, status, connected_at FROM mcp_connections WHERE agent_id = ?",
            (agent_id,)
        ).fetchall()
        
        connections = [
            {
                "tool": row[0],
                "status": row[1],
                "connected_at": row[2],
            }
            for row in rows
        ]
        
        return {
            "agent_id": agent_id,
            "connections": connections,
            "connected_count": len(connections),
        }
    finally:
        conn.close()


@router.delete("/disconnect")
async def disconnect_tool(agent_id: str = Query(...), tool: str = Query(...)):
    """
    Disconnect an MCP tool for an agent
    """
    _ensure_mcp_table()
    
    conn = _get_db_connection()
    try:
        conn.execute(
            "DELETE FROM mcp_connections WHERE agent_id = ? AND tool_name = ?",
            (agent_id, tool),
        )
        conn.commit()
        
        return {
            "status": "disconnected",
            "tool": tool,
            "message": f"Disconnected from {tool}",
        }
    finally:
        conn.close()
