'use client';

import { useState, useRef } from 'react';
import { Note } from '@/app/lib/types';
import { uploadNotes } from '@/app/lib/api';

interface UploadZoneProps {
  onUpload: (notes: Note[]) => void;
  existingNotes?: Note[];
}

export default function UploadZone({ onUpload, existingNotes = [] }: UploadZoneProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [duplicates, setDuplicates] = useState<string[]>([]);
  const [tagInput, setTagInput] = useState('');
  const [tags, setTags] = useState<string[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const addTag = (value: string) => {
    const trimmed = value.trim().toLowerCase();
    if (trimmed && !tags.includes(trimmed)) setTags(prev => [...prev, trimmed]);
    setTagInput('');
  };

  const removeTag = (tag: string) => setTags(prev => prev.filter(t => t !== tag));

  const handleTagKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' || e.key === ',') { e.preventDefault(); addTag(tagInput); }
    else if (e.key === 'Backspace' && !tagInput && tags.length > 0) setTags(prev => prev.slice(0, -1));
  };

  const checkDuplicates = (files: FileList): string[] => {
    const existingTitles = new Set(existingNotes.map(n => n.title.toLowerCase()));
    const dupes: string[] = [];
    Array.from(files).forEach(file => {
      const title = file.name.substring(0, file.name.lastIndexOf('.'));
      if (existingTitles.has(title.toLowerCase())) {
        dupes.push(file.name);
      }
    });
    return dupes;
  };

  const processFiles = async (files: FileList) => {
    setError(null);
    setDuplicates([]);

    const dupes = checkDuplicates(files);
    if (dupes.length > 0) {
      setDuplicates(dupes);
      if (fileInputRef.current) fileInputRef.current.value = '';
      return;
    }

    setIsUploading(true);
    try {
      const newNotes = await uploadNotes(files, tags);
      onUpload(newNotes);
    } catch (err) {
      setError('Failed to upload files. Please try again.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    processFiles(e.dataTransfer.files);
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) processFiles(e.target.files);
  };

  return (
    <div className="space-y-4">
      <div
        onDrop={handleDrop}
        onDragOver={e => { e.preventDefault(); setIsDragging(true); }}
        onDragLeave={() => setIsDragging(false)}
        onClick={() => !isUploading && fileInputRef.current?.click()}
        className={`
          relative overflow-hidden border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer transition-all duration-300 ease-out
          ${isDragging
            ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20 scale-105 shadow-xl'
            : 'border-gray-300 dark:border-gray-600 hover:border-blue-400 dark:hover:border-blue-500 dark:from-gray-800 dark:to-gray-750 hover:shadow-lg'
          }
          ${isUploading ? 'pointer-events-none' : ''}
        `}
      >
        <div className="absolute inset-0 bg-gradient-to-r from-blue-400/10 via-purple-400/10 to-pink-400/10 opacity-0 hover:opacity-100 transition-opacity duration-500" />
        <div className="relative space-y-4">
          {isUploading ? (
            <>
              <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto" />
              <p className="text-lg font-medium text-gray-700 dark:text-gray-300 animate-pulse">Uploading...</p>
            </>
          ) : (
            <>
              <div className="text-6xl filter drop-shadow-lg">📄</div>
              <div className="space-y-2">
                <p className="text-xl font-semibold text-gray-800 dark:text-gray-100">Drop your files here</p>
                <p className="text-sm text-gray-500 dark:text-gray-400">or click to browse</p>
              </div>
              <div className="flex justify-center gap-2 flex-wrap">
                <span className="px-3 py-1 bg-blue-100 dark:bg-blue-900/40 text-blue-700 dark:text-blue-300 rounded-full text-xs font-medium">.md</span>
                <span className="px-3 py-1 bg-purple-100 dark:bg-purple-900/40 text-purple-700 dark:text-purple-300 rounded-full text-xs font-medium">.txt</span>
                <span className="px-3 py-1 bg-pink-100 dark:bg-pink-900/40 text-pink-700 dark:text-pink-300 rounded-full text-xs font-medium">.pdf</span>
              </div>
            </>
          )}
        </div>
      </div>

      <div
        className="bg-gray-50 dark:bg-gray-700 rounded-xl p-4 border border-gray-200 dark:border-gray-600"
        onClick={e => e.stopPropagation()}
      >
        <label className="block text-xs font-semibold text-gray-600 dark:text-gray-300 uppercase tracking-wide mb-2">
          Tags <span className="text-gray-400 dark:text-gray-500 font-normal normal-case">(optional — press Enter or comma to add)</span>
        </label>
        <div className="flex flex-wrap gap-2 items-center min-h-[36px]">
          {tags.map(tag => (
            <span key={tag} className="flex items-center px-2.5 py-1 bg-blue-100 dark:bg-blue-900/50 text-blue-700 dark:text-blue-300 rounded-full text-xs font-medium">
              <span>#{tag}</span>
              <button onClick={() => removeTag(tag)} className="hover:text-blue-900 dark:hover:text-blue-100 transition-colors ml-1">×</button>
            </span>
          ))}
          <input
            type="text"
            value={tagInput}
            onChange={e => setTagInput(e.target.value)}
            onKeyDown={handleTagKeyDown}
            onBlur={() => tagInput && addTag(tagInput)}
            placeholder={tags.length === 0 ? 'e.g. lecture, math, project...' : ''}
            className="flex-1 min-w-[140px] bg-transparent outline-none text-sm text-gray-700 dark:text-gray-300 placeholder-gray-400 dark:placeholder-gray-500"
          />
        </div>
      </div>

      {duplicates.length > 0 && (
        <div className="p-4 bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-700 rounded-xl">
          <div className="flex items-start space-x-3">
            <span className="text-amber-500 text-lg flex-shrink-0">⚠️</span>
            <div className="flex-1">
              <p className="font-semibold text-amber-800 dark:text-amber-300 text-sm mb-1">
                {duplicates.length === 1
                  ? 'This file already exists in your notes'
                  : `${duplicates.length} files already exist in your notes`}
              </p>
              <ul className="space-y-0.5">
                {duplicates.map(name => (
                  <li key={name} className="text-xs text-amber-700 dark:text-amber-400 flex items-center space-x-1.5">
                    <span>•</span>
                    <span className="font-medium">{name}</span>
                  </li>
                ))}
              </ul>
              <p className="text-xs text-amber-600 dark:text-amber-500 mt-2">
                Delete the existing note first if you want to replace it.
              </p>
            </div>
            <button
              onClick={() => setDuplicates([])}
              className="text-amber-400 hover:text-amber-600 dark:hover:text-amber-300 transition-colors flex-shrink-0"
            >
              ✕
            </button>
          </div>
        </div>
      )}

      {error && (
        <div className="p-4 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-700 rounded-xl text-red-700 dark:text-red-400 text-sm">
          {error}
        </div>
      )}

      <input ref={fileInputRef} type="file" multiple accept=".md,.txt,.pdf" onChange={handleFileSelect} className="hidden" />
    </div>
  );
}
