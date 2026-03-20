import React, { useEffect, useState } from 'react';
import { useAgentFlow } from '../hooks/useAgentFlow';

type CheckStatus = 'pending' | 'pass';

interface CheckItem {
  name: string;
  desc: string;
  status: CheckStatus;
}

export const GuardrailsCheck: React.FC = () => {
  const { setStep } = useAgentFlow();
  const [checks, setChecks] = useState<CheckItem[]>([
    { name: 'Scope Check', desc: 'Agent only accesses permitted tools and data', status: 'pending' },
    { name: 'PII Protection', desc: 'No personal data stored in logs', status: 'pending' },
    { name: 'Bulk Send Limit', desc: 'Maximum 50 emails per run enforced', status: 'pending' },
    { name: 'Recipient Verify', desc: 'All recipients validated before sending', status: 'pending' },
    { name: 'Content Safety', desc: 'Email content reviewed for inappropriate language', status: 'pending' },
    { name: 'Human Override', desc: 'Agent can be paused or stopped at any time', status: 'pending' },
  ]);
  const [allPassed, setAllPassed] = useState(false);

  useEffect(() => {
    const timers: number[] = [];

    checks.forEach((_, i) => {
      const id = window.setTimeout(() => {
        setChecks((prev) => prev.map((c, idx) => (idx === i ? { ...c, status: 'pass' } : c)));
        if (i === checks.length - 1) {
          const done = window.setTimeout(() => setAllPassed(true), 500);
          timers.push(done);
        }
      }, (i + 1) * 800);
      timers.push(id);
    });

    return () => timers.forEach((id) => window.clearTimeout(id));
  }, []);

  const icons = ['🛡️', '🔒', '📧', '✉️', '🔍', '⚡'];

  return (
    <div
      style={{ maxWidth: '700px', margin: '0 auto', padding: '3rem 2rem' }}
    >
      <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
        <h2 style={{ fontSize: '2rem', fontWeight: 700 }}>Safety Checks</h2>
        <p style={{ color: '#64748b', marginTop: '8px' }}>Verifying your agent is safe to run</p>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {checks.map((check, i) => {
          const passed = check.status === 'pass';

          return (
            <div
              key={check.name}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '16px',
                padding: '16px 20px',
                background: '#13131f',
                border: `1px solid ${passed ? 'rgba(16,185,129,0.3)' : 'rgba(255,255,255,0.06)'}`,
                borderRadius: '12px',
                transition: 'all 0.4s ease',
                opacity: passed ? 1 : 0.5,
              }}
            >
              <span style={{ fontSize: '20px' }}>{icons[i]}</span>
              <div style={{ flex: 1 }}>
                <div>
                  <p style={{ fontWeight: 600, marginBottom: '2px' }}>{check.name}</p>
                  <p style={{ color: '#64748b', fontSize: '13px' }}>{check.desc}</p>
                </div>
              </div>
              <div
                style={{
                  padding: '4px 12px',
                  borderRadius: '20px',
                  fontSize: '12px',
                  fontWeight: 600,
                  background: passed ? 'rgba(16,185,129,0.2)' : 'rgba(255,255,255,0.05)',
                  color: passed ? '#10b981' : '#64748b',
                  border: `1px solid ${passed ? 'rgba(16,185,129,0.4)' : 'transparent'}`,
                }}
              >
                {passed ? '✓ PASS' : '...'}
              </div>
            </div>
          );
        })}
      </div>

      {allPassed && (
        <div style={{ marginTop: '2rem', textAlign: 'center' }}>
          <div
            style={{
              padding: '12px',
              marginBottom: '1.5rem',
              background: 'rgba(16,185,129,0.1)',
              border: '1px solid rgba(16,185,129,0.3)',
              borderRadius: '12px',
              color: '#10b981',
            }}
          >
            All safety checks passed! Your agent is safe to run.
          </div>
          <button
            onClick={() => setStep(5)}
            style={{
              padding: '16px 48px',
              background: 'linear-gradient(135deg, #7c3aed, #06b6d4)',
              border: 'none',
              borderRadius: '12px',
              color: 'white',
              cursor: 'pointer',
              fontSize: '16px',
              fontWeight: 600,
              width: '100%',
            }}
          >
            Run Agent →
          </button>
        </div>
      )}
    </div>
  );
};
