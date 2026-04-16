const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, options);

  if (!response.ok) {
    let message = 'Request failed';

    try {
      const errorBody = await response.json();
      message = errorBody.detail || errorBody.message || message;
    } catch {
      const text = await response.text();
      if (text) {
        message = text;
      }
    }

    throw new Error(message);
  }

  return response.json();
}

export function buildQuery(filters) {
  const params = new URLSearchParams();

  Object.entries(filters).forEach(([key, value]) => {
    if (value) {
      params.set(key, value);
    }
  });

  const query = params.toString();
  return query ? `?${query}` : '';
}

export const api = {
  getMeta: () => request('/meta'),
  getKpis: (filters) => request(`/kpis${buildQuery(filters)}`),
  getTopCategories: (filters) => request(`/analytics/top${buildQuery(filters)}`),
  getTrends: (filters) => request(`/analytics/trends${buildQuery(filters)}`),
  getRegions: (filters) => request(`/analytics/regions${buildQuery(filters)}`),
  getData: (filters) => request(`/data${buildQuery(filters)}`),
  getRealtimeCrypto: () => request('/realtime/crypto'),
};

