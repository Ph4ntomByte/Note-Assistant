const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

function getToken(): string | null {
  if (typeof window === 'undefined') return null;
  try {
    const stored = localStorage.getItem('auth_user');
    if (!stored) return null;
    return JSON.parse(stored).access_token ?? null;
  } catch {
    return null;
  }
}

function authHeaders(extra: Record<string, string> = {}): Record<string, string> {
  const token = getToken();
  return token
    ? { Authorization: `Bearer ${token}`, ...extra }
    : { ...extra };
}

// ── Notes ────────────────────────────────────────────────────────────────────

export async function uploadNotes(files: File[] | FileList, tags: string[] = []) {
  const formData = new FormData();
  formData.append('tags', JSON.stringify(tags));
  Array.from(files).forEach(f => formData.append('files', f));

  const res = await fetch(`${API_BASE}/notes/upload`, { method: 'POST', headers: authHeaders(), body: formData });
  if (!res.ok) throw new Error('Upload failed');
  return res.json();
}

export async function getAllNotes() {
  const res = await fetch(`${API_BASE}/notes/`, { headers: authHeaders() });
  if (!res.ok) throw new Error('Failed to fetch notes');
  const data = await res.json();
  return data.map((n: any) => ({ ...n, uploadDate: new Date(n.upload_date), tags: n.tags ?? [] }));
}

export async function getNote(id: string) {
  const res = await fetch(`${API_BASE}/notes/${id}`, { headers: authHeaders() });
  if (!res.ok) throw new Error('Failed to fetch note');
  return res.json();
}

export async function deleteNote(id: string) {
  const res = await fetch(`${API_BASE}/notes/${id}`, { method: 'DELETE', headers: authHeaders() });
  if (!res.ok) throw new Error('Failed to delete note');
  return res.json();
}

export async function getConfig() {
  const res = await fetch(`${API_BASE}/config/`, { headers: authHeaders() });
  if (!res.ok) throw new Error('Failed to fetch config');
  return res.json();
}

export async function updateConfig(chunkSize: number, overlap: number) {
  const res = await fetch(`${API_BASE}/config/`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ chunk_size: chunkSize, overlap }),
  });
  if (!res.ok) throw new Error('Failed to update config');
  return res.json();
}

export async function reprocessAllNotes() {
  const res = await fetch(`${API_BASE}/notes/reprocess-all`, {
    method: 'POST',
    headers: authHeaders()
  });
  if (!res.ok) throw new Error('Failed to reprocess notes');
  return res.json();
}

export async function reprocessNote(id: string) {
  const res = await fetch(`${API_BASE}/notes/${id}/reprocess`, {
    method: 'POST',
    headers: authHeaders()
  });
  if (!res.ok) throw new Error('Failed to reprocess note');
  return res.json();
}

export async function updateNoteTitle(id: string, title: string) {
  const res = await fetch(`${API_BASE}/notes/${id}/title`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ title }),
  });
  if (!res.ok) throw new Error('Failed to update title');
  return res.json();
}

export async function updateNoteTags(id: string, tags: string[]) {
  const res = await fetch(`${API_BASE}/notes/${id}/tags`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ tags }),
  });
  if (!res.ok) throw new Error('Failed to update tags');
  return res.json();
}

// ── Search ───────────────────────────────────────────────────────────────────

export async function searchNotes(query: string, tags: string[] = []) {
  const params = new URLSearchParams();
  tags.forEach(t => params.append('tags', t));
  const qs = params.toString() ? `?${params}` : '';
  const res = await fetch(`${API_BASE}/notes/search/keyword/${encodeURIComponent(query)}${qs}`, { headers: authHeaders() });
  if (!res.ok) throw new Error('Search failed');
  return res.json();
}

export async function semanticSearch(query: string, k = 5, tags: string[] = []) {
  const params = new URLSearchParams({ k: String(k) });
  tags.forEach(t => params.append('tags', t));
  const res = await fetch(`${API_BASE}/notes/search/semantic/${encodeURIComponent(query)}?${params}`, { headers: authHeaders() });
  if (!res.ok) throw new Error('Semantic search failed');
  return res.json();
}

// ── Q&A ──────────────────────────────────────────────────────────────────────

export async function askQuestion(question: string, k = 5) {
  const res = await fetch(`${API_BASE}/qa/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ question, k }),
  });
  if (!res.ok) throw new Error('Failed to get answer');
  return res.json();
}

export async function summarizeNote(noteId: string) {
  const res = await fetch(`${API_BASE}/qa/summarize/${noteId}`, { headers: authHeaders() });
  if (!res.ok) throw new Error('Failed to summarize note');
  return res.json();
}

export async function summarizeMultipleNotes(noteIds: string[]) {
  const res = await fetch(`${API_BASE}/qa/summarize-multiple`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ note_ids: noteIds }),
  });
  if (!res.ok) throw new Error('Failed to summarize notes');
  return res.json();
}

export async function registerUser(username: string, email: string, password: string) {
  const res = await fetch(`${API_BASE}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, email, password }),
  });
  if (!res.ok) { const e = await res.json(); throw new Error(e.detail ?? 'Registration failed'); }
  return res.json();
}

export async function loginUser(username: string, password: string) {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  });
  if (!res.ok) { const e = await res.json(); throw new Error(e.detail ?? 'Login failed'); }
  return res.json();
}