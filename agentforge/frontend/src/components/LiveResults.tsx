import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useAgentFlow } from '../hooks/useAgentFlow';

interface LogItem {
  icon: string;
  message: string;
  time: string;
}

interface CandidateRow {
  name: string;
  email: string;
  score: number | null;
  verdict: string;
  emailSent: boolean;
}

interface EmailRecord {
  subject: string;
  body: string;
  to: string;
  from: string;
}

interface StreamEvent {
  type: string;
  message?: string;
  count?: number;
  candidate?: string;
  name?: string;
  email?: string;
  to?: string;
  score?: number;
  verdict?: string;
  reason?: string;
  subject?: string;
  body?: string;
  summary?: {
    total?: number;
    accepted?: number;
    rejected?: number;
    emails_sent?: number;
  };
}

interface RunConfigLike {
  [key: string]: any;
}

const delay = (ms: number) => new Promise((r) => setTimeout(r, ms));

export const LiveResults: React.FC = () => {
  const { runConfig, taskType, requirements, setSelectedCandidate, selectedCandidate, resetAll, setStep } = useAgentFlow();
  const [logs, setLogs] = useState<LogItem[]>([]);
  const [candidates, setCandidates] = useState<CandidateRow[]>([]);
  const [stats, setStats] = useState({ scanned: 0, accepted: 0, rejected: 0, sent: 0 });
  const [complete, setComplete] = useState(false);
  const [emailData, setEmailData] = useState<Record<string, EmailRecord>>({});
  const [backendError, setBackendError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  const config: RunConfigLike = useMemo(
    () =>
      runConfig || {
        hr_email: 'hr@company.com',
        criteria: 'Python, 3 years experience, CS degree',
        from_email: 'hr@company.com',
        company_name: 'TechCorp',
        days: 7,
      },
    [runConfig]
  );

  const getAnswer = (index: number): string => {
    if (!requirements || !Array.isArray(requirements)) return '';
    return requirements[index]?.answer || '';
  };

  const addLog = (icon: string, message: string) => {
    const time = new Date().toLocaleTimeString();
    setLogs((prev) => [...prev, { icon, message, time }]);
  };

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  const getTableHeaders = (currentTaskType: string) => {
    if (currentTaskType === 'hr_resume_screening')
      return ['Candidate', 'Score', 'Verdict', 'Email', 'Preview'];
    if (currentTaskType === 'sales_followup')
      return ['Lead', 'Company', 'Status', 'Email Sent', 'Preview'];
    if (currentTaskType === 'slack_report')
      return ['Report', 'Channel', 'Status', 'Posted', 'Preview'];
    if (currentTaskType === 'invoice_chase')
      return ['Client', 'Amount', 'Days Overdue', 'Reminder Sent', 'Preview'];
    if (currentTaskType === 'social_media')
      return ['Post Title', 'Platform', 'Status', 'Scheduled', 'Preview'];
    if (currentTaskType === 'support_tickets')
      return ['Ticket', 'Category', 'Priority', 'Reply Sent', 'Preview'];
    return ['Item', 'Detail', 'Status', 'Action Taken', 'Preview'];
  };

  const getStatLabels = (currentTaskType: string) => {
    if (currentTaskType === 'hr_resume_screening')
      return ['Scanned', 'Accepted', 'Rejected', 'Emails Sent'];
    if (currentTaskType === 'sales_followup')
      return ['Leads Found', 'Emails Sent', 'Skipped', 'Total Actions'];
    if (currentTaskType === 'slack_report')
      return ['Reports', 'Posted', 'Failed', 'Channels'];
    if (currentTaskType === 'invoice_chase')
      return ['Invoices', 'Reminders Sent', 'Critical', 'Total Value'];
    if (currentTaskType === 'social_media')
      return ['Posts Created', 'Scheduled', 'Platforms', 'Hashtags'];
    if (currentTaskType === 'support_tickets')
      return ['Tickets', 'Replied', 'Escalated', 'Resolved'];
    return ['Scanned', 'Accepted', 'Rejected', 'Emails Sent'];
  };

  const handleSSEEvent = (event: StreamEvent) => {
    if (event.type === 'complete') {
      addLog('🎉', 'All done! Agent run complete.');
      setComplete(true);
      if (event.summary) {
        setStats((s) => ({
          ...s,
          scanned: event.summary?.total ?? s.scanned,
          accepted: event.summary?.accepted ?? s.accepted,
          rejected: event.summary?.rejected ?? s.rejected,
          sent: event.summary?.emails_sent ?? s.sent,
        }));
      }
    }
  };

  const runHRSimulation = async () => {
    const mockCandidates = [
      {
        name: 'Sarah Johnson',
        email: 'sarah.johnson@gmail.com',
        score: 9,
        verdict: 'ACCEPT',
      },
      {
        name: 'Michael Chen',
        email: 'michael.chen@outlook.com',
        score: 3,
        verdict: 'REJECT',
      },
      {
        name: 'Priya Sharma',
        email: 'priya.sharma@gmail.com',
        score: 8,
        verdict: 'ACCEPT',
      },
      {
        name: 'James Wilson',
        email: 'james.wilson@yahoo.com',
        score: 2,
        verdict: 'REJECT',
      },
      {
        name: 'Emily Rodriguez',
        email: 'emily.rodriguez@gmail.com',
        score: 5,
        verdict: 'REJECT',
      },
    ];

    await delay(500);
    addLog('🔍', `Scanning ${config.hr_email || getAnswer(0)} for last ${config.days || 7} days...`);
    await delay(1500);
    addLog('📬', `Found ${mockCandidates.length} resumes from candidates`);
    setStats((s) => ({ ...s, scanned: mockCandidates.length }));

    for (let i = 0; i < mockCandidates.length; i++) {
      const c = mockCandidates[i];
      await delay(1200);
      addLog(
        '🧠',
        `Screening ${c.name} (${i + 1}/${mockCandidates.length}) against: ${config.criteria || getAnswer(1)}`
      );

      await delay(1500);
      const isAccept = c.verdict === 'ACCEPT';
      addLog(isAccept ? '✅' : '❌', `${c.name} - Score: ${c.score}/10 - ${c.verdict}`);

      setCandidates((prev) => [
        ...prev,
        {
          name: c.name,
          email: c.email,
          score: c.score,
          verdict: c.verdict,
          emailSent: false,
        },
      ]);

      setStats((s) => ({
        ...s,
        accepted: isAccept ? s.accepted + 1 : s.accepted,
        rejected: !isAccept ? s.rejected + 1 : s.rejected,
      }));

      await delay(1000);
      addLog('✍️', `Drafting ${isAccept ? 'acceptance' : 'rejection'} email for ${c.name}...`);
      await delay(1200);

      const subject = isAccept
        ? `Your application at ${config.company_name || getAnswer(3)} - Great News!`
        : `Your application at ${config.company_name || getAnswer(3)}`;
      const body = isAccept
        ? `Dear ${c.name},\n\nCongratulations! We are pleased to inform you that you have been selected for the next round.\n\nBest regards,\n${config.company_name || getAnswer(3)} HR Team`
        : `Dear ${c.name},\n\nThank you for your interest. We appreciate you applying and encourage you to apply again in the future.\n\nBest regards,\n${config.company_name || getAnswer(3)} HR Team`;

      addLog('📤', `Email sent to ${c.email}`);

      setEmailData((prev) => ({
        ...prev,
        [c.name]: {
          subject,
          body,
          to: c.email,
          from: config.from_email || getAnswer(2),
        },
      }));

      setCandidates((prev) => prev.map((x) => (x.name === c.name ? { ...x, emailSent: true } : x)));
      setStats((s) => ({ ...s, sent: s.sent + 1 }));
    }

    await delay(1000);
    addLog('🎉', 'All done! Agent run complete.');
    setComplete(true);
  };

  const runSalesFollowupSimulation = async () => {
    addLog('🔍', `Scanning ${config.email || getAnswer(0)} for leads...`);
    await delay(1500);
    addLog('📬', `Found 4 leads with no reply in ${config.days_no_reply || getAnswer(1)} days`);
    await delay(1200);

    const leads = [
      { name: 'Raj Kumar', email: 'raj.kumar@techfirm.com', company: 'TechFirm Inc', days: 5 },
      { name: 'Lisa Wang', email: 'lisa.wang@startup.io', company: 'StartupIO', days: 7 },
      { name: 'David Patel', email: 'david.patel@enterprise.com', company: 'Enterprise Co', days: 4 },
      { name: 'Sofia Martinez', email: 'sofia@agency.com', company: 'Creative Agency', days: 6 },
    ];

    for (let i = 0; i < leads.length; i++) {
      const lead = leads[i];
      await delay(1000);
      addLog('🧠', `Processing lead: ${lead.name} from ${lead.company} (${lead.days} days no reply)`);
      await delay(1200);
      addLog('✍️', `Drafting follow-up email for ${lead.name}...`);
      await delay(1000);

      const subject = `Following up on our conversation - ${config.product || getAnswer(2)}`;
      const body = `Hi ${lead.name.split(' ')[0]},\n\nI wanted to follow up on my previous email regarding ${config.product || getAnswer(2)}.\n\nI understand you are busy, but I would love to show you how ${config.company_name || getAnswer(3)} can help ${lead.company} achieve better results.\n\nWould you have 15 minutes this week for a quick call?\n\nBest regards,\n${config.company_name || getAnswer(3)} Sales Team`;

      setEmailData((prev) => ({
        ...prev,
        [lead.name]: { subject, body, to: lead.email, from: getAnswer(0) },
      }));

      addLog('📤', `Follow-up sent to ${lead.email}`);
      setCandidates((prev) => [
        ...prev,
        {
          name: lead.name,
          email: lead.company,
          score: null,
          verdict: 'SENT',
          emailSent: true,
        },
      ]);
      setStats((s) => ({ ...s, scanned: i + 1, accepted: i + 1, sent: s.sent + 1 }));
    }

    await delay(1000);
    addLog('🎉', 'All follow-up emails sent!');
    setComplete(true);
  };

  const runSlackReportSimulation = async () => {
    const channel = config.slack_channel || getAnswer(0);
    const dataSource = config.data_source || getAnswer(1);

    addLog('📊', `Fetching data from ${dataSource}...`);
    await delay(1500);
    addLog('🧠', 'Analyzing metrics and calculating KPIs...');
    await delay(2000);
    addLog('✍️', 'Generating weekly summary report...');
    await delay(1500);

    const report = {
      total_sales: '$124,500',
      deals_closed: 8,
      leads_generated: 47,
      top_performer: 'Sarah K.',
      growth: '+12% vs last week',
    };

    addLog('📋', `Report generated: ${report.deals_closed} deals, ${report.total_sales} revenue`);
    await delay(1000);
    addLog('🛡️', 'Safety check: No sensitive data in report...');
    await delay(800);
    addLog('💬', `Posting to Slack ${channel}...`);
    await delay(1200);

    const slackMsg = `*Weekly Sales Report*\n💰 Revenue: ${report.total_sales}\n🤝 Deals Closed: ${report.deals_closed}\n🎯 Leads Generated: ${report.leads_generated}\n⭐ Top Performer: ${report.top_performer}\n📈 Growth: ${report.growth}`;

    setEmailData((prev) => ({
      ...prev,
      'Weekly Report': {
        subject: `Slack Message → ${channel}`,
        body: slackMsg,
        to: channel,
        from: 'AgentForge Bot',
      },
    }));

    setCandidates([
      {
        name: 'Weekly Sales Report',
        email: channel,
        score: null,
        verdict: 'POSTED',
        emailSent: true,
      },
    ]);
    setStats({ scanned: 1, accepted: 1, rejected: 0, sent: 1 });

    await delay(800);
    addLog('🎉', `Report posted to ${channel} successfully!`);
    setComplete(true);
  };

  const runInvoiceSimulation = async () => {
    const inbox = config.email || getAnswer(0);

    addLog('🔍', `Scanning ${inbox} for overdue invoices...`);
    await delay(1500);

    const invoices = [
      { client: 'Acme Corp', email: 'billing@acme.com', amount: '$4,500', days: 18, invoice: 'INV-089' },
      { client: 'GlobalTech', email: 'ap@globaltech.com', amount: '$12,000', days: 22, invoice: 'INV-091' },
      { client: 'StartupXYZ', email: 'finance@startup.xyz', amount: '$2,200', days: 15, invoice: 'INV-094' },
    ];

    addLog('📬', `Found ${invoices.length} overdue invoices`);
    await delay(1000);

    for (let i = 0; i < invoices.length; i++) {
      const inv = invoices[i];
      await delay(1200);
      addLog('🧠', `Processing ${inv.invoice} - ${inv.client} - ${inv.amount} - ${inv.days} days overdue`);
      await delay(1000);
      addLog('✍️', `Drafting reminder for ${inv.client}...`);
      await delay(1200);

      const subject = `Payment Reminder: ${inv.invoice} - ${inv.amount} Overdue`;
      const body = `Dear ${inv.client} Finance Team,\n\nThis is a friendly reminder that invoice ${inv.invoice} for ${inv.amount} is now ${inv.days} days past due.\n\nPlease arrange payment at your earliest convenience.\n\nThank you,\n${config.company_name || getAnswer(3)} Finance Team`;

      setEmailData((prev) => ({
        ...prev,
        [inv.client]: { subject, body, to: inv.email, from: getAnswer(2) },
      }));
      addLog('📤', `Reminder sent to ${inv.email}`);
      setCandidates((prev) => [
        ...prev,
        {
          name: inv.client,
          email: inv.email,
          score: null,
          verdict: `${inv.days}d overdue`,
          emailSent: true,
        },
      ]);
      setStats((s) => ({ ...s, scanned: i + 1, accepted: i + 1, sent: s.sent + 1 }));
    }

    await delay(800);
    addLog('🎉', 'All payment reminders sent!');
    setComplete(true);
  };

  const runSocialMediaSimulation = async () => {
    const platform = config.platform || getAnswer(0);
    const brand = config.brand || getAnswer(1);

    addLog('🧠', `Loading brand context for ${brand}...`);
    await delay(1200);
    addLog('✍️', `Generating ${platform} post ideas...`);
    await delay(2000);

    const posts = [
      {
        title: 'Product Highlight',
        caption: `Discover how ${brand} is changing the game! Our latest features help teams save 10+ hours per week. 🚀 #Innovation #Productivity`,
        hashtags: '#tech #startup #productivity',
      },
      {
        title: 'Customer Story',
        caption: `"${brand} helped us close 30% more deals!" - Real results from real customers. Join 500+ teams already winning! 💪`,
        hashtags: '#success #growth #business',
      },
      {
        title: 'Tip of the Week',
        caption: `Pro tip: Automate your follow-ups and never miss a lead. Here is how ${brand} makes it effortless 👇 #SalesTips`,
        hashtags: '#tips #sales #automation',
      },
    ];

    for (let i = 0; i < posts.length; i++) {
      const post = posts[i];
      await delay(1500);
      addLog('📱', `Created post ${i + 1}: "${post.title}"`);
      await delay(800);
      addLog('🛡️', 'Content safety check passed...');
      await delay(800);
      addLog('📤', `Scheduled on ${platform}`);

      setEmailData((prev) => ({
        ...prev,
        [post.title]: {
          subject: `${platform} Post: ${post.title}`,
          body: post.caption + '\n\n' + post.hashtags,
          to: platform,
          from: brand,
        },
      }));
      setCandidates((prev) => [
        ...prev,
        {
          name: post.title,
          email: platform,
          score: null,
          verdict: 'SCHEDULED',
          emailSent: true,
        },
      ]);
      setStats((s) => ({ ...s, scanned: i + 1, accepted: i + 1, sent: s.sent + 1 }));
    }

    await delay(800);
    addLog('🎉', `${posts.length} posts scheduled on ${platform}!`);
    setComplete(true);
  };

  const runSupportSimulation = async () => {
    const inbox = config.email || getAnswer(0);

    addLog('🔍', `Fetching new support tickets from ${inbox}...`);
    await delay(1500);

    const tickets = [
      {
        id: 'TKT-001',
        from: 'user1@example.com',
        issue: 'Cannot login to account',
        category: 'Authentication',
        priority: 'High',
      },
      {
        id: 'TKT-002',
        from: 'user2@company.com',
        issue: 'Payment failed on checkout',
        category: 'Billing',
        priority: 'Critical',
      },
      {
        id: 'TKT-003',
        from: 'user3@startup.io',
        issue: 'Feature request: Dark mode',
        category: 'Feature Request',
        priority: 'Low',
      },
      {
        id: 'TKT-004',
        from: 'user4@enterprise.com',
        issue: 'Data export not working',
        category: 'Bug',
        priority: 'High',
      },
    ];

    addLog('📬', `Found ${tickets.length} new support tickets`);

    for (let i = 0; i < tickets.length; i++) {
      const t = tickets[i];
      await delay(1000);
      addLog('🧠', `Classifying: "${t.issue}" → ${t.category} [${t.priority}]`);
      await delay(1200);
      addLog('✍️', `Drafting response for ${t.id}...`);
      await delay(1000);

      const body = `Dear Customer,\n\nThank you for contacting support. We have received your ticket regarding "${t.issue}" and classified it as ${t.category} with ${t.priority} priority.\n\nOur team will respond within ${t.priority === 'Critical' ? '2 hours' : t.priority === 'High' ? '4 hours' : '24 hours'}.\n\nTicket ID: ${t.id}\n\nBest regards,\nSupport Team`;

      setEmailData((prev) => ({
        ...prev,
        [t.id]: { subject: `Re: ${t.issue} [${t.id}]`, body, to: t.from, from: inbox },
      }));
      addLog('📤', `Reply sent to ${t.from}`);
      if (t.priority === 'Critical') addLog('🚨', `ESCALATED: ${t.id} sent to ${getAnswer(2)}`);

      setCandidates((prev) => [
        ...prev,
        {
          name: `${t.id}: ${t.issue.substring(0, 30)}...`,
          email: t.from,
          score: null,
          verdict: t.category,
          emailSent: true,
        },
      ]);
      setStats((s) => ({ ...s, scanned: i + 1, accepted: i + 1, sent: s.sent + 1 }));
    }

    await delay(800);
    addLog('🎉', 'All tickets processed and replied!');
    setComplete(true);
  };

  const runSimulation = async () => {
    const currentTaskType = useAgentFlow.getState().taskType || 'hr_resume_screening';

    if (currentTaskType === 'sales_followup') {
      await runSalesFollowupSimulation();
    } else if (currentTaskType === 'slack_report') {
      await runSlackReportSimulation();
    } else if (currentTaskType === 'invoice_chase') {
      await runInvoiceSimulation();
    } else if (currentTaskType === 'social_media') {
      await runSocialMediaSimulation();
    } else if (currentTaskType === 'support_tickets') {
      await runSupportSimulation();
    } else {
      await runHRSimulation();
    }
  };

  const runBackend = async () => {
    const endpoint =
      taskType === 'hr_resume_screening'
        ? '/api/hr-agent/run'
        : taskType === 'sales_followup'
        ? '/api/sales-agent/run'
        : taskType === 'slack_report'
        ? '/api/slack-agent/run'
        : '/api/hr-agent/run';

    const response = await fetch(`http://localhost:8000${endpoint}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
      signal: AbortSignal.timeout(5000),
    });

    if (!response.ok || !response.body) {
      throw new Error(`Backend failed (${response.status}) on ${endpoint}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (!line.startsWith('data:')) continue;
        try {
          const data = JSON.parse(line.replace('data:', '').trim()) as StreamEvent;
          handleSSEEvent(data);
        } catch {
          // Ignore malformed stream lines.
        }
      }
    }
  };

  useEffect(() => {
    let cancelled = false;

    const start = async () => {
      try {
        await runBackend();
      } catch (exc) {
        if (!cancelled) {
          const message = exc instanceof Error ? exc.message : 'Backend run failed';
          setBackendError(message);
          addLog('❌', message);
        }
      }
    };

    setLogs([]);
    setCandidates([]);
    setStats({ scanned: 0, accepted: 0, rejected: 0, sent: 0 });
    setComplete(false);
    setEmailData({});
    setBackendError(null);

    start();

    return () => {
      cancelled = true;
    };
  }, [taskType]);

  const scoreColor = (score: number | null) => {
    if (score === null) return '#a78bfa';
    if (score >= 7) return '#10b981';
    if (score >= 5) return '#f59e0b';
    return '#ef4444';
  };

  const currentTaskType = taskType || 'hr_resume_screening';
  const headers = getTableHeaders(currentTaskType);
  const statLabels = getStatLabels(currentTaskType);

  return (
    <div style={{ display: 'flex', height: 'calc(100vh - 80px)', gap: '0' }}>
      <div
        style={{
          width: '45%',
          padding: '1.5rem',
          borderRight: '1px solid rgba(255,255,255,0.08)',
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        <h3 style={{ marginBottom: '1rem' }}>Live Activity</h3>
        <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {logs.map((log, i) => (
            <div
              key={`${log.time}-${i}`}
              style={{
                display: 'flex',
                gap: '10px',
                alignItems: 'flex-start',
                padding: '8px 12px',
                background: '#13131f',
                borderRadius: '8px',
                fontSize: '13px',
                animation: 'slideInBottom 0.3s ease',
              }}
            >
              <span>{log.icon}</span>
              <span style={{ color: '#64748b', flexShrink: 0 }}>{log.time}</span>
              <span style={{ color: '#f1f5f9' }}>{log.message}</span>
            </div>
          ))}
          <div ref={bottomRef} />
        </div>
      </div>

      <div style={{ flex: 1, padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem', overflowY: 'auto' }}>
        {backendError && (
          <div
            style={{
              padding: '12px 14px',
              borderRadius: '10px',
              border: '1px solid rgba(239,68,68,0.35)',
              background: 'rgba(239,68,68,0.12)',
              color: '#fca5a5',
              fontSize: '13px',
            }}
          >
            {backendError}
          </div>
        )}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: '12px' }}>
          {[
            { label: statLabels[0], value: stats.scanned, color: '#06b6d4' },
            { label: statLabels[1], value: stats.accepted, color: '#10b981' },
            { label: statLabels[2], value: stats.rejected, color: '#ef4444' },
            { label: statLabels[3], value: stats.sent, color: '#a78bfa' },
          ].map((stat) => (
            <div
              key={stat.label}
              style={{
                padding: '16px',
                background: '#13131f',
                borderRadius: '12px',
                textAlign: 'center',
                border: `1px solid ${stat.color}30`,
              }}
            >
              <div style={{ fontSize: '28px', fontWeight: 700, color: stat.color }}>{stat.value}</div>
              <div style={{ fontSize: '12px', color: '#64748b', marginTop: '4px' }}>{stat.label}</div>
            </div>
          ))}
        </div>

        <div style={{ background: '#13131f', borderRadius: '12px', overflow: 'hidden' }}>
          <div style={{ padding: '12px 16px', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
            <h4 style={{ margin: 0 }}>Results</h4>
          </div>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ background: 'rgba(255,255,255,0.02)' }}>
                {headers.map((h) => (
                  <th
                    key={h}
                    style={{
                      padding: '10px 16px',
                      textAlign: 'left',
                      fontSize: '12px',
                      color: '#64748b',
                      fontWeight: 600,
                    }}
                  >
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {candidates.map((c, i) => (
                <tr key={`${c.email}-${i}`} style={{ borderTop: '1px solid rgba(255,255,255,0.04)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 500 }}>{c.name}</td>
                  <td style={{ padding: '12px 16px' }}>
                    <span
                      style={{
                        color: scoreColor(c.score),
                        fontWeight: 600,
                        display: c.score !== null ? 'inline' : 'none',
                      }}
                    >
                      {c.score !== null ? `${c.score}/10` : c.verdict}
                    </span>
                    {c.score === null && <span style={{ color: '#64748b' }}>{c.verdict}</span>}
                  </td>
                  <td style={{ padding: '12px 16px' }}>
                    <span
                      style={{
                        padding: '3px 10px',
                        borderRadius: '20px',
                        fontSize: '12px',
                        fontWeight: 600,
                        background:
                          c.verdict === 'ACCEPT'
                            ? 'rgba(16,185,129,0.15)'
                            : c.verdict === 'SENT' || c.verdict === 'POSTED' || c.verdict === 'SCHEDULED'
                            ? 'rgba(6,182,212,0.15)'
                            : 'rgba(239,68,68,0.15)',
                        color:
                          c.verdict === 'ACCEPT'
                            ? '#10b981'
                            : c.verdict === 'SENT' || c.verdict === 'POSTED' || c.verdict === 'SCHEDULED'
                            ? '#06b6d4'
                            : '#ef4444',
                      }}
                    >
                      {c.verdict === 'ACCEPT' ? '✓ ACCEPT' : c.verdict === 'REJECT' ? '✗ REJECT' : c.verdict}
                    </span>
                  </td>
                  <td style={{ padding: '12px 16px' }}>
                    {c.emailSent ? (
                      <span style={{ color: '#10b981', fontSize: '13px' }}>✓ Sent</span>
                    ) : (
                      <span style={{ color: '#64748b', fontSize: '13px' }}>Pending...</span>
                    )}
                  </td>
                  <td style={{ padding: '12px 16px' }}>
                    {emailData[c.name] && (
                      <button
                        onClick={() => setSelectedCandidate({ ...c, ...emailData[c.name] } as any)}
                        style={{
                          padding: '4px 12px',
                          fontSize: '12px',
                          background: 'rgba(124,58,237,0.2)',
                          border: '1px solid rgba(124,58,237,0.4)',
                          borderRadius: '6px',
                          color: '#a78bfa',
                          cursor: 'pointer',
                        }}
                      >
                        View
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {candidates.length === 0 && (
            <div style={{ padding: '2rem', textAlign: 'center', color: '#64748b' }}>Processing...</div>
          )}
        </div>

        {complete && (
          <div
            style={{
              padding: '2rem',
              background: 'linear-gradient(135deg, rgba(124,58,237,0.15), rgba(6,182,212,0.15))',
              border: '1px solid rgba(124,58,237,0.3)',
              borderRadius: '16px',
              textAlign: 'center',
            }}
          >
            <div
              style={{
                width: '64px',
                height: '64px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, #7c3aed, #06b6d4)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                margin: '0 auto 1rem',
                fontSize: '28px',
              }}
            >
              ✓
            </div>

            <h3
              style={{
                fontSize: '1.4rem',
                fontWeight: '700',
                marginBottom: '8px',
                background: 'linear-gradient(135deg, #a78bfa, #06b6d4)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
              }}
            >
              Agent Run Complete!
            </h3>

            <p style={{ color: '#64748b', marginBottom: '1.5rem', fontSize: '14px' }}>
              {stats.sent} emails sent · {stats.accepted} accepted · {stats.rejected} rejected
            </p>

            <div
              style={{
                display: 'flex',
                justifyContent: 'center',
                gap: '2rem',
                marginBottom: '2rem',
                padding: '1rem',
                background: 'rgba(0,0,0,0.2)',
                borderRadius: '12px',
              }}
            >
              <div>
                <div style={{ fontSize: '24px', fontWeight: '700', color: '#10b981' }}>{stats.accepted}</div>
                <div style={{ fontSize: '12px', color: '#64748b' }}>Accepted</div>
              </div>
              <div>
                <div style={{ fontSize: '24px', fontWeight: '700', color: '#ef4444' }}>{stats.rejected}</div>
                <div style={{ fontSize: '12px', color: '#64748b' }}>Rejected</div>
              </div>
              <div>
                <div style={{ fontSize: '24px', fontWeight: '700', color: '#a78bfa' }}>{stats.sent}</div>
                <div style={{ fontSize: '12px', color: '#64748b' }}>Emails Sent</div>
              </div>
            </div>

            <div style={{ display: 'flex', gap: '12px', justifyContent: 'center', flexWrap: 'wrap' }}>
              <button
                onClick={() => {
                  resetAll();
                }}
                style={{
                  padding: '12px 24px',
                  background: 'transparent',
                  border: '1px solid rgba(255,255,255,0.15)',
                  borderRadius: '10px',
                  color: '#94a3b8',
                  cursor: 'pointer',
                  fontSize: '14px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                }}
              >
                🏠 Home
              </button>

              <button
                onClick={() => {
                  resetAll();
                }}
                style={{
                  padding: '12px 24px',
                  background: 'rgba(124,58,237,0.2)',
                  border: '1px solid rgba(124,58,237,0.4)',
                  borderRadius: '10px',
                  color: '#a78bfa',
                  cursor: 'pointer',
                  fontSize: '14px',
                  fontWeight: '600',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                }}
              >
                ➕ Build Another Agent
              </button>

              <button
                onClick={async () => {
                  try {
                    const store = useAgentFlow.getState();
                    const response = await fetch('http://localhost:8000/agents', {
                      method: 'POST',
                      headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify({
                        name: store.blueprint?.agent_name || 'My Agent',
                        description: store.task || 'Deployed from AgentForge results',
                        status: 'active',
                        trigger_type: 'manual',
                        trigger_config: store.runConfig || {},
                        department_scope: store.taskType || 'general',
                      }),
                    });
                    if (!response.ok) {
                      throw new Error(`Deploy failed (${response.status})`);
                    }
                    setStep(6);
                  } catch {
                    alert('Deploy failed. Please try again.');
                  }
                }}
                style={{
                  padding: '12px 28px',
                  background: 'linear-gradient(135deg, #7c3aed, #06b6d4)',
                  border: 'none',
                  borderRadius: '10px',
                  color: 'white',
                  cursor: 'pointer',
                  fontSize: '14px',
                  fontWeight: '700',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  boxShadow: '0 4px 20px rgba(124,58,237,0.4)',
                }}
              >
                🚀 Deploy Agent
              </button>
            </div>

            <p style={{ marginTop: '1.5rem', fontSize: '12px', color: '#475569' }}>
              Deployed agents run automatically and save all results to your database.
            </p>
          </div>
        )}
      </div>

      {selectedCandidate && (
        <div
          onClick={() => setSelectedCandidate(null)}
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(0,0,0,0.8)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 1000,
          }}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            style={{
              background: '#13131f',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: '16px',
              padding: '2rem',
              width: '560px',
              maxHeight: '80vh',
              overflowY: 'auto',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
              <h3 style={{ margin: 0 }}>{(selectedCandidate as any).name}</h3>
              <button
                onClick={() => setSelectedCandidate(null)}
                style={{ background: 'transparent', border: 'none', color: '#64748b', cursor: 'pointer', fontSize: '20px' }}
              >
                ✕
              </button>
            </div>

            <div style={{ background: '#080810', borderRadius: '8px', padding: '1rem', marginBottom: '1rem' }}>
              <p style={{ color: '#64748b', fontSize: '12px' }}>FROM</p>
              <p style={{ fontSize: '14px' }}>{(selectedCandidate as any).from}</p>
              <p style={{ color: '#64748b', fontSize: '12px', marginTop: '8px' }}>TO</p>
              <p style={{ fontSize: '14px' }}>{(selectedCandidate as any).to}</p>
              <p style={{ color: '#64748b', fontSize: '12px', marginTop: '8px' }}>SUBJECT</p>
              <p style={{ fontSize: '14px', fontWeight: 600 }}>{(selectedCandidate as any).subject}</p>
            </div>

            <div
              style={{
                background: '#080810',
                borderRadius: '8px',
                padding: '1.5rem',
                fontSize: '14px',
                lineHeight: '1.8',
                color: '#e2e8f0',
                whiteSpace: 'pre-wrap',
              }}
            >
              {(selectedCandidate as any).body}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
