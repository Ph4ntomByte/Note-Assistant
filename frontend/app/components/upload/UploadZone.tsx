'use client';

import { useState, useRef } from 'react';
import { Note } from '@/app/lib/types';

interface UploadZoneProps {
  onUpload: (notes: Note[]) => void;
}

export default function UploadZone({ onUpload }: UploadZoneProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const processFiles = async (files: FileList) => {
    setIsUploading(true);
    const newNotes: Note[] = [];

    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      const fileType = file.name.split('.').pop()?.toLowerCase();

      if (!['md', 'txt', 'pdf'].includes(fileType || '')) {
        alert(`File ${file.name} is not supported. Only .md, .txt, and .pdf files are allowed.`);
        continue;
      }

      try {
        let content = '';
        
        if (fileType === 'pdf') {
          content = `[PDF Content - ${file.name}]\n\nPDF text extraction will be implemented in the backend phase.`;
        } else {
          content = await file.text();
        }

        const note: Note = {
          id: `${Date.now()}-${i}`,
          title: file.name.replace(/\.[^/.]+$/, ''),
          content,
          fileType: fileType as 'md' | 'txt' | 'pdf',
          uploadDate: new Date(),
          size: file.size,
        };

        newNotes.push(note);
      } catch (error) {
        console.error(`Error processing ${file.name}:`, error);
        alert(`Failed to process ${file.name}`);
      }
    }

    setTimeout(() => {
      if (newNotes.length > 0) {
        onUpload(newNotes);
      }
      setIsUploading(false);
    }, 500);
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

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      processFiles(e.target.files);
    }
  };

  return (
    <div>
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
        <div className="absolute inset-0 bg-gradient-to-r from-blue-400/10 via-purple-400/10 to-pink-400/10 opacity-0 hover:opacity-100 transition-opacity duration-500"></div>
        
        <div className="relative space-y-4">
          {isUploading ? (
            <>
              <div className="inline-block animate-bounce">
                <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
              </div>
              <p className="text-lg font-medium text-gray-700 animate-pulse">
                Processing files...
              </p>
            </>
          ) : (
            <>
              <div className="inline-block transform transition-transform duration-300 hover:scale-110 hover:rotate-12">
                <div className="text-6xl filter drop-shadow-lg">📄</div>
              </div>
              <div className="space-y-2">
                <p className="text-xl font-semibold text-gray-800">
                  Drop your files here
                </p>
                <p className="text-sm text-gray-500">
                  or click to browse
                </p>
              </div>
              <div className="flex justify-center gap-2 flex-wrap">
                <span className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-xs font-medium">
                  .md
                </span>
                <span className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-xs font-medium">
                  .txt
                </span>
                <span className="px-3 py-1 bg-pink-100 text-pink-700 rounded-full text-xs font-medium">
                  .pdf
                </span>
              </div>
            </>
          )}
        </div>
      </div>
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
