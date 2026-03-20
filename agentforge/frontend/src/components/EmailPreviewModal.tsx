import React from 'react';
import { Candidate } from '../hooks/useAgentFlow';

interface EmailPreviewModalProps {
  candidate: Candidate;
  onClose: () => void;
}

export const EmailPreviewModal: React.FC<EmailPreviewModalProps> = ({
  candidate,
  onClose,
}) => {
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div>
            <h2>{candidate.name}</h2>
            <span className={candidate.verdict === 'ACCEPT' ? 'badge badge-success' : 'badge badge-error'}>
              {candidate.verdict === 'ACCEPT' ? '✅ ACCEPTED' : '❌ REJECTED'}
            </span>
            <span style={{ marginLeft: '12px' }} className="badge badge-primary">
              {candidate.score}/10
            </span>
          </div>
          <button className="modal-close" onClick={onClose}>
            ×
          </button>
        </div>

        <div className="modal-body">
          <div className="divider" />

          <h3 style={{ marginBottom: '16px', color: 'var(--cyan)' }}>📧 Email Sent</h3>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginBottom: '16px' }}>
            <div>
              <p className="text-muted" style={{ fontSize: '12px', marginBottom: '4px' }}>
                FROM
              </p>
              <p style={{ fontSize: '14px', fontWeight: '500' }}>hr@company.com</p>
            </div>

            <div>
              <p className="text-muted" style={{ fontSize: '12px', marginBottom: '4px' }}>
                TO
              </p>
              <p style={{ fontSize: '14px', fontWeight: '500' }}>{candidate.email}</p>
            </div>

            <div>
              <p className="text-muted" style={{ fontSize: '12px', marginBottom: '4px' }}>
                SUBJECT
              </p>
              <p style={{ fontSize: '14px', fontWeight: '500' }}>
                {candidate.email_content?.subject || 'Your Application Status'}
              </p>
            </div>
          </div>

          <div className="divider" />

          <h3 style={{ marginBottom: '16px' }}>Email Body</h3>

          <div
            style={{
              padding: '16px',
              background: 'var(--surface)',
              borderRadius: '8px',
              border: '1px solid var(--border)',
              fontSize: '14px',
              lineHeight: '1.8',
              whiteSpace: 'pre-wrap',
              wordWrap: 'break-word',
              color: 'var(--text)',
            }}
          >
            {candidate.email_content?.body || 'Email content not available'}
          </div>
        </div>
      </div>
    </div>
  );
};
