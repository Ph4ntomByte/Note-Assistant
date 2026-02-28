'use client';

import { useState, useEffect } from 'react';
import { Note } from '../lib/types';
import { getAllNotes, deleteNote } from '../lib/api';
import NotesGrid from '../components/notes/NotesGrid';
import NoteViewer from '../components/notes/NoteViewer';
import SearchBar from '../components/notes/SearchBar';

export default function NotesPage() {
  const [notes, setNotes] = useState<Note[]>([]);
  const [filteredNotes, setFilteredNotes] = useState<Note[]>([]);
  const [selectedNote, setSelectedNote] = useState<Note | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadNotes();
  }, []);

  useEffect(() => {
    if (searchQuery) {
      const filtered = notes.filter(note =>
        note.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
        note.content.toLowerCase().includes(searchQuery.toLowerCase())
      );
      setFilteredNotes(filtered);
    } else {
      setFilteredNotes(notes);
    }
  }, [searchQuery, notes]);

  const loadNotes = async () => {
    try {
      const fetchedNotes = await getAllNotes();
      setNotes(fetchedNotes);
      setFilteredNotes(fetchedNotes);
    } catch (err) {
      console.error('Failed to load notes:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDeleteNote = async (id: string) => {
    try {
      await deleteNote(id);
      setNotes(prev => prev.filter(note => note.id !== id));
      if (selectedNote?.id === id) {
        setSelectedNote(null);
      }
    } catch (err) {
      console.error('Failed to delete note:', err);
    }
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-[60vh]">
        <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent mb-4">
          Notes Library
        </h1>
        <p className="text-gray-600">
          Browse and manage your knowledge base
        </p>
      </div>

      {notes.length > 0 && (
        <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-8 shadow-xl border border-white/20">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-gray-900">
              All Notes ({filteredNotes.length})
            </h2>
            <SearchBar value={searchQuery} onChange={setSearchQuery} />
          </div>

          {filteredNotes.length > 0 ? (
            <NotesGrid
              notes={filteredNotes}
              onSelectNote={setSelectedNote}
              onDeleteNote={handleDeleteNote}
            />
          ) : (
            <div className="text-center py-12">
              <p className="text-gray-500">No notes match your search</p>
            </div>
          )}
        </div>
      )}

      {notes.length === 0 && (
        <div className="text-center py-16 bg-white/80 rounded-2xl shadow-lg">
          <div className="text-8xl mb-6 opacity-20">📝</div>
          <h3 className="text-2xl font-semibold text-gray-700 mb-2">
            No notes yet
          </h3>
          <p className="text-gray-500">
            Upload your first note to get started
          </p>
        </div>
      )}

      {selectedNote && (
        <NoteViewer note={selectedNote} onClose={() => setSelectedNote(null)} />
      )}
    </div>
  );
}
