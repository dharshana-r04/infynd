import React, { useEffect, useRef, useState } from 'react';
import { useAgentFlow } from '../hooks/useAgentFlow';

interface Message {
  role: 'agent' | 'user';
  text: string;
}

export const RequirementsChat: React.FC = () => {
  const { task, blueprint, addRequirement, setStep } = useAgentFlow();
  const [messages, setMessages] = useState<Message[]>([]);
  const [currentInput, setCurrentInput] = useState('');
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(-1);
  const [questions, setQuestions] = useState<string[]>([]);
  const [allAnswered, setAllAnswered] = useState(false);
  const [answers, setAnswers] = useState<Array<{ question: string; answer: string }>>([]);
  const bottomRef = useRef<HTMLDivElement>(null);
  const initRef = useRef(false);
  const timersRef = useRef<number[]>([]);

  const defaultQuestions = (_currentTask: string) => {
    return [
      'What account or channel should this agent use?',
      'What rule, criteria, or threshold should it apply?',
      'Where should the output be sent?',
      'What is your company or team name?',
    ];
  };

  useEffect(() => {
    if (initRef.current) return;
    initRef.current = true;

    const initialize = async () => {
      let resolvedQuestions = defaultQuestions(task);

      try {
        const response = await fetch('http://localhost:8000/api/architect/clarify', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            task,
            task_type: useAgentFlow.getState().taskType,
            blueprint,
          }),
        });

        if (response.ok) {
          const data = await response.json();
          if (Array.isArray(data?.questions) && data.questions.length > 0) {
            resolvedQuestions = data.questions.slice(0, 4);
          }
        }
      } catch {
        // Fallback questions already set.
      }

      setQuestions(resolvedQuestions);

      const welcomeTimer = window.setTimeout(() => {
        setMessages([
          {
            role: 'agent',
            text: 'I understood your task! Before I build the agent, I need a few details to make it work for your team.',
          },
        ]);

        const firstQuestionTimer = window.setTimeout(() => {
          setMessages((prev) => [...prev, { role: 'agent', text: resolvedQuestions[0] }]);
          setCurrentQuestionIndex(0);
        }, 1000);
        timersRef.current.push(firstQuestionTimer);
      }, 500);

      timersRef.current.push(welcomeTimer);
    };

    initialize();

    return () => {
      timersRef.current.forEach((id) => window.clearTimeout(id));
      timersRef.current = [];
    };
  }, [task, blueprint]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = () => {
    if (!currentInput.trim()) return;
    if (currentQuestionIndex < 0 || currentQuestionIndex >= questions.length) return;

    const answer = currentInput.trim();
    setCurrentInput('');

    setMessages((prev) => [...prev, { role: 'user', text: answer }]);

    const qa = { question: questions[currentQuestionIndex], answer };
    setAnswers((prev) => [...prev, qa]);
    addRequirement(qa);

    const nextIndex = currentQuestionIndex + 1;
    if (nextIndex < questions.length) {
      const nextTimer = window.setTimeout(() => {
        setMessages((prev) => [...prev, { role: 'agent', text: questions[nextIndex] }]);
        setCurrentQuestionIndex(nextIndex);
      }, 700);
      timersRef.current.push(nextTimer);
      return;
    }

    const doneTimer = window.setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        {
          role: 'agent',
          text: 'Perfect! I have everything I need. Building your agent now...',
        },
      ]);
      setAllAnswered(true);
    }, 700);
    timersRef.current.push(doneTimer);
  };

  return (
    <div
      style={{ display: 'flex', height: 'calc(100vh - 80px)' }}
    >
      <div style={{ width: '35%', padding: '2rem', borderRight: '1px solid rgba(255,255,255,0.08)' }}>
        <h3>Task Summary</h3>
        <div style={{ background: '#13131f', borderRadius: '12px', padding: '1rem', marginTop: '1rem' }}>
          <p style={{ color: '#a78bfa' }}>{task}</p>
        </div>
        <div style={{ marginTop: '1.5rem' }}>
          <p style={{ color: '#64748b', fontSize: '12px', textTransform: 'uppercase' }}>Detected Tools</p>
          <p style={{ color: '#06b6d4', marginTop: '4px' }}>Gmail, LLM Classifier</p>
        </div>
        <div style={{ marginTop: '1rem' }}>
          <p style={{ color: '#64748b', fontSize: '12px', textTransform: 'uppercase' }}>Trigger Type</p>
          <p style={{ color: '#06b6d4', marginTop: '4px' }}>Manual + Scheduled</p>
        </div>
      </div>

      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '1.5rem' }}>
        <h3 style={{ marginBottom: '1rem' }}>Agent Questions</h3>

        <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {messages.map((msg, i) => (
            <div
              key={i}
              style={{
                display: 'flex',
                justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                alignItems: 'flex-start',
                gap: '8px',
              }}
            >
              {msg.role === 'agent' && (
                <div
                  style={{
                    width: '32px',
                    height: '32px',
                    borderRadius: '50%',
                    background: 'linear-gradient(135deg, #7c3aed, #06b6d4)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0,
                    fontSize: '14px',
                  }}
                >
                  ⚡
                </div>
              )}
              <div
                style={{
                  maxWidth: '70%',
                  padding: '10px 14px',
                  borderRadius: msg.role === 'user' ? '18px 18px 4px 18px' : '18px 18px 18px 4px',
                  background: msg.role === 'user' ? 'linear-gradient(135deg, #7c3aed, #06b6d4)' : '#13131f',
                  border: msg.role === 'agent' ? '1px solid rgba(255,255,255,0.08)' : 'none',
                  color: '#f1f5f9',
                  fontSize: '14px',
                  lineHeight: '1.5',
                }}
              >
                {msg.text}
              </div>
              {msg.role === 'user' && (
                <div
                  style={{
                    width: '32px',
                    height: '32px',
                    borderRadius: '50%',
                    background: '#1e1e2e',
                    border: '1px solid rgba(255,255,255,0.1)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0,
                    fontSize: '14px',
                  }}
                >
                  👤
                </div>
              )}
            </div>
          ))}
          <div ref={bottomRef} />
        </div>

        {!allAnswered ? (
          <div style={{ display: 'flex', gap: '8px', marginTop: '1rem' }}>
            <input
              value={currentInput}
              onChange={(e) => setCurrentInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              placeholder="Type your answer..."
              style={{
                flex: 1,
                padding: '12px 16px',
                background: '#13131f',
                border: '1px solid rgba(255,255,255,0.1)',
                borderRadius: '12px',
                color: '#f1f5f9',
                fontSize: '14px',
                outline: 'none',
              }}
              autoFocus
            />
            <button
              onClick={handleSend}
              style={{
                padding: '12px 20px',
                background: 'linear-gradient(135deg, #7c3aed, #06b6d4)',
                border: 'none',
                borderRadius: '12px',
                color: 'white',
                cursor: 'pointer',
                fontSize: '14px',
              }}
            >
              Send
            </button>
          </div>
        ) : (
          <button
            onClick={() => setStep(3)}
            style={{
              marginTop: '1rem',
              padding: '16px',
              background: 'linear-gradient(135deg, #7c3aed, #06b6d4)',
              border: 'none',
              borderRadius: '12px',
              color: 'white',
              cursor: 'pointer',
              fontSize: '16px',
              fontWeight: '600',
              width: '100%',
            }}
          >
            Build My Agent →
          </button>
        )}
      </div>
    </div>
  );
};
