'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import UploadZone from '@/app/components/upload/UploadZone';
import { Note } from '@/app/lib/types';
import { getAllNotes } from '@/app/lib/api';
import { useAuth } from '@/app/components/auth/AuthContext';
import Link from 'next/link';

export default function UploadPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [uploadedNotes, setUploadedNotes] = useState<Note[]>([]);
  const [existingNotes, setExistingNotes] = useState<Note[]>([]);
  const [showSuccess, setShowSuccess] = useState(false);

  useEffect(() => {
    getAllNotes().then(setExistingNotes).catch(() => {});
  }, []);

  const handleUpload = (notes: Note[]) => {
    setUploadedNotes(prev => [...notes, ...prev]);
    setExistingNotes(prev => [...prev, ...notes]);
    setShowSuccess(true);
    setTimeout(() => setShowSuccess(false), 5000);
  };

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const getFileIcon = (fileType: string) => {
    switch (fileType) {
      case 'md': return '📝';
      case 'pdf': return '📕';
      default: return '📄';
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div className="text-center">
        <div className="flex items-center justify-center space-x-3 mb-3">
          <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-2xl flex items-center justify-center shadow-lg">
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
          </div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
            Upload Notes
          </h1>
        </div>
        <p className="text-gray-600 dark:text-gray-400">Upload your documents to build your knowledge base</p>
      </div>

      {!user && (
        <div className="flex items-start space-x-3 p-4 bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-700 rounded-2xl">
          <span className="text-amber-500 text-lg flex-shrink-0 mt-0.5">⚠️</span>
          <div className="flex-1">
            <p className="font-semibold text-amber-800 dark:text-amber-300 text-sm">Uploading as guest</p>
            <p className="text-xs text-amber-700 dark:text-amber-400 mt-0.5">Your notes are available for this session only and will be lost when you close the browser. <a href="/register" className="underline font-medium">Create an account</a> or <a href="/login" className="underline font-medium">sign in</a> to save them permanently.</p>
          </div>
        </div>
      )}

      {showSuccess && (
        <div className="flex items-center space-x-3 p-4 bg-green-50 dark:bg-green-900/30 border border-green-200 dark:border-green-700 rounded-2xl">
          <div className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center flex-shrink-0">
            <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <div className="flex-1">
            <p className="font-semibold text-green-800 dark:text-green-300">Upload successful!</p>
            <p className="text-sm text-green-600 dark:text-green-400">Your notes are now indexed and ready for search and Q&A.</p>
          </div>
          <div className="flex space-x-2">
            <Link href="/search" className="px-3 py-1.5 bg-white dark:bg-gray-800 border border-green-300 dark:border-green-600 text-green-700 dark:text-green-400 text-sm rounded-lg hover:bg-green-50 dark:hover:bg-gray-700 transition-colors">Search</Link>
            <Link href="/ask" className="px-3 py-1.5 bg-green-600 text-white text-sm rounded-lg hover:bg-green-700 transition-colors">Ask AI</Link>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl p-6 shadow-xl border border-white/20 dark:border-gray-700/30">
            <UploadZone onUpload={handleUpload} existingNotes={existingNotes} />
          </div>
          <div className="bg-blue-50 dark:bg-blue-900/20 rounded-2xl p-5 border border-blue-100 dark:border-blue-800">
            <h3 className="text-sm font-semibold text-blue-800 dark:text-blue-300 mb-2 flex items-center space-x-1.5">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span>Tips for best results</span>
            </h3>
            <ul className="space-y-1 text-sm text-blue-700 dark:text-blue-400">
              <li>• Use descriptive filenames — they become your note titles</li>
              <li>• Markdown files preserve structure for better chunking</li>
              <li>• PDFs are automatically text-extracted</li>
              <li>• You can upload multiple files at once</li>
            </ul>
          </div>
        </div>

        <div className="space-y-4">
          <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl p-5 shadow-xl border border-white/20 dark:border-gray-700/30">
            <h2 className="text-sm font-bold text-gray-700 dark:text-gray-300 uppercase tracking-wide mb-4">Supported formats</h2>
            <div className="space-y-3">
              {[
                { type: 'md', label: 'Markdown', desc: 'Headers, lists, code blocks' },
                { type: 'txt', label: 'Plain Text', desc: 'Simple text documents' },
                { type: 'pdf', label: 'PDF', desc: 'Documents & scanned files' },
              ].map(f => (
                <div key={f.type} className="flex items-center space-x-3 p-3 bg-gray-50 dark:bg-gray-700 rounded-xl">
                  <span className="text-xl">{getFileIcon(f.type)}</span>
                  <div>
                    <p className="font-semibold text-gray-900 dark:text-white text-sm">.{f.type}</p>
                    <p className="text-xs text-gray-500 dark:text-gray-400">{f.desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
          <div className="bg-gradient-to-br from-blue-500 to-indigo-600 rounded-2xl p-5 text-white shadow-lg">
            <div className="text-2xl mb-2">🤖</div>
            <h3 className="font-bold mb-1">Auto AI Processing</h3>
            <p className="text-blue-100 text-sm">After upload, notes are automatically chunked, embedded, and indexed for semantic search and Q&A.</p>
          </div>
        </div>
      </div>

      {uploadedNotes.length > 0 && (
        <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl p-6 shadow-xl border border-white/20 dark:border-gray-700/30">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold text-gray-900 dark:text-white">
              Uploaded this session
              <span className="ml-2 px-2 py-0.5 bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 text-xs rounded-full font-medium">{uploadedNotes.length}</span>
            </h2>
            <Link href="/notes" className="text-sm text-blue-600 dark:text-blue-400 hover:text-blue-700 font-medium">View all notes →</Link>
          </div>
          <div className="space-y-2">
            {uploadedNotes.map(note => (
              <div key={note.id} className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-700 rounded-xl hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors">
                <div className="flex items-center space-x-3">
                  <div className="w-9 h-9 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center">
                    <span>{getFileIcon(note.file_type)}</span>
                  </div>
                  <div>
                    <p className="font-semibold text-gray-900 dark:text-white text-sm">{note.title}</p>
                    <p className="text-xs text-gray-500 dark:text-gray-400">{note.file_type.toUpperCase()} · {formatSize(note.size)}</p>
                  </div>
                </div>
                <span className="px-2.5 py-1 bg-green-100 dark:bg-green-900/40 text-green-700 dark:text-green-400 rounded-full text-xs font-semibold">✓ Indexed</span>
              </div>
            ))}
          </div>
          <button
            onClick={() => router.push('/notes')}
            className="mt-4 w-full px-6 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl hover:shadow-lg transform hover:scale-105 transition-all duration-200 font-medium"
          >
            View All Notes →
          </button>
        </div>
      )}
    </div>
  );
}