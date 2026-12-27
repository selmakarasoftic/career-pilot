const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000").replace(
  /\/$/,
  "",
);

export async function getHealth() {
  const response = await fetch(`${API_BASE_URL}/health`);

  if (!response.ok) {
    throw new Error(`Health check returned HTTP ${response.status}`);
  }

  return response.json();
}

async function parseResponse(response) {
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const error = new Error(
      Array.isArray(body?.detail)
        ? body.detail.map((item) => item.msg).join(". ")
        : body?.detail ?? `Request returned HTTP ${response.status}`,
    );
    error.status = response.status;
    throw error;
  }
  return body;
}

async function authorizedRequest(accessToken, path, options = {}) {
  const headers = {
    ...(options.body === undefined ? {} : { "Content-Type": "application/json" }),
    Authorization: `Bearer ${accessToken}`,
    ...(options.headers ?? {}),
  };
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });
  if (response.status === 204) {
    if (!response.ok) {
      const error = new Error(`Request returned HTTP ${response.status}`);
      error.status = response.status;
      throw error;
    }
    return null;
  }
  return parseResponse(response);
}

export async function register(email, password) {
  const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  return parseResponse(response);
}

export async function login(email, password) {
  const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  return parseResponse(response);
}

export async function getMe(accessToken) {
  const response = await fetch(`${API_BASE_URL}/api/auth/me`, {
    headers: { Authorization: `Bearer ${accessToken}` },
  });
  return parseResponse(response);
}

export async function logout(accessToken) {
  const response = await fetch(`${API_BASE_URL}/api/auth/logout`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}` },
  });
  return parseResponse(response);
}

export function listApplications(accessToken, filters = {}) {
  const params = new URLSearchParams();
  if (filters.companyId != null) params.set("company_id", filters.companyId);
  if (filters.statusCode) params.set("status_code", filters.statusCode);
  const query = params.toString();
  return authorizedRequest(
    accessToken,
    `/api/applications${query ? `?${query}` : ""}`,
  );
}

export function getApplication(accessToken, applicationId) {
  return authorizedRequest(accessToken, `/api/applications/${applicationId}`);
}

export function createApplication(accessToken, payload) {
  return authorizedRequest(accessToken, "/api/applications", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateApplication(accessToken, applicationId, payload) {
  return authorizedRequest(accessToken, `/api/applications/${applicationId}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export function deleteApplication(accessToken, applicationId) {
  return authorizedRequest(accessToken, `/api/applications/${applicationId}`, {
    method: "DELETE",
  });
}

export function listCompanies(accessToken) {
  return authorizedRequest(accessToken, "/api/companies");
}

export function getCompany(accessToken, companyId) {
  return authorizedRequest(accessToken, `/api/companies/${companyId}`);
}

export function createCompany(accessToken, payload) {
  return authorizedRequest(accessToken, "/api/companies", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateCompany(accessToken, companyId, payload) {
  return authorizedRequest(accessToken, `/api/companies/${companyId}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export function deleteCompany(accessToken, companyId) {
  return authorizedRequest(accessToken, `/api/companies/${companyId}`, {
    method: "DELETE",
  });
}

export function listStatuses(accessToken) {
  return authorizedRequest(accessToken, "/api/statuses");
}

export function listInterviews(accessToken) {
  return authorizedRequest(accessToken, "/api/interviews");
}

export function getInterview(accessToken, interviewId) {
  return authorizedRequest(accessToken, `/api/interviews/${interviewId}`);
}

export function createInterview(accessToken, payload) {
  return authorizedRequest(accessToken, "/api/interviews", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateInterview(accessToken, interviewId, payload) {
  return authorizedRequest(accessToken, `/api/interviews/${interviewId}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export function deleteInterview(accessToken, interviewId) {
  return authorizedRequest(accessToken, `/api/interviews/${interviewId}`, {
    method: "DELETE",
  });
}

export function listDeadlines(accessToken) {
  return authorizedRequest(accessToken, "/api/deadlines");
}

export function getDeadline(accessToken, deadlineId) {
  return authorizedRequest(accessToken, `/api/deadlines/${deadlineId}`);
}

export function createDeadline(accessToken, payload) {
  return authorizedRequest(accessToken, "/api/deadlines", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateDeadline(accessToken, deadlineId, payload) {
  return authorizedRequest(accessToken, `/api/deadlines/${deadlineId}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export function deleteDeadline(accessToken, deadlineId) {
  return authorizedRequest(accessToken, `/api/deadlines/${deadlineId}`, {
    method: "DELETE",
  });
}

export function listSkills(accessToken) {
  return authorizedRequest(accessToken, "/api/skills");
}

export function getSkill(accessToken, skillId) {
  return authorizedRequest(accessToken, `/api/skills/${skillId}`);
}

export function createSkill(accessToken, payload) {
  return authorizedRequest(accessToken, "/api/skills", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateSkill(accessToken, skillId, payload) {
  return authorizedRequest(accessToken, `/api/skills/${skillId}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export function deleteSkill(accessToken, skillId) {
  return authorizedRequest(accessToken, `/api/skills/${skillId}`, {
    method: "DELETE",
  });
}

export function listNotes(accessToken) {
  return authorizedRequest(accessToken, "/api/notes");
}

export function askRag(accessToken, question) {
  return authorizedRequest(accessToken, "/api/rag/ask", {
    method: "POST",
    body: JSON.stringify({ question }),
  });
}

export function getNote(accessToken, noteId) {
  return authorizedRequest(accessToken, `/api/notes/${noteId}`);
}

export function createNote(accessToken, payload) {
  return authorizedRequest(accessToken, "/api/notes", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateNote(accessToken, noteId, payload) {
  return authorizedRequest(accessToken, `/api/notes/${noteId}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export function deleteNote(accessToken, noteId) {
  return authorizedRequest(accessToken, `/api/notes/${noteId}`, {
    method: "DELETE",
  });
}

export function listApplicationSkills(accessToken) {
  return authorizedRequest(accessToken, "/api/application-skills");
}

export function createApplicationSkill(accessToken, payload) {
  return authorizedRequest(accessToken, "/api/application-skills", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function deleteApplicationSkill(accessToken, applicationId, skillId) {
  return authorizedRequest(
    accessToken,
    `/api/application-skills/${applicationId}/${skillId}`,
    { method: "DELETE" },
  );
}
