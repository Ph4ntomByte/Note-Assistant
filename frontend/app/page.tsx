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
    <div className="space-y-8">
      <div className="relative">
        <div className="absolute inset-0 bg-gradient-to-r from-blue-500/10 via-purple-500/10 to-pink-500/10 rounded-3xl blur-3xl"></div>
        <div className="relative backdrop-blur-sm bg-white/80 rounded-3xl shadow-xl border border-white/20 p-8">
          <div className="text-center mb-6">
            <h2 className="text-3xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent mb-2">
              Upload Your Notes
            </h2>
            <p className="text-gray-600">
              Drag and drop your files or click to browse
            </p>
          </div>
          <UploadZone onUpload={handleUpload} />
        </div>
      </div>

      {notes.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 animate-fade-in">
          <div className="bg-gradient-to-br from-blue-500 to-indigo-600 rounded-2xl p-6 text-white shadow-lg">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-blue-100 text-sm font-medium mb-1">Total Notes</p>
                <p className="text-3xl font-bold">{notes.length}</p>
              </div>
              <div className="w-14 h-14 bg-white/20 rounded-2xl flex items-center justify-center backdrop-blur-sm">
                <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
            </div>
          </div>
          
          <div className="bg-gradient-to-br from-purple-500 to-pink-600 rounded-2xl p-6 text-white shadow-lg">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-purple-100 text-sm font-medium mb-1">Total Size</p>
                <p className="text-3xl font-bold">
                  {(notes.reduce((acc, note) => acc + note.size, 0) / 1024).toFixed(1)} KB
                </p>
              </div>
              <div className="w-14 h-14 bg-white/20 rounded-2xl flex items-center justify-center backdrop-blur-sm">
                <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8v10a2 2 0 002 2h10a2 2 0 002-2V8m-9 4h4" />
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-gradient-to-br from-green-500 to-emerald-600 rounded-2xl p-6 text-white shadow-lg">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-green-100 text-sm font-medium mb-1">Latest Upload</p>
                <p className="text-xl font-bold">
                  {notes.length > 0 ? new Date(Math.max(...notes.map(n => new Date(n.uploadDate).getTime()))).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : 'N/A'}
                </p>
              </div>
              <div className="w-14 h-14 bg-white/20 rounded-2xl flex items-center justify-center backdrop-blur-sm">
                <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>
          </div>
        </div>
      )}

      {notes.length > 0 && (
        <div className="backdrop-blur-sm bg-white/80 rounded-3xl shadow-xl border border-white/20 p-8 animate-fade-in">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-6">
            <div>
              <h2 className="text-2xl font-bold text-gray-900">
                Your Notes
              </h2>
              <p className="text-gray-600 mt-1">
                {filteredNotes.length} {filteredNotes.length === 1 ? 'note' : 'notes'} found
              </p>
            </div>
            <SearchBar
              value={searchQuery}
              onChange={setSearchQuery}
            />
          </div>

          {filteredNotes.length > 0 ? (
            <NotesGrid
              notes={filteredNotes}
              onSelectNote={setSelectedNote}
              onDeleteNote={handleDeleteNote}
            />
          ) : (
            <div className="text-center py-16">
              <div className="text-6xl mb-4 opacity-50">🔍</div>
              <p className="text-gray-500 text-lg">
                No notes match your search
              </p>
            </div>
          )}
        </div>
      )}

      {notes.length === 0 && (
        <div className="text-center py-16 animate-fade-in">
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
        <NoteViewer
          note={selectedNote}
          onClose={() => setSelectedNote(null)}
        />
      )}
    </div>
  );
}
