export interface Note {
  id: string;
  title: string;
  content: string;
  file_type: string;
  uploadDate: Date;
  size: number;
  tags?: string[];
}

export interface NoteMetadata {
  id: string;
  title: string;
  file_type: string;
  uploadDate: Date;
  size: number;
}

export type ViewMode = 'grid' | 'list';
export type SortOption = 'date' | 'title' | 'size';