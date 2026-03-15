import { Note } from './types';

const API_BASE_URL = 'http://localhost:8000/api';

export async function uploadNotes(files: FileList, tags: string[] = []): Promise<Note[]> {
  const formData = new FormData();
  for (let i = 0; i < files.length; i++) {
    formData.append('files', files[i]);
  }
  if (tags.length > 0) {
    formData.append('tags', JSON.stringify(tags));
  }

  const response = await fetch(`${API_BASE_URL}/notes/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Failed to upload: ${error}`);
  }

  return response.json();
}

export async function getAllNotes(): Promise<Note[]> {
  const response = await fetch(`${API_BASE_URL}/notes/`);
  if (!response.ok) throw new Error('Failed to fetch notes');
  return response.json();
}

export async function getNote(id: string): Promise<{ id: string; title: string; content: string; html_content: string | null; file_type: string }> {
  const response = await fetch(`${API_BASE_URL}/notes/${id}`);
  if (!response.ok) throw new Error('Failed to fetch note');
  return response.json();
}

export async function deleteNote(id: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/notes/${id}`, { method: 'DELETE' });
  if (!response.ok) throw new Error('Failed to delete note');
}

export async function updateNoteTags(id: string, tags: string[]): Promise<Note> {
  const response = await fetch(`${API_BASE_URL}/notes/${id}/tags`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ tags }),
  });
  if (!response.ok) throw new Error('Failed to update tags');
  return response.json();
}

export async function searchNotes(query: string): Promise<Note[]> {
  const response = await fetch(`${API_BASE_URL}/notes/search/keyword/${encodeURIComponent(query)}`);
  if (!response.ok) throw new Error('Failed to search notes');
  return response.json();
}

export async function semanticSearch(query: string, k: number = 5): Promise<{
  results: Array<{
    note_id: string;
    title: string;
    chunk_content: string;
    similarity_score: number;
    file_type: string;
  }>;
  query: string;
  total_results: number;
}> {
  const response = await fetch(`${API_BASE_URL}/notes/search/semantic/${encodeURIComponent(query)}?k=${k}`);
  if (!response.ok) throw new Error('Failed to perform semantic search');
  return response.json();
}

export async function askQuestion(question: string, k: number = 5): Promise<{
  answer: string;
  sources: Array<{
    note_id: string;
    title: string;
    file_type: string;
    similarity: number;
  }>;
  confidence: number;
  chunks_used: number;
}> {
  const response = await fetch(`${API_BASE_URL}/qa/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, k }),
  });
  if (!response.ok) throw new Error('Failed to ask question');
  return response.json();
}

export async function summarizeNote(noteId: string): Promise<{ summary: string; note_id: string }> {
  const response = await fetch(`${API_BASE_URL}/qa/summarize/${noteId}`);
  if (!response.ok) throw new Error('Failed to summarize note');
  return response.json();
}

export async function summarizeMultipleNotes(noteIds: string[]): Promise<{ summary: string; notes_count: number }> {
  const response = await fetch(`${API_BASE_URL}/qa/summarize-multiple`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ note_ids: noteIds }),
  });
  if (!response.ok) throw new Error('Failed to summarize notes');
  return response.json();
}