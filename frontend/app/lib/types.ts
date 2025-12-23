export interface Note {
  id: string;
  title: string;
  content: string;
  fileType: 'md' | 'txt' | 'pdf';
  uploadDate: Date;
  size: number;
  tags?: string[];
}

export interface NoteMetadata {
  id: string;
  title: string;
  fileType: string;
  uploadDate: Date;
  size: number;
}

export type ViewMode = 'grid' | 'list';
export type SortOption = 'date' | 'title' | 'size';