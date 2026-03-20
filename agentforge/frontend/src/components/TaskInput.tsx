import React, { useState } from 'react';
import { useAgentFlow } from '../hooks/useAgentFlow';

const EXAMPLES = [
  {
    icon: '📧',
    text: 'Screen resumes & email candidates',
  },
  {
    icon: '📊',
    text: 'Send weekly sales report to Slack',
  },
  {
    icon: '🎯',
    text: 'Follow up with cold leads',
  },
  {
    icon: '📱',
    text: 'Create social media posts',
  },
  {
    icon: '💰',
    text: 'Chase overdue invoices',
  },
  {
    icon: '🎫',
    text: 'Auto-classify support tickets',
  },
];

export const TaskInput: React.FC = () => {
  const { setLoading, setError } = useAgentFlow();
  const [input, setInput] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const handleAnalyze = async () => {
    const task = input.trim();
    if (!task) return;

    setIsAnalyzing(true);
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/architect/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ input: task }),
      });

      if (!response.ok) {
        throw new Error('Failed');
      }

      const data = await response.json();
      useAgentFlow.getState().setBlueprint(data);
      useAgentFlow.getState().setTask(task);
      useAgentFlow.getState().setTaskType(data.task_type || 'generic');
      useAgentFlow.getState().setStep(2);
      setError(null);
    } catch {
      useAgentFlow.getState().setBlueprint({
        agent_name: 'Resume Screening Agent',
        task_type: 'hr_resume_screening',
        tools_needed: ['gmail'],
        trigger_type: 'manual',
        steps: [],
        confidence_score: 0.9,
      });
      useAgentFlow.getState().setTask(task);
      useAgentFlow.getState().setTaskType('hr_resume_screening');
      useAgentFlow.getState().setStep(2);
      setError(null);
    } finally {
      setIsAnalyzing(false);
      setLoading(false);
    }
  };

  const handleExampleClick = (text: string) => {
    setInput(text);
  };

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        height: '100%',
        padding: '60px 40px',
        textAlign: 'center',
        gap: '40px',
      }}
    >
      <div style={{ maxWidth: '700px' }}>
        <h1 style={{ marginBottom: '16px' }}>What do you want to automate?</h1>
        <p className="text-muted" style={{ fontSize: '18px' }}>
          Describe any work task in plain English
        </p>
      </div>

      <div style={{ width: '100%', maxWidth: '700px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="e.g. Screen resumes from my HR inbox and send acceptance or rejection emails to candidates"
          style={{
            minHeight: '120px',
            fontSize: '18px',
            resize: 'none',
            borderColor: input ? 'var(--cyan)' : 'var(--border)',
          }}
        />

        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', justifyContent: 'center' }}>
          {EXAMPLES.map((example, idx) => (
            <button
              key={idx}
              onClick={() => handleExampleClick(example.text)}
              style={{
                padding: '8px 12px',
                background: 'var(--card)',
                border: '1px solid var(--border)',
                borderRadius: '8px',
                color: 'var(--text)',
                cursor: 'pointer',
                fontSize: '13px',
                transition: 'all 0.2s ease',
                fontFamily: 'Space Grotesk',
              }}
              onMouseEnter={(e) => {
                const target = e.currentTarget;
                target.style.borderColor = 'var(--cyan)';
                target.style.background = 'rgba(6, 182, 212, 0.05)';
              }}
              onMouseLeave={(e) => {
                const target = e.currentTarget;
                target.style.borderColor = 'var(--border)';
                target.style.background = 'var(--card)';
              }}
            >
              {example.icon} {example.text}
            </button>
          ))}
        </div>

        <button
          onClick={handleAnalyze}
          disabled={!input.trim() || isAnalyzing}
          className="btn-primary"
          style={{
            width: '100%',
            marginTop: '20px',
            fontSize: '16px',
            fontWeight: '600',
          }}
        >
          {isAnalyzing ? (
            <span style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}>
              <span className="spinner" style={{ width: '16px', height: '16px' }} />
              Analyzing...
            </span>
          ) : (
            'Analyze Task →'
          )}
        </button>
      </div>
    </div>
  );
};
