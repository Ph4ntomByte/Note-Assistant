'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import UploadZone from '../components/upload/UploadZone';
import { Note } from '../lib/types';

export default function UploadPage() {
  const router = useRouter();
  const [uploadedNotes, setUploadedNotes] = useState<Note[]>([]);

  const handleUpload = (notes: Note[]) => {
    setUploadedNotes(prev => [...notes, ...prev]);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent mb-4">
          Upload Notes
        </h1>
        <p className="text-gray-600">
          Upload your documents to build your knowledge base
        </p>
      </div>

      <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-8 shadow-xl border border-white/20">
        <UploadZone onUpload={handleUpload} />
      </div>

      {uploadedNotes.length > 0 && (
        <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-8 shadow-xl border border-white/20">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Recently Uploaded ({uploadedNotes.length})
          </h2>
          <div className="space-y-3">
            {uploadedNotes.map(note => (
              <div key={note.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-xl">
                <div className="flex items-center space-x-4">
                  <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center">
                    <span className="text-xl">
                      {note.file_type === 'md' ? '📝' : note.file_type === 'pdf' ? '📕' : '📄'}
                    </span>
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-900">{note.title}</h3>
                    <p className="text-sm text-gray-500">{note.file_type.toUpperCase()}</p>
                  </div>
                </div>
                <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-medium">
                  ✓ Uploaded
                </span>
              </div>
            ))}
          </div>
          <button
            onClick={() => router.push('/notes')}
            className="mt-6 w-full px-6 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl hover:shadow-lg transform hover:scale-105 transition-all duration-200 font-medium"
          >
            View All Notes →
          </button>
        </div>
      )}
    </div>
  );
}