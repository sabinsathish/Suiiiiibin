const API_BASE = 'http://localhost:8000';

function getToken() {
  return localStorage.getItem('token');
}

function authHeaders() {
  const token = getToken();
  return {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
}

async function apiRequest(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { ...authHeaders(), ...options.headers },
  });
  if (res.status === 401) {
    localStorage.removeItem('token');
    window.location.href = 'index.html';
    throw new Error('Unauthorized');
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Request failed');
  }
  return res.json();
}

const api = {
  login: (phone, password) =>
    apiRequest('/login', { method: 'POST', body: JSON.stringify({ phone, password }) }),
  getCallLogs: () => apiRequest('/call-logs'),
  getAshaWorkers: () => apiRequest('/asha-workers'),
  getActiveCalls: () => apiRequest('/active-calls'),
  getAnalytics: () => apiRequest('/analytics'),
  toggleAvailability: (worker_id, is_available) =>
    apiRequest('/toggle-availability', {
      method: 'POST',
      body: JSON.stringify({ worker_id, is_available }),
    }),
  simulateCall: (caller_phone, village, language) =>
    apiRequest('/simulate-call', {
      method: 'POST',
      body: JSON.stringify({ caller_phone, village, language }),
    }),
  health: () => fetch(`${API_BASE}/health`).then((r) => r.json()),
};
