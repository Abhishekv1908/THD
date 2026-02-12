/**
 * API Service for communicating with the backend
 */

import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.detail || error.message || 'An error occurred';
    console.error('API Error:', message);
    return Promise.reject(new Error(message));
  }
);

/**
 * Chat API
 */
export const chatAPI = {
  /**
   * Send a query to the backend
   */
  async sendQuery(query, options = {}) {
    try {
      const response = await api.post('/api/chat/query', {
        query,
        session_id: options.sessionId || null,
        top_k: options.topK || 5,
        include_images: options.includeImages !== false,
        stream: false,
      });
      return response;
    } catch (error) {
      throw error;
    }
  },

  /**
   * Send a streaming query
   */
  async sendStreamingQuery(query, options = {}, onChunk) {
    try {
      const response = await fetch(`${API_URL}/api/chat/query/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query,
          session_id: options.sessionId || null,
          top_k: options.topK || 5,
          include_images: options.includeImages !== false,
          stream: true,
        }),
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = JSON.parse(line.slice(6));
            onChunk(data);
          }
        }
      }
    } catch (error) {
      throw error;
    }
  },

  /**
   * Connect to WebSocket
   */
  connectWebSocket(onMessage, onError) {
    const ws = new WebSocket(`${WS_URL}/api/chat/ws`);

    ws.onopen = () => {
      console.log('WebSocket connected');
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      onMessage(data);
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      if (onError) onError(error);
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
    };

    return ws;
  },

  /**
   * Send message via WebSocket
   */
  sendWebSocketMessage(ws, query, options = {}) {
    const message = {
      query,
      session_id: options.sessionId || null,
      top_k: options.topK || 5,
      include_images: options.includeImages !== false,
    };
    ws.send(JSON.stringify(message));
  },
};

/**
 * Health API
 */
export const healthAPI = {
  /**
   * Check API health
   */
  async checkHealth() {
    try {
      const response = await api.get('/api/health/');
      return response;
    } catch (error) {
      throw error;
    }
  },

  /**
   * Get detailed status
   */
  async getStatus() {
    try {
      const response = await api.get('/api/health/status');
      return response;
    } catch (error) {
      throw error;
    }
  },
};

/**
 * Utility functions
 */
export const utils = {
  /**
   * Format timestamp
   */
  formatTimestamp(timestamp) {
    return new Date(timestamp).toLocaleString();
  },

  /**
   * Generate session ID
   */
  generateSessionId() {
    return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  },

  /**
   * Format file size
   */
  formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  },
};

export default api;