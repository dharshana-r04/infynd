import React, { useEffect, useState } from 'react';
import { useAgentFlow } from '../hooks/useAgentFlow';

interface AgentItem {
  id: string;
  name: string;
  description: string;
  status: string;
  trigger_type: string;
  department_scope: string;
  is_active?: boolean;
  latest_run_status?: string | null;
  latest_run_at?: string | null;
}

export const Dashboard: React.FC = () => {
  const { resetAll } = useAgentFlow();
  const [items, setItems] = useState<AgentItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  const loadAgents = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch('http://localhost:8000/agents');
      if (!response.ok) {
        throw new Error(`Failed to load agents (${response.status})`);
      }
      const data = await response.json();
      setItems(Array.isArray(data?.items) ? data.items : []);
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : 'Unable to load dashboard');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAgents();
  }, []);

  const runNow = async (agent: AgentItem) => {
    setBusyId(agent.id);
    try {
      const response = await fetch(`http://localhost:8000/agents/${agent.id}/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ input: agent.description || `Run ${agent.name}` }),
      });
      if (!response.ok) {
        throw new Error(`Run failed (${response.status})`);
      }
      await loadAgents();
    } catch (exc) {
      alert(exc instanceof Error ? exc.message : 'Run failed');
    } finally {
      setBusyId(null);
    }
  };

  const togglePause = async (agent: AgentItem) => {
    setBusyId(agent.id);
    try {
      const endpoint = agent.status === 'paused' || agent.is_active === false ? 'resume' : 'pause';
      const response = await fetch(`http://localhost:8000/agents/${agent.id}/${endpoint}`, {
        method: 'POST',
      });
      if (!response.ok) {
        throw new Error(`${endpoint} failed (${response.status})`);
      }
      await loadAgents();
    } catch (exc) {
      alert(exc instanceof Error ? exc.message : 'Update failed');
    } finally {
      setBusyId(null);
    }
  };

  const removeAgent = async (agent: AgentItem) => {
    const confirmed = window.confirm(`Delete agent \"${agent.name}\"?`);
    if (!confirmed) return;

    setBusyId(agent.id);
    try {
      const response = await fetch(`http://localhost:8000/agents/${agent.id}`, {
        method: 'DELETE',
      });
      if (!response.ok) {
        throw new Error(`Delete failed (${response.status})`);
      }
      await loadAgents();
    } catch (exc) {
      alert(exc instanceof Error ? exc.message : 'Delete failed');
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div style={{ padding: '2rem', height: '100%', overflowY: 'auto' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <div>
          <h2 style={{ margin: 0, fontSize: '1.6rem' }}>Deployed Agents Dashboard</h2>
          <p style={{ margin: '6px 0 0', color: '#64748b' }}>
            Agents saved from Deploy are listed here.
          </p>
        </div>
        <div style={{ display: 'flex', gap: '10px' }}>
          <button
            onClick={() => loadAgents()}
            style={{
              padding: '10px 14px',
              borderRadius: '10px',
              border: '1px solid rgba(255,255,255,0.15)',
              background: 'transparent',
              color: '#cbd5e1',
              cursor: 'pointer',
            }}
          >
            Refresh
          </button>
          <button
            onClick={() => resetAll()}
            style={{
              padding: '10px 16px',
              borderRadius: '10px',
              border: 'none',
              background: 'linear-gradient(135deg, #7c3aed, #06b6d4)',
              color: 'white',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            + New Agent
          </button>
        </div>
      </div>

      {loading && <div style={{ color: '#94a3b8' }}>Loading agents...</div>}
      {error && <div style={{ color: '#ef4444' }}>{error}</div>}

      {!loading && !error && items.length === 0 && (
        <div
          style={{
            padding: '1.2rem',
            border: '1px dashed rgba(255,255,255,0.2)',
            borderRadius: '12px',
            color: '#94a3b8',
          }}
        >
          No deployed agents yet. Click Deploy from Results to add one.
        </div>
      )}

      {!loading && !error && items.length > 0 && (
        <div style={{ display: 'grid', gap: '12px' }}>
          {items.map((agent) => (
            <div
              key={agent.id}
              style={{
                background: '#13131f',
                borderRadius: '12px',
                border: '1px solid rgba(255,255,255,0.08)',
                padding: '14px',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '10px' }}>
                <h3 style={{ margin: 0, fontSize: '1rem' }}>{agent.name}</h3>
                <span
                  style={{
                    fontSize: '12px',
                    padding: '4px 10px',
                    borderRadius: '999px',
                    background: agent.status === 'active' ? 'rgba(16,185,129,0.18)' : 'rgba(245,158,11,0.18)',
                    color: agent.status === 'active' ? '#10b981' : '#f59e0b',
                  }}
                >
                  {agent.status}
                </span>
              </div>
              <p style={{ margin: '8px 0 10px', color: '#94a3b8', fontSize: '14px' }}>
                {agent.description || 'No description provided.'}
              </p>
              <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                <span style={{ fontSize: '12px', color: '#64748b' }}>Trigger: {agent.trigger_type}</span>
                <span style={{ fontSize: '12px', color: '#64748b' }}>Scope: {agent.department_scope}</span>
                <span style={{ fontSize: '12px', color: '#64748b' }}>
                  Last run: {agent.latest_run_status || 'never'}
                  {agent.latest_run_at ? ` at ${new Date(agent.latest_run_at).toLocaleString()}` : ''}
                </span>
                <span style={{ fontSize: '12px', color: '#64748b' }}>ID: {agent.id.slice(0, 8)}...</span>
              </div>

              <div style={{ display: 'flex', gap: '10px', marginTop: '12px', flexWrap: 'wrap' }}>
                <button
                  onClick={() => runNow(agent)}
                  disabled={busyId === agent.id || agent.status === 'paused' || agent.is_active === false}
                  style={{
                    padding: '8px 12px',
                    borderRadius: '8px',
                    border: 'none',
                    background: 'linear-gradient(135deg, #7c3aed, #06b6d4)',
                    color: 'white',
                    cursor: 'pointer',
                    opacity: busyId === agent.id || agent.status === 'paused' || agent.is_active === false ? 0.6 : 1,
                  }}
                >
                  Run Now
                </button>

                <button
                  onClick={() => togglePause(agent)}
                  disabled={busyId === agent.id}
                  style={{
                    padding: '8px 12px',
                    borderRadius: '8px',
                    border: '1px solid rgba(255,255,255,0.15)',
                    background: 'transparent',
                    color: '#cbd5e1',
                    cursor: 'pointer',
                    opacity: busyId === agent.id ? 0.6 : 1,
                  }}
                >
                  {agent.status === 'paused' || agent.is_active === false ? 'Resume' : 'Pause'}
                </button>

                <button
                  onClick={() => removeAgent(agent)}
                  disabled={busyId === agent.id}
                  style={{
                    padding: '8px 12px',
                    borderRadius: '8px',
                    border: '1px solid rgba(239,68,68,0.35)',
                    background: 'rgba(239,68,68,0.12)',
                    color: '#ef4444',
                    cursor: 'pointer',
                    opacity: busyId === agent.id ? 0.6 : 1,
                  }}
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
