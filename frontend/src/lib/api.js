import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const api = {
  // Generate API key
  generateApiKey: async (email, tier = 'free') => {
    const response = await axios.post(`${API}/v1/keys/generate`, { email, tier });
    return response.data;
  },

  // Calculate single price
  calculatePrice: async (apiKey, data) => {
    const response = await axios.post(
      `${API}/v1/price/calculate`,
      data,
      { headers: { 'X-API-Key': apiKey } }
    );
    return response.data;
  },

  // Calculate batch prices
  calculateBatch: async (apiKey, scenarios) => {
    const response = await axios.post(
      `${API}/v1/price/batch`,
      { scenarios },
      { headers: { 'X-API-Key': apiKey } }
    );
    return response.data;
  },

  // Get analytics
  getAnalytics: async () => {
    const response = await axios.get(`${API}/v1/analytics/summary`);
    return response.data;
  },

  // Get explanation
  getExplanation: async (apiKey, requestId) => {
    const response = await axios.get(
      `${API}/v1/price/explain/${requestId}`,
      { headers: { 'X-API-Key': apiKey } }
    );
    return response.data;
  },
};
