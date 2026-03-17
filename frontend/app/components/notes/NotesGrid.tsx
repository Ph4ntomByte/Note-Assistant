'use client';

import { useState } from 'react';
import { Note } from '@/app/lib/types';
import { updateNoteTags } from '@/app/lib/api';

interface NotesGridProps {
  notes: Note[];
  onSelectNote: (note: Note) => void;
  onDeleteNote: (id: string) => void;
  onTagsUpdated?: (id: string, tags: string[]) => void;
  activeTag?: string | null;
  onTagClick?: (tag: string | null) => void;
}

export default function NotesGrid({
  notes,
  onSelectNote,
  onDeleteNote,
  onTagsUpdated,
  activeTag,
  onTagClick,
}: NotesGridProps) {
  const [addingTagFor, setAddingTagFor] = useState<string | null>(null);
  const [tagInputs, setTagInputs] = useState<Record<string, string>>({});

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
    if (confirm('Delete this note?')) onDeleteNote(id);
  };

  const handleRemoveTag = async (e: React.MouseEvent, note: Note, tag: string) => {
    e.stopPropagation();
    const updated = (note.tags ?? []).filter(t => t !== tag);
    try {
      await updateNoteTags(note.id, updated);
      onTagsUpdated?.(note.id, updated);
    } catch {
      console.error('Failed to remove tag');
    }
  };

  const handleAddTag = async (e: React.KeyboardEvent<HTMLInputElement>, note: Note) => {
    if (e.key !== 'Enter' && e.key !== ',') return;
    e.preventDefault();
    e.stopPropagation();
    const value = tagInputs[note.id]?.trim().toLowerCase();
    if (!value) return;
    const existing = note.tags ?? [];
    if (existing.includes(value)) {
      setTagInputs(prev => ({ ...prev, [note.id]: '' }));
      return;
    }
    const updated = [...existing, value];
    try {
      await updateNoteTags(note.id, updated);
      onTagsUpdated?.(note.id, updated);
      setTagInputs(prev => ({ ...prev, [note.id]: '' }));
      setAddingTagFor(null);
    } catch {
      console.error('Failed to add tag');
    }
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {notes.map(note => (
        <div
          key={note.id}
          onClick={() => onSelectNote(note)}
          className="border border-gray-200 rounded-xl p-4 hover:shadow-md transition-all cursor-pointer bg-white hover:border-blue-200 group flex flex-col"
        >
          {/* Card header */}
          <div className="flex justify-between items-start mb-3">
            <div className="flex items-center space-x-2 flex-1 min-w-0">
              <span className="text-2xl">{getFileIcon(note.file_type)}</span>
              <h3 className="font-semibold text-gray-900 truncate group-hover:text-blue-700 transition-colors">
                {note.title}
              </h3>
            </div>
            <button
              onClick={e => handleDelete(e, note.id)}
              className="text-gray-300 hover:text-red-500 ml-2 flex-shrink-0 transition-colors"
              title="Delete note"
            >🗑️</button>
          </div>

          {/* Preview */}
          <p className="text-sm text-gray-600 line-clamp-3 mb-3 flex-1">
            {note.content.substring(0, 150)}{note.content.length > 150 ? '…' : ''}
          </p>

          {/* Tags */}
          <div
            className="flex flex-wrap gap-1.5 mb-3 min-h-[24px]"
            onClick={e => e.stopPropagation()}
          >
            {(note.tags ?? []).map(tag => (
              <span
                key={tag}
                className={`flex items-center px-2 py-0.5 rounded-full text-xs font-medium group/tag transition-colors ${
                  activeTag === tag
                    ? 'bg-blue-600 text-white'
                    : 'bg-blue-50 text-blue-600 hover:bg-blue-100'
                }`}
              >
                <span
                  onClick={e => { e.stopPropagation(); onTagClick?.(activeTag === tag ? null : tag); }}
                  className="cursor-pointer"
                >
                  #{tag}
                </span>
                <button
                  onClick={e => handleRemoveTag(e, note, tag)}
                  className="ml-1 text-current opacity-40 hover:opacity-100 transition-opacity"
                >×</button>
              </span>
            ))}

            {addingTagFor === note.id ? (
              <input
                autoFocus
                type="text"
                value={tagInputs[note.id] ?? ''}
                onChange={e => setTagInputs(prev => ({ ...prev, [note.id]: e.target.value }))}
                onKeyDown={e => handleAddTag(e, note)}
                onBlur={() => { if (!tagInputs[note.id]?.trim()) setAddingTagFor(null); }}
                placeholder="tag…"
                className="px-2 py-0.5 bg-blue-50 border border-blue-300 rounded-full text-xs outline-none w-20 text-blue-700"
              />
            ) : (
              <button
                onClick={e => { e.stopPropagation(); setAddingTagFor(note.id); }}
                className="px-2 py-0.5 bg-gray-100 text-gray-400 hover:bg-blue-50 hover:text-blue-500 rounded-full text-xs transition-colors opacity-0 group-hover:opacity-100"
              >
                + tag
              </button>
            )}
          </div>

          {/* Footer */}
          <div className="flex justify-between items-center text-xs text-gray-400 pt-2 border-t border-gray-100">
            <span>{formatDate(note.uploadDate)}</span>
            <span>{formatSize(note.size)}</span>
          </div>
        </div>
      ))}
    </div>
  );
}
