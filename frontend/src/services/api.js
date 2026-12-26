import axios from 'axios';
import { demoAgents, demoProperties, demoTestimonials } from './demoData';

export const API_ORIGIN = import.meta.env.VITE_API_ORIGIN || 'http://127.0.0.1:8000';
const API_BASE_URL = `${API_ORIGIN}/api`;

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

const isApiUnavailable = (error) => !error?.response || [502, 503, 504].includes(error.response.status);

const normalize = (value) => String(value || '').trim().toLowerCase();

const filterDemoProperties = (filters = {}) => {
  const search = normalize(filters.search);
  const maxPrice = Number(filters.max_price);

  return demoProperties.filter((property) => {
    if (filters.is_featured !== undefined && filters.is_featured !== '') {
      const expected = ['true', '1', true, 1].includes(filters.is_featured);
      if (property.is_featured !== expected) return false;
    }

    if (filters.status && property.status !== filters.status) return false;
    if (filters.property_type && property.property_type !== filters.property_type) return false;
    if (filters.city && !normalize(property.city).includes(normalize(filters.city))) return false;
    if (Number.isFinite(maxPrice) && maxPrice > 0 && property.price > maxPrice) return false;

    if (search) {
      const searchable = [
        property.title,
        property.city,
        property.address,
        property.property_type,
        property.status.replace('_', ' '),
      ].map(normalize).join(' ');

      if (!searchable.includes(search)) return false;
    }

    return true;
  });
};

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
  try {
    const response = await api.get(`/properties/?${params.toString()}`);
    return response.data;
  } catch (error) {
    if (isApiUnavailable(error)) return filterDemoProperties(filters);
    throw error;
  }
};

export const getPropertyBySlug = async (slug) => {
  try {
    const response = await api.get(`/properties/${slug}/`);
    return response.data;
  } catch (error) {
    const property = demoProperties.find((item) => item.slug === slug);
    if (isApiUnavailable(error) && property) return property;
    throw error;
  }
};

export const getAgents = async () => {
  try {
    const response = await api.get('/agents/');
    return response.data;
  } catch (error) {
    if (isApiUnavailable(error)) return demoAgents;
    throw error;
  }
};

export const getTestimonials = async () => {
  try {
    const response = await api.get('/testimonials/');
    return response.data;
  } catch (error) {
    if (isApiUnavailable(error)) return demoTestimonials;
    throw error;
  }
};

export const getSiteSettings = async () => {
  try {
    const response = await api.get('/site/');
    return response.data;
  } catch (error) {
    if (isApiUnavailable(error)) return {};
    throw error;
  }
};

export const createInquiry = async (data) => {
  const response = await api.post('/inquiries/', data);
  return response.data;
};

export default api;
