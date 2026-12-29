import axios from 'axios';

const baseURL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/';
const api = axios.create({ baseURL });

export function logout() {
  localStorage.removeItem('access');
  localStorage.removeItem('refresh');
  window.dispatchEvent(new Event('logout'));
}

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access');
  if (token && !config.url.startsWith('token/')) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// When the access token expires, get a new one once and repeat the request
let refreshing = null;
api.interceptors.response.use(undefined, async (error) => {
  const { config, response } = error;
  if (response?.status !== 401 || config.retried || config.url.startsWith('token/')) throw error;
  config.retried = true;
  try {
    refreshing ??= axios
      .post(`${baseURL}token/refresh/`, { refresh: localStorage.getItem('refresh') })
      .finally(() => { refreshing = null; });
    const { data } = await refreshing;
    localStorage.setItem('access', data.access);
  } catch {
    logout();
    throw error;
  }
  return api(config);
});

export function errorText(error) {
  const data = error.response?.data;
  if (!data) return 'Cannot reach the server. Is the backend running?';
  if (typeof data === 'string') return `Server error (${error.response.status}).`;
  return Object.entries(data)
    .map(([key, value]) => {
      const text = [value].flat().map((v) => (typeof v === 'string' ? v : JSON.stringify(v))).join(' ');
      return ['error', 'detail', 'non_field_errors'].includes(key) ? text : `${key}: ${text}`;
    })
    .join(' | ');
}

export default api;
