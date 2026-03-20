import { create } from 'zustand';

export interface Requirement {
  question: string;
  answer: string;
}

export interface Candidate {
  name: string;
  email: string;
  score: number;
  verdict: 'ACCEPT' | 'REJECT';
  email_sent: boolean;
  reason?: string;
  email_content?: {
    subject: string;
    body: string;
  };
}

export interface RunConfig {
  hr_email: string;
  criteria: string;
  from_email: string;
  company_name: string;
  days: number;
}

export interface AgentFlowState {
  currentStep: 1 | 2 | 3 | 4 | 5 | 6;
  task: string;
  taskType: string;
  blueprint: any;
  requirements: Requirement[];
  connectedTools: string[];
  runConfig: RunConfig | null;

  results: {
    candidates: Candidate[];
    accepted: number;
    rejected: number;
    emails_sent: number;
    complete: boolean;
  };

  selectedCandidate: Candidate | null;
  isLoading: boolean;
  error: string | null;

  // Actions
  setStep: (step: 1 | 2 | 3 | 4 | 5 | 6) => void;
  setTask: (task: string) => void;
  setTaskType: (taskType: string) => void;
  setBlueprint: (blueprint: any) => void;
  addRequirement: (requirement: Requirement) => void;
  addConnectedTool: (tool: string) => void;
  setRunConfig: (config: RunConfig) => void;
  updateResults: (results: Partial<AgentFlowState['results']>) => void;
  addCandidate: (candidate: Candidate) => void;
  updateCandidate: (index: number, candidate: Partial<Candidate>) => void;
  incrementAccepted: () => void;
  incrementRejected: () => void;
  incrementEmailsSent: () => void;
  setResultsComplete: (complete: boolean) => void;
  setSelectedCandidate: (candidate: Candidate | null) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  reset: () => void;
  resetAll: () => void;
}

const initialState = {
  currentStep: 1 as const,
  task: '',
  taskType: 'generic',
  blueprint: null,
  requirements: [],
  connectedTools: [],
  runConfig: null,
  results: {
    candidates: [],
    accepted: 0,
    rejected: 0,
    emails_sent: 0,
    complete: false,
  },
  selectedCandidate: null,
  isLoading: false,
  error: null,
};

export const useAgentFlow = create<AgentFlowState>((set) => ({
  ...initialState,

  setStep: (step) => set({ currentStep: step }),
  setTask: (task) => set({ task }),
  setTaskType: (taskType) => set({ taskType }),
  setBlueprint: (blueprint) => set({ blueprint }),

  addRequirement: (requirement) =>
    set((state) => ({
      requirements: [...state.requirements, requirement],
    })),

  addConnectedTool: (tool) =>
    set((state) => ({
      connectedTools: state.connectedTools.includes(tool)
        ? state.connectedTools
        : [...state.connectedTools, tool],
    })),

  setRunConfig: (config) => set({ runConfig: config }),

  updateResults: (results) =>
    set((state) => ({
      results: {
        ...state.results,
        ...results,
      },
    })),

  addCandidate: (candidate) =>
    set((state) => ({
      results: {
        ...state.results,
        candidates: [...state.results.candidates, candidate],
      },
    })),

  updateCandidate: (index, updates) =>
    set((state) => ({
      results: {
        ...state.results,
        candidates: state.results.candidates.map((c, i) =>
          i === index ? { ...c, ...updates } : c
        ),
      },
    })),

  incrementAccepted: () =>
    set((state) => ({
      results: {
        ...state.results,
        accepted: state.results.accepted + 1,
      },
    })),

  incrementRejected: () =>
    set((state) => ({
      results: {
        ...state.results,
        rejected: state.results.rejected + 1,
      },
    })),

  incrementEmailsSent: () =>
    set((state) => ({
      results: {
        ...state.results,
        emails_sent: state.results.emails_sent + 1,
      },
    })),

  setResultsComplete: (complete) =>
    set((state) => ({
      results: {
        ...state.results,
        complete,
      },
    })),

  setSelectedCandidate: (candidate) => set({ selectedCandidate: candidate }),
  setLoading: (loading) => set({ isLoading: loading }),
  setError: (error) => set({ error }),

  reset: () => set(initialState),
  resetAll: () =>
    set({
      currentStep: 1,
      task: '',
      taskType: '',
      blueprint: null,
      requirements: [],
      connectedTools: [],
      runConfig: null,
      results: {
        candidates: [],
        accepted: 0,
        rejected: 0,
        emails_sent: 0,
        complete: false,
      },
      selectedCandidate: null,
      isLoading: false,
      error: null,
    }),
}));
