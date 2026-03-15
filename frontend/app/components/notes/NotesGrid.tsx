'use client';

import { useState } from 'react';
import { Note } from '@/app/lib/types';

interface NotesGridProps {
  notes: Note[];
  onSelectNote: (note: Note) => void;
  onDeleteNote: (id: string) => void;
}

export default function NotesGrid({ notes, onSelectNote, onDeleteNote }: NotesGridProps) {
  const [activeTag, setActiveTag] = useState<string | null>(null);

  const allTags = Array.from(new Set(notes.flatMap(n => n.tags ?? [])));

  const filtered = activeTag
    ? notes.filter(n => n.tags?.includes(activeTag))
    : notes;

  const formatDate = (date: Date) =>
    new Date(date).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const getFileIcon = (fileType: string) => {
    switch (fileType) {
      case 'md': return '📝';
      case 'txt': return '📄';
      case 'pdf': return '📕';
      default: return '📄';
    }
  };

  const handleDelete = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    if (confirm('Are you sure you want to delete this note?')) onDeleteNote(id);
  };

  return (
    <div className="space-y-4">
      {allTags.length > 0 && (
        <div className="flex flex-wrap gap-2 items-center">
          <span className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Filter:</span>
          <button
            onClick={() => setActiveTag(null)}
            className={`px-3 py-1 rounded-full text-xs font-medium transition-all ${
              activeTag === null
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            All
          </button>
          {allTags.map(tag => (
            <button
              key={tag}
              onClick={() => setActiveTag(activeTag === tag ? null : tag)}
              className={`px-3 py-1 rounded-full text-xs font-medium transition-all ${
                activeTag === tag
                  ? 'bg-blue-600 text-white'
                  : 'bg-blue-50 text-blue-700 hover:bg-blue-100'
              }`}
            >
              #{tag}
            </button>
          ))}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map(note => (
          <div
            key={note.id}
            onClick={() => onSelectNote(note)}
            className="border border-gray-200 rounded-xl p-4 hover:shadow-md transition-all cursor-pointer bg-white hover:border-blue-200 group"
          >
            <div className="flex justify-between items-start mb-3">
              <div className="flex items-center space-x-2 flex-1 min-w-0">
                <span className="text-2xl">{getFileIcon(note.file_type)}</span>
                <h3 className="font-semibold text-gray-900 truncate group-hover:text-blue-700 transition-colors">
                  {note.title}
                </h3>
              </div>
              <button
                onClick={(e) => handleDelete(e, note.id)}
                className="text-gray-300 hover:text-red-500 ml-2 flex-shrink-0 transition-colors"
                title="Delete note"
              >
                🗑️
              </button>
            </div>

            <p className="text-sm text-gray-600 line-clamp-3 mb-3">
              {note.content.substring(0, 150)}{note.content.length > 150 ? '...' : ''}
            </p>

            {note.tags && note.tags.length > 0 && (
              <div className="flex flex-wrap gap-1 mb-3">
                {note.tags.map(tag => (
                  <span
                    key={tag}
                    onClick={e => { e.stopPropagation(); setActiveTag(tag); }}
                    className="px-2 py-0.5 bg-blue-50 text-blue-600 rounded-full text-xs font-medium hover:bg-blue-100 transition-colors cursor-pointer"
                  >
                    #{tag}
                  </span>
                ))}
              </div>
            )}

            <div className="flex justify-between items-center text-xs text-gray-400">
              <span>{formatDate(note.uploadDate)}</span>
              <span>{formatSize(note.size)}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
