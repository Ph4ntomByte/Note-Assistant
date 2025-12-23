'use client';

import { Note } from '@/app/lib/types';

interface NotesGridProps {
  notes: Note[];
  onSelectNote: (note: Note) => void;
  onDeleteNote: (id: string) => void;
}

export default function NotesGrid({ notes, onSelectNote, onDeleteNote }: NotesGridProps) {
  const formatDate = (date: Date) => {
    return new Date(date).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  };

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
    if (confirm('Are you sure you want to delete this note?')) {
      onDeleteNote(id);
    }
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {notes.map(note => (
        <div
          key={note.id}
          onClick={() => onSelectNote(note)}
          className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer bg-white"
        >
          <div className="flex justify-between items-start mb-3">
            <div className="flex items-center space-x-2 flex-1 min-w-0">
              <span className="text-2xl">{getFileIcon(note.fileType)}</span>
              <h3 className="font-semibold text-gray-900 truncate">
                {note.title}
              </h3>
            </div>
            <button
              onClick={(e) => handleDelete(e, note.id)}
              className="text-red-500 hover:text-red-700 ml-2 flex-shrink-0"
              title="Delete note"
            >
              🗑️
            </button>
          </div>
          
          <p className="text-sm text-gray-600 line-clamp-3 mb-3">
            {note.content.substring(0, 150)}
            {note.content.length > 150 ? '...' : ''}
          </p>
          
          <div className="flex justify-between items-center text-xs text-gray-500">
            <span>{formatDate(note.uploadDate)}</span>
            <span>{formatSize(note.size)}</span>
          </div>
        </div>
      ))}
    </div>
  );
}

