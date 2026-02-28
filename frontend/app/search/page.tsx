'use client';

import { useState } from 'react';
import { searchNotes, semanticSearch } from '@/app/lib/api';
import { Note } from '@/app/lib/types';
import NoteViewer from '@/app/components/notes/NoteViewer';
import Link from 'next/link';

type SearchMode = 'keyword' | 'semantic';

interface SemanticResult {
  note_id: string;
  title: string;
  chunk_content: string;
  similarity_score: number;
  file_type: string;
}

export default function SearchPage() {
  const [query, setQuery] = useState('');
  const [mode, setMode] = useState<SearchMode>('semantic');
  const [isSearching, setIsSearching] = useState(false);
  const [keywordResults, setKeywordResults] = useState<Note[]>([]);
  const [semanticResults, setSemanticResults] = useState<SemanticResult[]>([]);
  const [hasSearched, setHasSearched] = useState(false);
  const [selectedNote, setSelectedNote] = useState<Note | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setIsSearching(true);
    setError(null);
    setHasSearched(true);

    try {
      if (mode === 'keyword') {
        const results = await searchNotes(query);
        setKeywordResults(results);
        setSemanticResults([]);
      } else {
        const data = await semanticSearch(query, 8);
        setSemanticResults(data.results);
        setKeywordResults([]);
      }
    } catch (err) {
      setError('Search failed. Make sure the backend is running.');
      console.error(err);
    } finally {
      setIsSearching(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') handleSearch();
  };

  const getFileIcon = (fileType: string) => {
    switch (fileType) {
      case 'md': return '📝';
      case 'pdf': return '📕';
      default: return '📄';
    }
  };

  const getFileGradient = (fileType: string) => {
    switch (fileType) {
      case 'md': return 'from-blue-500 to-indigo-500';
      case 'pdf': return 'from-red-500 to-pink-500';
      default: return 'from-green-500 to-emerald-500';
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return 'text-green-700 bg-green-100';
    if (score >= 0.6) return 'text-yellow-700 bg-yellow-100';
    return 'text-gray-700 bg-gray-100';
  };

  const totalResults = mode === 'keyword' ? keywordResults.length : semanticResults.length;

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div className="text-center">
        <div className="flex items-center justify-center space-x-3 mb-3">
          <div className="w-12 h-12 bg-gradient-to-br from-purple-500 to-pink-600 rounded-2xl flex items-center justify-center shadow-lg">
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
            Search Notes
          </h1>
        </div>
        <p className="text-gray-600">Find anything across your knowledge base</p>
      </div>

      <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-6 shadow-xl border border-white/20">
        <div className="flex items-center space-x-1 bg-gray-100 rounded-xl p-1 mb-4 w-fit">
          <button
            onClick={() => setMode('semantic')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
              mode === 'semantic'
                ? 'bg-white text-purple-700 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            🧠 Semantic Search
          </button>
          <button
            onClick={() => setMode('keyword')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
              mode === 'keyword'
                ? 'bg-white text-purple-700 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            🔤 Keyword Search
          </button>
        </div>

        <p className="text-xs text-gray-500 mb-4">
          {mode === 'semantic'
            ? '✨ Finds conceptually related content even if the exact words differ'
            : '🔤 Finds exact word matches in titles and content'}
        </p>

        <div className="flex gap-3">
          <div className="relative flex-1">
            <div className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
            <input
              type="text"
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={mode === 'semantic' ? 'What are my notes about machine learning?' : 'Search for keywords...'}
              className="w-full pl-12 pr-4 py-3.5 border-2 border-gray-200 rounded-xl focus:border-purple-400 focus:ring-2 focus:ring-purple-100 outline-none transition-all text-gray-800 placeholder-gray-400"
            />
            {query && (
              <button
                onClick={() => { setQuery(''); setHasSearched(false); }}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 p-1 rounded-lg hover:bg-gray-100 transition-colors"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            )}
          </div>
          <button
            onClick={handleSearch}
            disabled={!query.trim() || isSearching}
            className="px-6 py-3.5 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl font-medium hover:shadow-lg transform hover:scale-105 transition-all duration-200 disabled:opacity-50 disabled:transform-none disabled:cursor-not-allowed flex items-center space-x-2"
          >
            {isSearching ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Searching...</span>
              </>
            ) : (
              <span>Search</span>
            )}
          </button>
        </div>

        {error && (
          <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-xl text-red-700 text-sm">
            {error}
          </div>
        )}
      </div>

      {hasSearched && !isSearching && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-800">
              {totalResults > 0 ? (
                <>{totalResults} result{totalResults !== 1 ? 's' : ''} for <span className="text-purple-600">&quot;{query}&quot</span></>
              ) : (
                <>No results for <span className="text-purple-600">&quot;{query}&quot;</span></>
              )}
            </h2>
          </div>

          {mode === 'keyword' && keywordResults.length > 0 && (
            <div className="space-y-3">
              {keywordResults.map(note => (
                <div
                  key={note.id}
                  onClick={() => setSelectedNote(note)}
                  className="bg-white/80 backdrop-blur-sm rounded-2xl p-5 shadow-md hover:shadow-xl border border-white/20 cursor-pointer transition-all duration-200 hover:-translate-y-0.5 group"
                >
                  <div className="flex items-start space-x-4">
                    <div className={`w-10 h-10 bg-gradient-to-br ${getFileGradient(note.file_type)} rounded-xl flex items-center justify-center flex-shrink-0 group-hover:scale-110 transition-transform`}>
                      <span className="text-lg">{getFileIcon(note.file_type)}</span>
                    </div>
                    <div className="flex-1 min-w-0">
                      <h3 className="font-semibold text-gray-900 mb-1 group-hover:text-purple-700 transition-colors">{note.title}</h3>
                      <p className="text-sm text-gray-600 line-clamp-2">{note.content.substring(0, 200)}...</p>
                      <div className="flex items-center space-x-3 mt-2">
                        <span className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded-full text-xs font-medium uppercase">{note.file_type}</span>
                        <span className="text-xs text-gray-400">{new Date(note.uploadDate).toLocaleDateString()}</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {mode === 'semantic' && semanticResults.length > 0 && (
            <div className="space-y-3">
              {semanticResults.map((result, idx) => (
                <div
                  key={`${result.note_id}-${idx}`}
                  className="bg-white/80 backdrop-blur-sm rounded-2xl p-5 shadow-md hover:shadow-xl border border-white/20 transition-all duration-200 hover:-translate-y-0.5 group"
                >
                  <div className="flex items-start space-x-4">
                    <div className={`w-10 h-10 bg-gradient-to-br ${getFileGradient(result.file_type)} rounded-xl flex items-center justify-center flex-shrink-0 group-hover:scale-110 transition-transform`}>
                      <span className="text-lg">{getFileIcon(result.file_type)}</span>
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between mb-1">
                        <h3 className="font-semibold text-gray-900 group-hover:text-purple-700 transition-colors">{result.title}</h3>
                        <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ml-2 flex-shrink-0 ${getScoreColor(result.similarity_score)}`}>
                          {Math.round(result.similarity_score * 100)}% match
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 line-clamp-3 bg-purple-50 rounded-lg p-2 mt-1 border-l-2 border-purple-300">
                        {result.chunk_content}
                      </p>
                      <span className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded-full text-xs font-medium uppercase mt-2 inline-block">{result.file_type}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {totalResults === 0 && (
            <div className="text-center py-16 bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg border border-white/20">
              <div className="text-6xl mb-4 opacity-30">🔍</div>
              <h3 className="text-xl font-semibold text-gray-700 mb-2">Nothing found</h3>
              <p className="text-gray-500 mb-6">Try different keywords or switch to semantic search for broader results.</p>
              <Link href="/upload" className="inline-block px-5 py-2.5 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl hover:shadow-lg transition-all font-medium text-sm">
                Upload More Notes
              </Link>
            </div>
          )}
        </div>
      )}

      {!hasSearched && (
        <div className="text-center py-12 text-gray-400">
          <div className="text-5xl mb-4 opacity-40">🔍</div>
          <p className="text-lg">Enter a query above to search your notes</p>
        </div>
      )}

      {selectedNote && (
        <NoteViewer note={selectedNote} onClose={() => setSelectedNote(null)} />
      )}
    </div>
  );
}