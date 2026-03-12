import { apiClient } from './client';

export const semanticApi = {
  // Connections
  getConnections: async () => (await apiClient.get('/connections/')).data,
  createConnection: async (data: any) => (await apiClient.post('/connections/', data)).data,
  
  // Tables
  getTables: async () => (await apiClient.get('/tables/')).data,
  createTable: async (data: any) => (await apiClient.post('/tables/', data)).data,
  
  // Metrics
  getMetrics: async () => (await apiClient.get('/metrics/')).data,
  createMetric: async (data: any) => (await apiClient.post('/metrics/', data)).data,
  updateMetric: async (id: number, data: any) => (await apiClient.put(`/metrics/${id}`, data)).data,
  deleteMetric: async (id: number) => (await apiClient.delete(`/metrics/${id}`)).data,
  testMetricSql: async (id: number, connection_id: number) => 
    (await apiClient.post(`/metrics/${id}/test-sql`, { connection_id, limit: 10 })).data,

  // Terms
  getTerms: async () => (await apiClient.get('/terms/')).data,

  // Policy
  getPolicy: async () => (await apiClient.get('/policies/')).data,
  updatePolicy: async (data: any) => (await apiClient.put('/policies/', data)).data,
};
