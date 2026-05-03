const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const text = await response.text();
  const data = text ? JSON.parse(text) : {};
  if (!response.ok) {
    const message = data.error || `Request failed: ${response.status}`;
    const details = data.details ? `\n${JSON.stringify(data.details, null, 2)}` : "";
    throw new Error(message + details);
  }
  return data;
}

export const api = {
  config: () => request("/api/config/status"),
  course: () => request("/api/course"),
  lesson: (lessonId) => request(`/api/lessons/${lessonId}`),
  patchLesson: (lessonId, markdown) => request(`/api/lessons/${lessonId}`, { method: "PATCH", body: JSON.stringify({ markdown }) }),
  setProgress: (lessonId, completed) =>
    request(`/api/lessons/${lessonId}/progress`, { method: "PATCH", body: JSON.stringify({ completed }) }),
  runCode: (lesson_id, code) => request("/api/code-runs", { method: "POST", body: JSON.stringify({ lesson_id, code }) }),
};
