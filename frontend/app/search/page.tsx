'use client';

import { useState } from 'react';
import { semanticSearch, searchNotes } from '../lib/api';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

type SearchMode = 'semantic' | 'keyword';

interface SemanticResult {
  note_id: string;
  title: string;
  chunk_content: string;
  similarity_score: number;
  file_type: string;
  tags: string[];
}

interface KeywordResult {
  id: string;
  title: string;
  content: string;
  file_type: string;
  tags: string[];
}

export default function SearchPage() {
  const [mode, setMode] = useState<SearchMode>('semantic');
  const [query, setQuery] = useState('');
  const [tagFilter, setTagFilter] = useState('');
  const [activeTags, setActiveTags] = useState<string[]>([]);
  const [semanticResults, setSemanticResults] = useState<SemanticResult[]>([]);
  const [keywordResults, setKeywordResults] = useState<KeywordResult[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);

  const addTagFilter = (value: string) => {
    const t = value.trim().toLowerCase();
    if (t && !activeTags.includes(t)) setActiveTags(prev => [...prev, t]);
    setTagFilter('');
  };

  const removeTagFilter = (tag: string) => setActiveTags(prev => prev.filter(t => t !== tag));

  const handleSearch = async () => {
    if (!query.trim()) return;
    setIsLoading(true);
    setHasSearched(true);
    try {
      if (mode === 'semantic') {
        const data = await semanticSearch(query, 5, activeTags);
        setSemanticResults(data.results ?? []);
      } else {
        const data = await searchNotes(query, activeTags);
        setKeywordResults(Array.isArray(data) ? data : []);
      }
    } catch (err) {
      console.error('Search failed:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return 'bg-green-100 dark:bg-green-900/40 text-green-700 dark:text-green-400';
    if (score >= 0.6) return 'bg-yellow-100 dark:bg-yellow-900/40 text-yellow-700 dark:text-yellow-400';
    return 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400';
  };

  const getFileIcon = (type: string) => ({ md: '📝', txt: '📄', pdf: '📕' }[type] ?? '📄');

  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent mb-4">
          Search Notes
        </h1>
        <p className="text-gray-600 dark:text-gray-400">Find knowledge across your uploaded notes</p>
      </div>

      <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl p-8 shadow-xl border border-white/20 dark:border-gray-700/30 space-y-5">
        <div className="flex bg-gray-100 dark:bg-gray-700 rounded-xl p-1 w-fit">
          {(['semantic', 'keyword'] as SearchMode[]).map(m => (
            <button
              key={m}
              onClick={() => setMode(m)}
              className={`px-5 py-2 rounded-lg text-sm font-medium transition-all capitalize ${
                mode === m
                  ? 'bg-white dark:bg-gray-600 shadow text-blue-700 dark:text-blue-300'
                  : 'text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200'
              }`}
            >
              {m === 'semantic' ? '🧠 Semantic' : '🔤 Keyword'}
            </button>
          ))}
        </div>

        <div className="flex gap-3">
          <input
            type="text"
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSearch()}
            placeholder={mode === 'semantic' ? 'Ask a question or describe a topic…' : 'Search by keyword…'}
            className="flex-1 px-4 py-3 border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500"
          />
          <button
            onClick={handleSearch}
            disabled={isLoading || !query.trim()}
            className="px-6 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl hover:shadow-lg disabled:opacity-50 transition-all font-medium"
          >
            {isLoading ? 'Searching…' : 'Search'}
          </button>
        </div>

        <div>
          <label className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide block mb-2">
            Filter by tags (optional)
          </label>
          <div className="flex flex-wrap gap-2 items-center p-3 bg-gray-50 dark:bg-gray-700 rounded-xl border border-gray-200 dark:border-gray-600 min-h-[44px] focus-within:border-blue-400 focus-within:ring-2 focus-within:ring-blue-100 transition-all">
            {activeTags.map(tag => (
              <span key={tag} className="flex items-center px-2.5 py-1 bg-blue-100 dark:bg-blue-900/50 text-blue-700 dark:text-blue-300 rounded-full text-xs font-medium">
                <span>#{tag}</span>
                <button onClick={() => removeTagFilter(tag)} className="ml-1.5 text-blue-400 hover:text-blue-800 dark:hover:text-blue-200">×</button>
              </span>
            ))}
            <input
              type="text"
              value={tagFilter}
              onChange={e => setTagFilter(e.target.value)}
              onKeyDown={e => {
                if (e.key === 'Enter' || e.key === ',') { e.preventDefault(); addTagFilter(tagFilter); }
                if (e.key === 'Backspace' && !tagFilter && activeTags.length > 0) removeTagFilter(activeTags[activeTags.length - 1]);
              }}
              onBlur={() => tagFilter.trim() && addTagFilter(tagFilter)}
              placeholder={activeTags.length === 0 ? 'Add tag filter…' : ''}
              className="flex-1 min-w-[120px] bg-transparent outline-none text-sm text-gray-700 dark:text-gray-300 placeholder-gray-400"
            />
          </div>
          {activeTags.length > 0 && (
            <p className="text-xs text-gray-400 mt-1">Only notes with all selected tags will appear</p>
          )}
        </div>
      </div>

      {hasSearched && !isLoading && (
        <div className="space-y-4">
          {mode === 'semantic' && (
            semanticResults.length === 0 ? (
              <div className="text-center py-12 bg-white/80 dark:bg-gray-800/80 rounded-2xl shadow">
                <p className="text-gray-500 dark:text-gray-400">No results found{activeTags.length > 0 ? ' for selected tags' : ''}</p>
              </div>
            ) : (
              semanticResults.map((r, i) => (
                <div key={i} className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl p-6 shadow border border-white/20 dark:border-gray-700/30">
                  <div className="flex justify-between items-start mb-3">
                    <div className="flex items-center space-x-2">
                      <span>{getFileIcon(r.file_type)}</span>
                      <span className="font-semibold text-gray-900 dark:text-white">{r.title}</span>
                    </div>
                    <div className="flex items-center gap-2 flex-wrap justify-end">
                      {r.tags?.map(tag => (
                        <span key={tag} className="px-2 py-0.5 bg-blue-50 dark:bg-blue-900/40 text-blue-600 dark:text-blue-400 rounded-full text-xs">#{tag}</span>
                      ))}
                      <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${getScoreColor(r.similarity_score)}`}>
                        {Math.round(r.similarity_score * 100)}% match
                      </span>
                      {r.file_type === 'pdf' && (
                        <a href={`${API_BASE}/notes/${r.note_id}/file`} target="_blank" rel="noopener noreferrer"
                          className="px-3 py-1 bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 hover:bg-red-100 dark:hover:bg-red-900/50 rounded-full text-xs font-medium transition-colors flex items-center space-x-1">
                          <span>📄</span><span>Open PDF</span>
                        </a>
                      )}
                    </div>
                  </div>
                  <p className="text-gray-700 dark:text-gray-300 text-sm leading-relaxed bg-gray-50 dark:bg-gray-700 rounded-xl p-4">
                    {r.chunk_content}
                  </p>
                </div>
              ))
            )
          )}

          {mode === 'keyword' && (
            keywordResults.length === 0 ? (
              <div className="text-center py-12 bg-white/80 dark:bg-gray-800/80 rounded-2xl shadow">
                <p className="text-gray-500 dark:text-gray-400">No results found{activeTags.length > 0 ? ' for selected tags' : ''}</p>
              </div>
            ) : (
              keywordResults.map(note => (
                <div key={note.id} className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl p-6 shadow border border-white/20 dark:border-gray-700/30">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span>{getFileIcon(note.file_type)}</span>
                      <span className="font-semibold text-gray-900 dark:text-white">{note.title}</span>
                      {note.tags?.map(tag => (
                        <span key={tag} className="px-2 py-0.5 bg-blue-50 dark:bg-blue-900/40 text-blue-600 dark:text-blue-400 rounded-full text-xs">#{tag}</span>
                      ))}
                    </div>
                    {note.file_type === 'pdf' && (
                      <a href={`${API_BASE}/notes/${note.id}/file`} target="_blank" rel="noopener noreferrer"
                        className="px-3 py-1 bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 hover:bg-red-100 dark:hover:bg-red-900/50 rounded-full text-xs font-medium transition-colors flex items-center space-x-1">
                        <span>📄</span><span>Open PDF</span>
                      </a>
                    )}
                  </div>
                  <p className="text-gray-700 dark:text-gray-300 text-sm leading-relaxed line-clamp-4">
                    {note.content.substring(0, 300)}{note.content.length > 300 ? '…' : ''}
                  </p>
                </div>
              ))
            )
          )}
        </div>
      )}
    </div>
  );
}