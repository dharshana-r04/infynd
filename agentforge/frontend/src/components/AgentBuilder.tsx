import React, { useState, useEffect } from 'react';
import { useAgentFlow } from '../hooks/useAgentFlow';

interface WorkflowNode {
  id: string;
  label: string;
  desc: string;
  type: 'input' | 'llm' | 'tool' | 'condition' | 'memory' | 'guardrail';
  tool?: string;
}

const DEFAULT_TOOL_DESCRIPTIONS: Record<string, string> = {
  gmail: 'Read inbox and send emails',
  slack: 'Send updates to channels',
  sheets: 'Read and write spreadsheet data',
  notion: 'Update docs and databases',
  ollama: 'Local LLM reasoning',
};

const TOOL_ICONS: Record<string, string> = {
  gmail: '📧',
  slack: '💬',
  sheets: '📊',
  notion: '📝',
  ollama: '🧠',
};

const STEP_ICONS: Record<WorkflowNode['type'], string> = {
  input: '📥',
  llm: '🧠',
  tool: '🔧',
  condition: '🚦',
  memory: '💾',
  guardrail: '🛡️',
};

const TYPE_COLORS: Record<WorkflowNode['type'], string> = {
  input: 'var(--cyan)',
  llm: 'var(--purple)',
  tool: 'var(--green)',
  condition: 'var(--orange)',
  memory: 'var(--purple-light)',
  guardrail: 'var(--red)',
};

export const AgentBuilder: React.FC = () => {
  const { task, taskType, blueprint, setStep, connectedTools, addConnectedTool, setRunConfig } =
    useAgentFlow();
  const [nodes, setNodes] = useState<WorkflowNode[]>([]);
  const [requiredTools, setRequiredTools] = useState<string[]>([]);
  const [visibleNodes, setVisibleNodes] = useState<string[]>([]);
  const [connectingTool, setConnectingTool] = useState<string | null>(null);
  const [launching, setLaunching] = useState(false);

  const getDefaultNodes = (incomingTaskType: string): WorkflowNode[] => {
    if (incomingTaskType === 'hr_resume_screening') {
      return [
        { id: '1', label: 'Scan HR Inbox', desc: 'Read emails from last 7 days', type: 'tool', tool: 'gmail' },
        { id: '2', label: 'Extract Resumes', desc: 'Parse candidate info from emails', type: 'llm' },
        { id: '3', label: 'Score Each Candidate', desc: 'AI rates against your criteria', type: 'llm' },
        { id: '4', label: 'Check Criteria Match', desc: 'Accept if score >= 6, reject otherwise', type: 'condition' },
        { id: '5', label: 'Draft Personalized Email', desc: 'Write unique email for each candidate', type: 'llm' },
        { id: '6', label: 'Safety Guardrails', desc: 'Verify recipients and content', type: 'guardrail' },
        { id: '7', label: 'Send via Gmail', desc: 'Deliver acceptance/rejection emails', type: 'tool', tool: 'gmail' },
        { id: '8', label: 'Save to Memory', desc: 'Remember what was processed', type: 'memory' },
      ];
    }

    if (incomingTaskType === 'sales_followup') {
      return [
        { id: '1', label: 'Scan Sales Inbox', desc: 'Find leads with no response', type: 'tool', tool: 'gmail' },
        { id: '2', label: 'Extract Lead Context', desc: 'Capture lead and product details', type: 'llm' },
        { id: '3', label: 'Draft Follow-up', desc: 'Generate personalized outreach', type: 'llm' },
        { id: '4', label: 'Send Follow-up', desc: 'Deliver email via Gmail', type: 'tool', tool: 'gmail' },
      ];
    }

    if (incomingTaskType === 'slack_report') {
      return [
        { id: '1', label: 'Fetch Report Data', desc: 'Read source metrics', type: 'tool', tool: 'sheets' },
        { id: '2', label: 'Summarize Trends', desc: 'Generate insights', type: 'llm' },
        { id: '3', label: 'Post to Slack', desc: 'Send summary to channel', type: 'tool', tool: 'slack' },
      ];
    }

    return [
      { id: '1', label: 'Receive Task', desc: 'Start workflow from trigger', type: 'input' },
      { id: '2', label: 'Process with AI', desc: 'Apply reasoning and extraction', type: 'llm' },
      { id: '3', label: 'Execute Tool Action', desc: 'Run target integration', type: 'tool' },
    ];
  };

  useEffect(() => {
    const resolvedNodes =
      (Array.isArray(blueprint?.workflow_nodes) && blueprint.workflow_nodes.length > 0
        ? blueprint.workflow_nodes
        : Array.isArray(blueprint?.steps) && blueprint.steps.length > 0
          ? blueprint.steps
          : getDefaultNodes(useAgentFlow.getState().taskType)) as WorkflowNode[];
    const toolsFromBlueprint = Array.isArray(blueprint?.tools_needed)
      ? blueprint.tools_needed.map((t: unknown) => String(t).toLowerCase())
      : ['gmail'];

    setNodes(resolvedNodes);
    setRequiredTools(toolsFromBlueprint.length > 0 ? toolsFromBlueprint : ['gmail']);
    setVisibleNodes([]);

    resolvedNodes.forEach((node, idx) => {
      setTimeout(() => {
        setVisibleNodes((prev) => [...prev, node.id]);
      }, idx * 600);
    });
  }, [blueprint, task, taskType]);

  const connectTool = async (toolName: string) => {
    setConnectingTool(toolName);
    try {
      await fetch('http://localhost:8000/mcp/connect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tool: toolName, agent_id: 'temp' }),
      });
    } catch {
      // Mock mode: continue so flow is never blocked.
    } finally {
      addConnectedTool(toolName);
      setConnectingTool(null);
    }
  };

  const handleLaunch = async () => {
    setLaunching(true);

    const reqs = useAgentFlow.getState().requirements;
    const getAns = (i: number) => reqs[i]?.answer || '';

    const config = {
      hr_email: getAns(0) || 'hr@company.com',
      criteria: getAns(1) || 'Python, 3 years experience',
      from_email: getAns(2) || 'hr@company.com',
      company_name: getAns(3) || 'Our Company',
      days: 7,
      task: useAgentFlow.getState().task,
    };

    setRunConfig({
      hr_email: config.hr_email,
      criteria: config.criteria,
      from_email: config.from_email,
      company_name: config.company_name,
      days: config.days,
    });

    try {
      await fetch('http://localhost:8000/agents', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: 'Resume Screening Agent',
          config,
          status: 'active',
        }),
      });
    } catch {
      // Never block progression if backend save fails.
    }

    setLaunching(false);
    useAgentFlow.getState().setStep(4);
  };

  const allRequiredConnected = requiredTools.every((tool) =>
    connectedTools.includes(tool)
  );

  const comingSoonTools = ['hubspot', 'airtable', 'salesforce', 'dropbox', 'discord', 'jira', 'notion', 'sheets'];

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '60% 40%',
        gap: '20px',
        height: '100%',
        padding: '40px',
        overflowY: 'auto',
      }}
    >
      {/* Left: Workflow */}
      <div>
        <h2 style={{ marginBottom: '24px' }}>Building Your Agent</h2>
        <p className="text-muted" style={{ marginBottom: '32px' }}>
          {String(blueprint?.agent_name || 'Automation Agent')}
        </p>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {nodes.map((node) => {
            const isVisible = visibleNodes.includes(node.id);
            const borderColor = TYPE_COLORS[node.type];

            return (
              <div
                key={node.id}
                className="card"
                style={{
                  borderLeft: `4px solid ${borderColor}`,
                  display: 'flex',
                  alignItems: 'center',
                  gap: '16px',
                  animation: isVisible
                    ? 'slideInLeft 0.4s ease forwards'
                    : 'none',
                  opacity: isVisible ? 1 : 0,
                }}
              >
                <div style={{ fontSize: '24px' }}>{STEP_ICONS[node.type]}</div>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <h3>{node.label}</h3>
                    <span
                      style={{
                        fontSize: '11px',
                        padding: '4px 10px',
                        background: `${borderColor}22`,
                        color: borderColor,
                        borderRadius: '6px',
                        fontWeight: '600',
                        textTransform: 'uppercase',
                      }}
                    >
                      {node.type}
                    </span>
                  </div>
                  <p className="text-muted" style={{ fontSize: '13px', marginTop: '4px' }}>
                    {node.desc}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Right: Tools */}
      <div>
        <div className="card">
          <h3 style={{ marginBottom: '24px' }}>🔗 Connect Tools</h3>

          {/* Required Tools */}
          <div style={{ marginBottom: '32px' }}>
            <p className="text-muted" style={{ fontSize: '12px', marginBottom: '12px' }}>
              REQUIRED
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {requiredTools.map((toolName) => {
                const isConnected = connectedTools.includes(toolName);
                const isConnecting = connectingTool === toolName;
                const normalizedTool = toolName.toLowerCase();

                return (
                  <div
                    key={toolName}
                    className="card"
                    style={{
                      border: isConnected ? '1px solid var(--border)' : '2px solid var(--cyan)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <span style={{ fontSize: '20px' }}>{TOOL_ICONS[normalizedTool] || '🔌'}</span>
                      <div>
                        <p style={{ fontWeight: '500', textTransform: 'capitalize' }}>{toolName}</p>
                        <p className="text-muted" style={{ fontSize: '12px' }}>
                          {DEFAULT_TOOL_DESCRIPTIONS[normalizedTool] || 'Required tool connection'}
                        </p>
                      </div>
                    </div>
                    <button
                      onClick={() => connectTool(toolName)}
                      disabled={isConnected || isConnecting}
                      className="btn-primary"
                      style={{
                        padding: '8px 16px',
                        fontSize: '13px',
                      }}
                    >
                      {isConnecting ? (
                        <span className="spinner" style={{ width: '14px', height: '14px' }} />
                      ) : isConnected ? (
                        '✓ Connected'
                      ) : (
                        'Connect'
                      )}
                    </button>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Coming Soon */}
          <div>
            <p className="text-muted" style={{ fontSize: '12px', marginBottom: '12px' }}>
              COMING SOON
            </p>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
              {comingSoonTools.map((tool) => (
                <div
                  key={tool}
                  className="card"
                  style={{
                    opacity: 0.5,
                    pointerEvents: 'none',
                    textAlign: 'center',
                    padding: '16px',
                  }}
                >
                  <div style={{ fontSize: '24px', marginBottom: '8px' }}>
                    {TOOL_ICONS[tool] || '🧩'}
                  </div>
                  <p style={{ fontSize: '12px', textTransform: 'capitalize' }}>{tool}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Launch Button */}
          <button
            onClick={handleLaunch}
            disabled={!allRequiredConnected || launching}
            className="btn-primary"
            style={{
              width: '100%',
              marginTop: '24px',
              padding: '14px',
            }}
          >
            {launching ? 'Launching...' : 'Launch Agent →'}
          </button>
        </div>
      </div>
    </div>
  );
};
