import React, { useEffect } from 'react';
import { useAgentFlow } from './hooks/useAgentFlow';
import { StepIndicator } from './components/StepIndicator';
import { TaskInput } from './components/TaskInput';
import { RequirementsChat } from './components/RequirementsChat';
import { AgentBuilder } from './components/AgentBuilder';
import { GuardrailsCheck } from './components/GuardrailsCheck';
import { LiveResults } from './components/LiveResults';
import { Dashboard } from './components/Dashboard';

function App() {
  const { currentStep, error, setStep } = useAgentFlow();

  useEffect(() => {
    if (error) {
      console.error('App error:', error);
    }
  }, [error]);

  const renderStep = () => {
    switch (currentStep) {
      case 1:
        return <TaskInput />;
      case 2:
        return <RequirementsChat />;
      case 3:
        return <AgentBuilder />;
      case 4:
        return <GuardrailsCheck />;
      case 5:
        return <LiveResults />;
      case 6:
        return <Dashboard />;
      default:
        return <TaskInput />;
    }
  };

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        width: '100vw',
        background: 'var(--bg)',
        color: 'var(--text)',
      }}
    >
      {/* Top Bar */}
      <div
        style={{
          padding: '20px 40px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          borderBottom: '1px solid var(--border)',
          background: 'var(--surface)',
        }}
      >
        <h1 className="gradient-text" style={{ fontSize: '24px', margin: 0 }}>
          ⚡ AgentForge
        </h1>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <button
            onClick={() => setStep(6)}
            style={{
              padding: '8px 14px',
              borderRadius: '8px',
              border: currentStep === 6 ? '1px solid rgba(124,58,237,0.5)' : '1px solid var(--border)',
              background: currentStep === 6 ? 'rgba(124,58,237,0.2)' : 'var(--card)',
              color: currentStep === 6 ? '#c4b5fd' : 'var(--text-muted)',
              fontSize: '13px',
              fontWeight: 600,
              cursor: 'pointer',
              fontFamily: 'Space Grotesk',
            }}
          >
            Dashboard
          </button>
          {currentStep === 6 && (
            <button
              onClick={() => setStep(1)}
              style={{
                padding: '8px 14px',
                borderRadius: '8px',
                border: '1px solid var(--border)',
                background: 'var(--card)',
                color: 'var(--text-muted)',
                fontSize: '13px',
                fontWeight: 600,
                cursor: 'pointer',
                fontFamily: 'Space Grotesk',
              }}
            >
              Back To Builder
            </button>
          )}
          <StepIndicator />
        </div>
      </div>

      {/* Content */}
      <div
        style={{
          flex: 1,
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column',
          animation: 'fadeIn 0.3s ease',
        }}
      >
        {renderStep()}
      </div>
    </div>
  );
}

export default App;
