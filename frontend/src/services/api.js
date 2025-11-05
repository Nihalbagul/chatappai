import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const conversationAPI = {
  listConversations: (params = {}) => {
    return api.get('/conversations/', { params });
  },

  getConversation: (id) => {
    return api.get(`/conversations/${id}/`);
  },

  sendMessage: (data) => {
    return api.post('/messages/', data);
  },

  endConversation: (conversationId) => {
    return api.post('/conversations/end/', { conversation_id: conversationId });
  },

  queryConversations: (data) => {
    return api.post('/query/', data);
  },
};

export default api;
