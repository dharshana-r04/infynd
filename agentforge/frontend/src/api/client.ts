import axios from 'axios';

const BASE = 'http://localhost:8000';

export interface AnalyzeTaskResponse {
  task_type: string;
  blueprint?: Record<string, any>;
}

export interface ClarifyResponse {
  questions: string[];
}

export interface AgentConfig {
  name: string;
  description: string;
  tools: string[];
  workflow: Record<string, any>;
}

export interface CandidateResult {
  name: string;
  email: string;
  score: number;
  verdict: 'ACCEPT' | 'REJECT';
  email_sent: boolean;
  email_content?: {
    subject: string;
    body: string;
  };
}

export const api = {
  analyzeTask: (input: string) =>
    axios.post<AnalyzeTaskResponse>(`${BASE}/api/architect/generate`, { input }),

  getClarifyQuestions: (task: string, blueprint?: Record<string, any>) =>
    axios.post<ClarifyResponse>(`${BASE}/api/architect/clarify`, { task, blueprint }),

  connectTool: (tool: string, agent_id: string) =>
    axios.post(`${BASE}/mcp/connect`, { tool, agent_id }),

  saveAgent: (config: AgentConfig) =>
    axios.post(`${BASE}/agents`, config),

  runHRAgent: (params: Record<string, string>) => {
    const queryString = new URLSearchParams(params).toString();
    return new EventSource(`${BASE}/api/hr-agent/run?${queryString}`);
  },

  runHRAgentStream: async (params: Record<string, string>) => {
    const response = await fetch(
      `${BASE}/api/hr-agent/run?${new URLSearchParams(params).toString()}`,
      { method: 'GET' }
    );
    return response;
  },
};
