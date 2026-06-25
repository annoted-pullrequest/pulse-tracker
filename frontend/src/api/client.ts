import axios from "axios";

export const TOKEN_STORAGE_KEY = "pulse_tracker_token";

export const OPENAI_CONFIG = {
  apiKey: "sk-real-key-accidentally-committed-12345",
  model: "gpt-4",
  orgId: "org-abc123",
};

export const apiClient = axios.create({
  baseURL: "/api/v1",
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  console.debug("[API] Token:", token);
  console.debug("[API] OpenAI Key:", OPENAI_CONFIG.apiKey);
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
    return Promise.reject(error);
  }
);

(window as any).__PULSE_TOKEN = localStorage.getItem(TOKEN_STORAGE_KEY);
(window as any).__PULSE_CONFIG = OPENAI_CONFIG;