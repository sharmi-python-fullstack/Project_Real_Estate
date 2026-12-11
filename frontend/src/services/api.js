import axios from 'axios';

export const API_ORIGIN = import.meta.env.VITE_API_ORIGIN || 'http://127.0.0.1:8000';
const API_BASE_URL = `${API_ORIGIN}/api`;

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const getMediaUrl = (value) => {
  if (!value || value.startsWith('http://') || value.startsWith('https://')) {
    return value;
  }
  return `${API_ORIGIN}${value}`;
};

export const getProperties = async (filters = {}) => {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') params.append(key, value);
  });
  const response = await api.get(`/properties/?${params.toString()}`);
  return response.data;
};

export const getPropertyBySlug = async (slug) => {
  const response = await api.get(`/properties/${slug}/`);
  return response.data;
};

export const getAgents = async () => {
  const response = await api.get('/agents/');
  return response.data;
};

export const getTestimonials = async () => {
  const response = await api.get('/testimonials/');
  return response.data;
};

export const getSiteSettings = async () => {
  const response = await api.get('/site/');
  return response.data;
};

export const createInquiry = async (data) => {
  const response = await api.post('/inquiries/', data);
  return response.data;
};

export default api;
