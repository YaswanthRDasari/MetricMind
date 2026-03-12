import { apiClient } from './client';

export interface ChatRequest {
  question: string;
  connection_id?: number | null;
  run_id?: number | null;
}

export interface ChartData {
  type: string;
  title?: string;
  labels: string[];
  datasets: { label: string; data: number[] }[];
}

export interface EvidenceItem {
  label: string;
  sql?: string;
  value?: any;
  rows?: Record<string, any>[];
}

export interface ChatResponse {
  run_id: number;
  status: string;
  summary?: string;
  sql?: string;
  chart_data?: ChartData;
  evidence?: EvidenceItem[];
  clarification_needed: boolean;
  clarification_question?: string;
  error?: string;
}

export const chatApi = {
  askQuestion: async (payload: ChatRequest): Promise<ChatResponse> => {
    const response = await apiClient.post('/chat/', payload);
    return response.data;
  },
};
