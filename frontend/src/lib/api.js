const API_BASE = 'http://localhost:8000';

export async function createWorkflow(data) {
  const res = await fetch(`${API_BASE}/api/workflows`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  return res.json();
}

export async function getWorkflows() {
  const res = await fetch(`${API_BASE}/api/workflows`);
  return res.json();
}

export async function getWorkflow(id) {
  const res = await fetch(`${API_BASE}/api/workflows/${id}`);
  return res.json();
}

export async function approveWorkflow(id) {
  const res = await fetch(`${API_BASE}/api/workflows/${id}/approve`, { method: 'POST' });
  return res.json();
}

export async function rejectWorkflow(id, feedback = '') {
  const res = await fetch(`${API_BASE}/api/workflows/${id}/reject`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ feedback })
  });
  return res.json();
}

export async function getDefaults() {
  const res = await fetch(`${API_BASE}/api/config/defaults`);
  return res.json();
}

export function streamWorkflow(id, onEvent) {
  const eventSource = new EventSource(`${API_BASE}/api/workflows/${id}/stream`);
  eventSource.onmessage = (event) => {
    const data = JSON.parse(event.data);
    onEvent(data);
  };
  eventSource.onerror = () => {
    eventSource.close();
  };
  return eventSource;
}
