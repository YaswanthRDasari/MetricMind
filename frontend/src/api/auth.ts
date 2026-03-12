import { apiClient } from './client';

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface UserResponse {
  id: number;
  username: string;
  email?: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export const authApi = {
  login: async (username: string, password: string): Promise<TokenResponse> => {
    const response = await apiClient.post('/auth/login', { username, password });
    return response.data;
  },
  
  me: async (): Promise<UserResponse> => {
    const response = await apiClient.get('/auth/me');
    return response.data;
  },

  listUsers: async (): Promise<UserResponse[]> => {
    const response = await apiClient.get('/users/');
    return response.data;
  },
};
