import axios from 'axios';
import { demoAgents, demoProperties, demoSiteSettings, demoTestimonials } from './demoData';

const resolveApiOrigin = () => {
  const configuredRaw = (import.meta.env.VITE_API_ORIGIN || '').trim().replace(/\/+$/, '');
  if (configuredRaw) {
    return /^https?:\/\//i.test(configuredRaw) ? configuredRaw : `https://${configuredRaw}`;
  }
  if (typeof window !== 'undefined') {
    const { hostname, port } = window.location;
    if ((hostname === 'localhost' || hostname === '127.0.0.1') && port.startsWith('517')) {
      return 'http://127.0.0.1:8000';
    }
    if (hostname === 'localhost' || hostname === '127.0.0.1') {
      return '';
    }
    if (hostname.endsWith('.onrender.com')) {
      return hostname.includes('-api.') ? '' : 'https://nelo-real-estates-api.onrender.com';
    }
  }
  return 'http://127.0.0.1:8000';
};

export const API_ORIGIN = resolveApiOrigin();
const API_BASE_URL = `${API_ORIGIN}/api`;
const TOKEN_STORAGE_KEY = 'nelo_auth_token';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = getStoredToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const getStoredToken = () => {
  try {
    return localStorage.getItem(TOKEN_STORAGE_KEY) || '';
  } catch {
    return '';
  }
};

export const setStoredToken = (token) => {
  try {
    if (token) localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } catch {
    // Ignore storage restriction errors
  }
};

export const clearStoredToken = () => {
  try {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
  } catch {
    // Ignore storage restriction errors
  }
};

const isApiUnavailable = (error) =>
  !error?.response || [404, 502, 503, 504].includes(error.response.status);

const isInvalidJsonResponse = (data) =>
  typeof data === 'string' || data === null || data === undefined;

const normalize = (value) => String(value || '').trim().toLowerCase();

const filterDemoProperties = (filters = {}) => {
  const search = normalize(filters.search);
  const maxPrice = Number(filters.max_price);
  const minPrice = Number(filters.min_price);

  return demoProperties.filter((property) => {
    if (filters.is_featured !== undefined && filters.is_featured !== '') {
      const expected = ['true', '1', true, 1].includes(filters.is_featured);
      if (property.is_featured !== expected) return false;
    }

    if (filters.status && property.status !== filters.status) return false;
    if (filters.property_type && property.property_type !== filters.property_type) return false;
    if (filters.city && !normalize(property.city).includes(normalize(filters.city))) return false;
    if (Number.isFinite(maxPrice) && maxPrice > 0 && property.price > maxPrice) return false;
    if (Number.isFinite(minPrice) && minPrice > 0 && property.price < minPrice) return false;

    if (search) {
      const searchable = [
        property.title,
        property.city,
        property.address,
        property.property_type,
        property.description,
        property.status.replace('_', ' '),
      ]
        .map(normalize)
        .join(' ');

      if (!searchable.includes(search)) return false;
    }

    return true;
  });
};

export const getMediaUrl = (value, fallback = '') => {
  const target = value || fallback;
  if (!target) return '';
  if (
    target.startsWith('http://') ||
    target.startsWith('https://') ||
    target.startsWith('data:') ||
    target.startsWith('/images/')
  ) {
    return target;
  }
  return `${API_ORIGIN}${target.startsWith('/') ? '' : '/'}${target}`;
};

export const getProperties = async (filters = {}) => {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') params.append(key, value);
  });
  try {
    const response = await api.get(`/properties/?${params.toString()}`);
    if (isInvalidJsonResponse(response.data)) return filterDemoProperties(filters);
    const items = response.data.results ?? response.data;
    if (!Array.isArray(items)) return filterDemoProperties(filters);
    return response.data;
  } catch (error) {
    if (isApiUnavailable(error)) return filterDemoProperties(filters);
    throw error;
  }
};

export const getPropertyBySlug = async (slug) => {
  try {
    const response = await api.get(`/properties/${slug}/`);
    if (isInvalidJsonResponse(response.data)) {
      const fallback = demoProperties.find((item) => item.slug === slug);
      if (fallback) return fallback;
    }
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
    if (isInvalidJsonResponse(response.data)) return demoAgents;
    const items = response.data.results ?? response.data;
    return Array.isArray(items) ? response.data : demoAgents;
  } catch (error) {
    if (isApiUnavailable(error)) return demoAgents;
    throw error;
  }
};

export const getTestimonials = async () => {
  try {
    const response = await api.get('/testimonials/');
    if (isInvalidJsonResponse(response.data)) return demoTestimonials;
    const items = response.data.results ?? response.data;
    return Array.isArray(items) ? response.data : demoTestimonials;
  } catch (error) {
    if (isApiUnavailable(error)) return demoTestimonials;
    throw error;
  }
};

export const getSiteSettings = async () => {
  try {
    const response = await api.get('/site/');
    if (isInvalidJsonResponse(response.data) || typeof response.data !== 'object') {
      return demoSiteSettings;
    }
    return response.data;
  } catch (error) {
    if (isApiUnavailable(error)) return demoSiteSettings;
    throw error;
  }
};

export const createInquiry = async (data) => {
  const response = await api.post('/inquiries/', data);
  return response.data;
};

const offlineAssistantReply = (message) => {
  const text = normalize(message);
  const offTopic = /(weather|joke|poem|president|prime minister|cricket|football|python|javascript|recipe|capital of|2\s*\+\s*2)/.test(text);
  const realEstateWords = /(property|properties|house|home|villa|apartment|loft|penthouse|cabin|commercial|agent|service|neighborhood|testimonial|contact|book|tour|rent|buy|sell|nelo|chicago|miami|austin|denver|new york|los angeles)/.test(text);

  if (!text || (offTopic && !realEstateWords) || !realEstateWords) {
    return {
      in_scope: false,
      intent: 'OUT_OF_SCOPE',
      reply: demoSiteSettings.assistant_out_of_scope_message,
      properties: [],
      agents: [],
      suggested_prompts: ['Show all properties', 'Properties in Chicago', 'Meet our agents'],
    };
  }

  if (text.includes('agent')) {
    return {
      in_scope: true,
      intent: 'AGENTS_INFO',
      reply: demoAgents.map((a) => `• ${a.name} — ${a.role} (${a.phone} | ${a.email})`).join('\n'),
      properties: [],
      agents: demoAgents,
      suggested_prompts: ['Show all properties', 'Book a property'],
    };
  }

  const matched = filterDemoProperties({ search: text });
  const list = matched.length ? matched : (text.includes('all') || text.includes('show') ? demoProperties : []);
  if (list.length) {
    return {
      in_scope: true,
      intent: 'PROPERTY_SEARCH',
      reply: `I found ${list.length} matching properties. Select Book Property or Schedule Tour below.`,
      properties: list,
      agents: [],
      suggested_prompts: ['Chicago', 'Miami', 'Book a property'],
    };
  }

  return {
    in_scope: true,
    intent: 'NO_PROPERTY_MATCH',
    reply: 'Try searching by city (Chicago, Miami, New York, Austin, Denver, Los Angeles) or say "Show all properties".',
    properties: [],
    agents: [],
    suggested_prompts: ['Show all properties', 'Properties in Chicago', 'Meet our agents'],
  };
};

export const sendAssistantMessage = async (message, selectedPropertyId = null) => {
  try {
    const response = await api.post('/assistant/chat/', {
      message,
      selected_property_id: selectedPropertyId,
    });
    if (isInvalidJsonResponse(response.data) || typeof response.data !== 'object') {
      return offlineAssistantReply(message);
    }
    return response.data;
  } catch (error) {
    if (isApiUnavailable(error)) {
      return offlineAssistantReply(message);
    }
    throw error;
  }
};

export const registerUser = async (payload) => {
  const response = await api.post('/auth/register/', payload);
  if (response.data?.token) setStoredToken(response.data.token);
  return response.data;
};

export const loginUser = async (payload) => {
  const response = await api.post('/auth/login/', payload);
  if (response.data?.token) setStoredToken(response.data.token);
  return response.data;
};

export const logoutUser = async () => {
  try {
    await api.post('/auth/logout/');
  } catch {
    // Ignore logout transport issues
  } finally {
    clearStoredToken();
  }
};

export const fetchMyAccount = async () => {
  const response = await api.get('/auth/me/');
  return response.data;
};

export const updateMyAccount = async (payload) => {
  const response = await api.patch('/auth/me/', payload);
  return response.data;
};

export const updateCustomerInquiryStage = async (inquiryId, stage, stageNote = '') => {
  const response = await api.patch(`/inquiries/${inquiryId}/stage/`, {
    stage,
    stage_note: stageNote,
  });
  return response.data;
};

export const fetchStaffInquiries = async () => {
  const response = await api.get('/staff/inquiries/');
  return response.data;
};

export const updateStaffInquiryStage = async (inquiryId, stage, stageNote = '') => {
  const response = await api.patch(`/staff/inquiries/${inquiryId}/stage/`, {
    stage,
    stage_note: stageNote,
  });
  return response.data;
};

export default api;
