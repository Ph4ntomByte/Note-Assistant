'use client';

import { useState } from 'react';
import { Note } from '@/app/lib/types';
import UploadZone from '../upload/UploadZone';
import NotesGrid from './NotesGrid';
import NoteViewer from '../notes/NoteViewer';

export default function NotesPage() {
  const [notes, setNotes] = useState<Note[]>([]);
  const [selectedNote, setSelectedNote] = useState<Note | null>(null);

  const handleUpload = (uploaded: Note[]) => {
    setNotes(prev => [...prev, ...uploaded]);
  };

  const handleDelete = (id: string) => {
    setNotes(prev => prev.filter(n => n.id !== id));
  };

  return (
    <div className="p-6">
      <UploadZone onUpload={handleUpload} />

      <div className="mt-6">
        <NotesGrid
          notes={notes}
          onSelectNote={setSelectedNote}
          onDeleteNote={handleDelete}
        />
      </div>

      {selectedNote && (
        <NoteViewer
          note={selectedNote}
          onClose={() => setSelectedNote(null)}
        />
      )}
    </div>
  );
}