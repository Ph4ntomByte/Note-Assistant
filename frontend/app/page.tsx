'use client';

import { useState } from 'react';
import { Note } from './lib/types';
import UploadZone from './components/upload/UploadZone';
import NotesGrid from './components/notes/NotesGrid';
import NoteViewer from './components/notes/NoteViewer';
import SearchBar from './components/notes/SearchBar';

export default function Home() {
  const [notes, setNotes] = useState<Note[]>([]);
  const [selectedNote, setSelectedNote] = useState<Note | null>(null);
  const [searchQuery, setSearchQuery] = useState('');

  const handleUpload = (newNotes: Note[]) => {
    setNotes(prev => [...prev, ...newNotes]);
  };

  const handleDeleteNote = (id: string) => {
    setNotes(prev => prev.filter(note => note.id !== id));
    if (selectedNote?.id === id) {
      setSelectedNote(null);
    }
  };

  const filteredNotes = notes.filter(note =>
    note.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
    note.content.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Upload Notes
        </h2>
        <UploadZone onUpload={handleUpload} />
      </div>

      {notes.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold text-gray-900">
              Your Notes ({filteredNotes.length})
            </h2>
            <SearchBar
              value={searchQuery}
              onChange={setSearchQuery}
            />
          </div>
          <NotesGrid
            notes={filteredNotes}
            onSelectNote={setSelectedNote}
            onDeleteNote={handleDeleteNote}
          />
        </div>
      )}

      {selectedNote && (
        <NoteViewer
          note={selectedNote}
          onClose={() => setSelectedNote(null)}
        />
      )}
    </div>
  );
}
