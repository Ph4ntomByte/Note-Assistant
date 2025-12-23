'use client';

import { useState, useRef } from 'react';
import { Note } from '@/app/lib/types';

interface UploadZoneProps {
  onUpload: (notes: Note[]) => void;
}

export default function UploadZone({ onUpload }: UploadZoneProps) {
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const processFiles = async (files: FileList) => {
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

    if (newNotes.length > 0) {
      onUpload(newNotes);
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
        onClick={() => fileInputRef.current?.click()}
        className={`
          border-2 border-dashed rounded-lg p-12 text-center cursor-pointer
          transition-colors duration-200
          ${isDragging 
            ? 'border-blue-500 bg-blue-50' 
            : 'border-gray-300 hover:border-gray-400 bg-gray-50'
          }
        `}
      >
        <div className="space-y-2">
          <div className="text-4xl">📄</div>
          <p className="text-lg font-medium text-gray-700">
            Drop files here or click to upload
          </p>
          <p className="text-sm text-gray-500">
            Supports: .md, .txt, .pdf
          </p>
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
