'use client';

import { useState, useEffect, useMemo } from 'react';
import { Note } from '../../lib/types';
import { getAllNotes, deleteNote } from '../../lib/api';
import NotesGrid from './NotesGrid';
import NoteViewer from './NoteViewer';
import SearchBar from './SearchBar';

export default function NotesPage() {
  const [notes, setNotes] = useState<Note[]>([]);
  const [selectedNote, setSelectedNote] = useState<Note | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [activeTag, setActiveTag] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => { loadNotes(); }, []);

  const loadNotes = async () => {
    try {
      const fetched = await getAllNotes();
      setNotes(fetched);
    } catch (err) {
      console.error('Failed to load notes:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const allTags = useMemo(
    () => Array.from(new Set(notes.flatMap(n => n.tags ?? []))).sort(),
    [notes]
  );

  const filteredNotes = useMemo(() => {
    return notes.filter(note => {
      const matchesTag = !activeTag || (note.tags ?? []).includes(activeTag);
      const q = searchQuery.toLowerCase();
      const matchesSearch = !q ||
        note.title.toLowerCase().includes(q) ||
        note.content.toLowerCase().includes(q) ||
        (note.tags ?? []).some(t => t.includes(q));
      return matchesTag && matchesSearch;
    });
  }, [notes, searchQuery, activeTag]);

  const handleDeleteNote = async (id: string) => {
    try {
      await deleteNote(id);
      setNotes(prev => prev.filter(n => n.id !== id));
      if (selectedNote?.id === id) setSelectedNote(null);
    } catch (err) {
      console.error('Failed to delete note:', err);
    }
  };

  const handleTagsUpdated = (id: string, tags: string[]) => {
    setNotes(prev => prev.map(n => n.id === id ? { ...n, tags } : n));
    setSelectedNote(prev => prev?.id === id ? { ...prev, tags } : prev);
  };

  const handleTitleUpdated = (id: string, title: string) => {
    setNotes(prev => prev.map(n => n.id === id ? { ...n, title } : n));
    setSelectedNote(prev => prev?.id === id ? { ...prev, title } : prev);
  };

  const handleTagClick = (tag: string | null) => {
    setActiveTag(prev => prev === tag ? null : tag);
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-[60vh]">
        <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent mb-4">
          Notes Library
        </h1>
        <p className="text-gray-600 dark:text-gray-400">Browse and manage your knowledge base</p>
      </div>

      {notes.length > 0 && (
        <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl p-8 shadow-xl border border-white/20 dark:border-gray-700/30">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
              All Notes ({filteredNotes.length})
            </h2>
            <SearchBar value={searchQuery} onChange={setSearchQuery} />
          </div>

          {allTags.length > 0 && (
            <div className="flex flex-wrap gap-2 items-center mb-6">
              <span className="text-xs font-semibold text-gray-400 uppercase tracking-wide">Filter:</span>
              <button
                onClick={() => setActiveTag(null)}
                className={`px-3 py-1 rounded-full text-xs font-medium transition-all ${
                  activeTag === null
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
                }`}
              >
                All ({notes.length})
              </button>
              {allTags.map(tag => (
                <button
                  key={tag}
                  onClick={() => handleTagClick(tag)}
                  className={`px-3 py-1 rounded-full text-xs font-medium transition-all ${
                    activeTag === tag
                      ? 'bg-blue-600 text-white'
                      : 'bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400 hover:bg-blue-100 dark:hover:bg-blue-900/50'
                  }`}
                >
                  #{tag} ({notes.filter(n => (n.tags ?? []).includes(tag)).length})
                </button>
              ))}
            </div>
          )}

          {filteredNotes.length > 0 ? (
            <NotesGrid
              notes={filteredNotes}
              onSelectNote={setSelectedNote}
              onDeleteNote={handleDeleteNote}
              onTagsUpdated={handleTagsUpdated}
              activeTag={activeTag}
              onTagClick={handleTagClick}
            />
          ) : (
            <div className="text-center py-12">
              <p className="text-gray-500 dark:text-gray-400">No notes match your search</p>
              {(searchQuery || activeTag) && (
                <button
                  onClick={() => { setSearchQuery(''); setActiveTag(null); }}
                  className="mt-3 text-sm text-blue-600 dark:text-blue-400 hover:underline"
                >
                  Clear filters
                </button>
              )}
            </div>
          )}
        </div>
      )}

      {notes.length === 0 && (
        <div className="text-center py-16 bg-white/80 dark:bg-gray-800/80 rounded-2xl shadow-lg">
          <div className="text-8xl mb-6 opacity-20">📝</div>
          <h3 className="text-2xl font-semibold text-gray-700 dark:text-gray-300 mb-2">No notes yet</h3>
          <p className="text-gray-500 dark:text-gray-400">Upload your first note to get started</p>
        </div>
      )}

      {selectedNote && (
        <NoteViewer
          note={selectedNote}
          onClose={() => setSelectedNote(null)}
          onTagsUpdated={handleTagsUpdated}
          onTitleUpdated={handleTitleUpdated}
        />
      )}
    </div>
  );
}