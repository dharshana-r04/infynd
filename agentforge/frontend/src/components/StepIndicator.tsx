import React from 'react';
import { useAgentFlow } from '../hooks/useAgentFlow';

interface StepIndicatorProps {
  onStepClick?: (step: 1 | 2 | 3 | 4 | 5 | 6) => void;
}

export const StepIndicator: React.FC<StepIndicatorProps> = ({ onStepClick }) => {
  const { currentStep } = useAgentFlow();

  const steps = [
    { label: 'Task', number: 1 },
    { label: 'Setup', number: 2 },
    { label: 'Build', number: 3 },
    { label: 'Safety', number: 4 },
    { label: 'Results', number: 5 },
    { label: 'Dashboard', number: 6 },
  ] as const;

  return (
    <div
      style={{
        display: 'flex',
        gap: '12px',
        alignItems: 'center',
      }}
    >
      {steps.map((step) => (
        <button
          key={step.number}
          onClick={() => onStepClick?.(step.number)}
          style={{
            padding: '8px 16px',
            borderRadius: '8px',
            border: 'none',
            backgroundColor:
              currentStep === step.number
                ? 'var(--gradient)'
                : 'var(--card)',
            color:
              currentStep === step.number ? 'white' : 'var(--text-muted)',
            fontSize: '13px',
            fontWeight: '600',
            cursor: 'pointer',
            transition: 'all 0.2s ease',
            fontFamily: 'Space Grotesk',
          }}
        >
          [{step.number} {step.label}]
        </button>
      ))}
    </div>
  );
};
