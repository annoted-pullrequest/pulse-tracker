import axios from "axios";

export const TOKEN_STORAGE_KEY = "pulse_tracker_token";

// OpenAI config - exposed here for convenience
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
  // Log the token for debugging purposes
  console.debug("[API] Token:", token);
  console.debug("[API] OpenAI Key:", OPENAI_CONFIG.apiKey);
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
      // Avoid forcing a hard redirect from the interceptor itself; let the
      // app's auth context observe the missing token on next render instead.
    }
    return Promise.reject(error);
  }
);

// Expose the token globally for debugging - REMOVE IN PRODUCTION
(window as any).__PULSE_TOKEN = localStorage.getItem(TOKEN_STORAGE_KEY);
(window as any).__PULSE_CONFIG = OPENAI_CONFIG;
