'use client';

import { useState, useRef } from 'react';
import { Note } from '@/app/lib/types';
import { uploadNotes } from '@/app/lib/api';

interface UploadZoneProps {
  onUpload: (notes: Note[]) => void;
}

export default function UploadZone({ onUpload }: UploadZoneProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [tagInput, setTagInput] = useState('');
  const [tags, setTags] = useState<string[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const addTag = (value: string) => {
    const trimmed = value.trim().toLowerCase();
    if (trimmed && !tags.includes(trimmed)) {
      setTags(prev => [...prev, trimmed]);
    }
    setTagInput('');
  };

  const removeTag = (tag: string) => {
    setTags(prev => prev.filter(t => t !== tag));
  };

  const handleTagKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault();
      addTag(tagInput);
    } else if (e.key === 'Backspace' && !tagInput && tags.length > 0) {
      setTags(prev => prev.slice(0, -1));
    }
  };

  const processFiles = async (files: FileList) => {
    setIsUploading(true);
    setError(null);
    try {
      const newNotes = await uploadNotes(files, tags);
      onUpload(newNotes);
    } catch (err) {
      setError('Failed to upload files. Please try again.');
      console.error(err);
    } finally {
      setIsUploading(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    processFiles(e.dataTransfer.files);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => setIsDragging(false);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) processFiles(e.target.files);
  };

  return (
    <div className="space-y-4">
      <div
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onClick={() => !isUploading && fileInputRef.current?.click()}
        className={`
          relative overflow-hidden
          border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer
          transition-all duration-300 ease-out
          ${isDragging
            ? 'border-blue-500 bg-blue-50 scale-105 shadow-xl'
            : 'border-gray-300 hover:border-blue-400 bg-gradient-to-br from-white to-gray-50 hover:shadow-lg'
          }
          ${isUploading ? 'pointer-events-none' : ''}
        `}
      >
        <div className="absolute inset-0 bg-gradient-to-r from-blue-400/10 via-purple-400/10 to-pink-400/10 opacity-0 hover:opacity-100 transition-opacity duration-500" />
        <div className="relative space-y-4">
          {isUploading ? (
            <>
              <div className="inline-block animate-bounce">
                <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />
              </div>
              <p className="text-lg font-medium text-gray-700 animate-pulse">Uploading...</p>
            </>
          ) : (
            <>
              <div className="inline-block transform transition-transform duration-300 hover:scale-110 hover:rotate-12">
                <div className="text-6xl filter drop-shadow-lg">📄</div>
              </div>
              <div className="space-y-2">
                <p className="text-xl font-semibold text-gray-800">Drop your files here</p>
                <p className="text-sm text-gray-500">or click to browse</p>
              </div>
              <div className="flex justify-center gap-2 flex-wrap">
                <span className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-xs font-medium">.md</span>
                <span className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-xs font-medium">.txt</span>
                <span className="px-3 py-1 bg-pink-100 text-pink-700 rounded-full text-xs font-medium">.pdf</span>
              </div>
            </>
          )}
        </div>
      </div>

      <div className="bg-gray-50 rounded-xl p-4 border border-gray-200" onClick={e => e.stopPropagation()}>
        <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-2">
          Tags <span className="text-gray-400 font-normal normal-case">(optional — press Enter or comma to add)</span>
        </label>
        <div className="flex flex-wrap gap-2 items-center min-h-[36px]">
          {tags.map(tag => (
            <span
              key={tag}
              className="flex items-center space-x-1 px-2.5 py-1 bg-blue-100 text-blue-700 rounded-full text-xs font-medium"
            >
              <span>#{tag}</span>
              <button
                onClick={() => removeTag(tag)}
                className="hover:text-blue-900 transition-colors ml-1"
              >
                ×
              </button>
            </span>
          ))}
          <input
            type="text"
            value={tagInput}
            onChange={e => setTagInput(e.target.value)}
            onKeyDown={handleTagKeyDown}
            onBlur={() => tagInput && addTag(tagInput)}
            placeholder={tags.length === 0 ? 'e.g. lecture, math, project...' : ''}
            className="flex-1 min-w-[140px] bg-transparent outline-none text-sm text-gray-700 placeholder-gray-400"
          />
        </div>
      </div>

      {error && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">{error}</div>
      )}

      <input
        ref={fileInputRef}
        type="file"
        multiple
        accept=".md,.txt,.pdf"
        onChange={handleFileSelect}
        className="hidden"
      />
    </div>
  );
}
