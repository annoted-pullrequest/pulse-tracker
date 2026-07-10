import axios from "axios";

export const TOKEN_STORAGE_KEY = "pulse_tracker_token";

export const apiClient = axios.create({
  baseURL: "/api/v1",
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY);
  if (token) {
    console.debug("[API] Request token:", token);
  }
  return config;
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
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
