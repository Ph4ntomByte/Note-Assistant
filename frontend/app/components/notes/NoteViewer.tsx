'use client';

import { Note } from '@/app/lib/types';
import { useEffect, useState } from 'react';
import { updateNoteTags } from '@/app/lib/api';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

interface NoteViewerProps {
  note: Note;
  onClose: () => void;
  onTagsUpdated?: (id: string, tags: string[]) => void;
}

export default function NoteViewer({ note, onClose, onTagsUpdated }: NoteViewerProps) {
  const [isVisible, setIsVisible] = useState(false);
  const [tags, setTags] = useState<string[]>(note.tags ?? []);
  const [tagInput, setTagInput] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [saveStatus, setSaveStatus] = useState<'idle' | 'saved' | 'error'>('idle');

  useEffect(() => {
    const timer = setTimeout(() => setIsVisible(true), 0);
    const handleEsc = (e: KeyboardEvent) => { if (e.key === 'Escape') handleClose(); };
    window.addEventListener('keydown', handleEsc);
    return () => { clearTimeout(timer); window.removeEventListener('keydown', handleEsc); };
  }, []);

  const handleClose = () => {
    setIsVisible(false);
    setTimeout(onClose, 200);
  };

  const saveTags = async (updated: string[]) => {
    setIsSaving(true);
    setSaveStatus('idle');
    try {
      await updateNoteTags(note.id, updated);
      setSaveStatus('saved');
      onTagsUpdated?.(note.id, updated);
      setTimeout(() => setSaveStatus('idle'), 2000);
    } catch {
      setSaveStatus('error');
    } finally {
      setIsSaving(false);
    }
  };

  const addTag = (value: string) => {
    const trimmed = value.trim().toLowerCase();
    if (trimmed && !tags.includes(trimmed)) { const updated = [...tags, trimmed]; setTags(updated); saveTags(updated); }
    setTagInput('');
  };

  const removeTag = (tag: string) => {
    const updated = tags.filter(t => t !== tag);
    setTags(updated);
    saveTags(updated);
  };

  const handleTagKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' || e.key === ',') { e.preventDefault(); addTag(tagInput); }
    else if (e.key === 'Backspace' && !tagInput && tags.length > 0) removeTag(tags[tags.length - 1]);
  };

  const formatDate = (date: Date) =>
    new Date(date).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' });

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const getFileColor = (fileType: string) => {
    switch (fileType) {
      case 'md': return 'from-blue-500 to-indigo-500';
      case 'txt': return 'from-green-500 to-emerald-500';
      case 'pdf': return 'from-red-500 to-pink-500';
      default: return 'from-gray-500 to-slate-500';
    }
  };

  return (
    <div
      className={`fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4 transition-opacity duration-200 ${isVisible ? 'opacity-100' : 'opacity-0'}`}
      onClick={handleClose}
    >
      <div
        onClick={e => e.stopPropagation()}
        className={`bg-white dark:bg-gray-900 rounded-3xl max-w-4xl w-full max-h-[90vh] flex flex-col shadow-2xl transform transition-all duration-300 ${isVisible ? 'scale-100 opacity-100' : 'scale-95 opacity-0'}`}
      >
        {/* Header */}
        <div className={`relative bg-gradient-to-r ${getFileColor(note.file_type)} p-6 rounded-t-3xl`}>
          <div className="absolute inset-0 bg-black/10 rounded-t-3xl" />
          <div className="relative flex justify-between items-start text-white">
            <div className="flex-1 min-w-0">
              <h2 className="text-3xl font-bold mb-3 break-words drop-shadow-lg">{note.title}</h2>
              <div className="flex flex-wrap gap-3 text-sm opacity-90">
                <div className="flex items-center space-x-2 bg-white/20 backdrop-blur-sm px-3 py-1 rounded-full">
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                  <span>{formatDate(note.uploadDate)}</span>
                </div>
                <div className="flex items-center space-x-2 bg-white/20 backdrop-blur-sm px-3 py-1 rounded-full">
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                  </svg>
                  <span>{formatSize(note.size)}</span>
                </div>
                <div className="bg-white/20 backdrop-blur-sm px-3 py-1 rounded-full font-semibold">{note.file_type?.toUpperCase()}</div>
              </div>
              {tags.length > 0 && (
                <div className="flex flex-wrap gap-2 mt-3">
                  {tags.map(tag => (
                    <span key={tag} className="px-2.5 py-0.5 bg-white/20 backdrop-blur-sm text-white rounded-full text-xs font-medium border border-white/30">#{tag}</span>
                  ))}
                </div>
              )}
            </div>
            <button onClick={handleClose} className="ml-4 w-10 h-10 rounded-full bg-white/20 backdrop-blur-sm hover:bg-white/30 transition-all duration-200 flex items-center justify-center flex-shrink-0 group">
              <svg className="w-6 h-6 transform group-hover:rotate-90 transition-transform duration-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-8 bg-gray-50 dark:bg-gray-800">
          <div className="bg-white dark:bg-gray-900 rounded-2xl p-6 shadow-sm">
            {note.file_type === 'md' ? (
              <pre className="whitespace-pre-wrap font-mono text-sm bg-gray-50 dark:bg-gray-800 text-gray-800 dark:text-gray-300 p-4 rounded-xl border border-gray-200 dark:border-gray-700 overflow-x-auto">
                {note.content}
              </pre>
            ) : (
              <div className="whitespace-pre-wrap leading-relaxed text-gray-700 dark:text-gray-300">{note.content}</div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="p-6 border-t border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-900 rounded-b-3xl space-y-4">
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide">Tags</label>
              <span className="text-xs h-4">
                {isSaving && <span className="text-gray-400">Saving…</span>}
                {!isSaving && saveStatus === 'saved' && <span className="text-green-600 dark:text-green-400">✓ Saved</span>}
                {!isSaving && saveStatus === 'error' && <span className="text-red-500">Failed to save</span>}
              </span>
            </div>
            <div className="flex flex-wrap gap-2 items-center p-3 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 min-h-[44px] focus-within:border-blue-400 focus-within:ring-2 focus-within:ring-blue-100 transition-all">
              {tags.map(tag => (
                <span key={tag} className="flex items-center px-2.5 py-1 bg-blue-100 dark:bg-blue-900/50 text-blue-700 dark:text-blue-300 rounded-full text-xs font-medium">
                  <span>#{tag}</span>
                  <button onClick={() => removeTag(tag)} className="ml-1.5 text-blue-400 hover:text-blue-800 dark:hover:text-blue-100 transition-colors leading-none">×</button>
                </span>
              ))}
              <input
                type="text"
                value={tagInput}
                onChange={e => setTagInput(e.target.value)}
                onKeyDown={handleTagKeyDown}
                onBlur={() => tagInput.trim() && addTag(tagInput)}
                placeholder={tags.length === 0 ? 'Add tags…' : ''}
                className="flex-1 min-w-[120px] bg-transparent outline-none text-sm text-gray-700 dark:text-gray-300 placeholder-gray-400 dark:placeholder-gray-500"
              />
            </div>
            <p className="text-xs text-gray-400 mt-1">Enter or comma to add · Backspace to remove last</p>
          </div>

          <div className="flex justify-between items-center">
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Press <kbd className="px-2 py-1 bg-gray-100 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded text-xs font-mono text-gray-700 dark:text-gray-300">ESC</kbd> to close
            </p>
            <div className="flex items-center space-x-3">
              {note.file_type === 'pdf' && (
                <a href={`${API_BASE}/notes/${note.id}/file`} target="_blank" rel="noopener noreferrer"
                  className="px-4 py-2 bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 hover:bg-red-100 dark:hover:bg-red-900/50 rounded-xl text-sm font-medium transition-colors flex items-center space-x-1">
                  <span>📄</span><span>Open PDF</span>
                </a>
              )}
              <button onClick={handleClose} className="px-6 py-2.5 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl hover:shadow-lg transform hover:scale-105 transition-all duration-200 font-medium">
                Close
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}