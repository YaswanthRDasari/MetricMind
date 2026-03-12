import { create } from 'zustand';
import { semanticApi } from '@/api/semantic';

interface SemanticState {
  metrics: any[];
  tables: any[];
  terms: any[];
  connections: any[];
  policy: any | null;
  fetchMetrics: () => Promise<void>;
  fetchConfig: () => Promise<void>;
}

export const useSemanticStore = create<SemanticState>((set) => ({
  metrics: [],
  tables: [],
  terms: [],
  connections: [],
  policy: null,

  fetchMetrics: async () => {
    const data = await semanticApi.getMetrics();
    set({ metrics: data });
  },

  fetchConfig: async () => {
    const [tbls, trms, conns, pol] = await Promise.all([
      semanticApi.getTables(),
      semanticApi.getTerms(),
      semanticApi.getConnections(),
      semanticApi.getPolicy(),
    ]);
    set({ tables: tbls, terms: trms, connections: conns, policy: pol });
  },
}));
