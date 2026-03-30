'use client';

import { useState, useEffect } from 'react';
import { getConfig, updateConfig, reprocessAllNotes } from '../lib/api';

type Status = 'idle' | 'saving' | 'reprocessing' | 'done' | 'error';

export default function SettingsPage() {
  const [chunkSize, setChunkSize] = useState(500);
  const [overlap, setOverlap] = useState(50);
  const [isLoading, setIsLoading] = useState(true);
  const [status, setStatus] = useState<Status>('idle');
  const [statusMessage, setStatusMessage] = useState('');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getConfig()
      .then(cfg => { setChunkSize(cfg.chunk_size); setOverlap(cfg.overlap); })
      .catch(() => setError('Failed to load config'))
      .finally(() => setIsLoading(false));
  }, []);

  const handleSave = async () => {
    if (overlap >= chunkSize) {
      setError('Overlap must be less than chunk size');
      return;
    }
    setError(null);
    setStatus('saving');
    setStatusMessage('Saving settings…');

    try {
      await updateConfig(chunkSize, overlap);
      setStatus('reprocessing');
      setStatusMessage('Re-embedding all notes with new config… this may take a while.');
      const result = await reprocessAllNotes();
      setStatus('done');
      setStatusMessage(`Done — ${result.processed} of ${result.total} notes reprocessed.`);
      setTimeout(() => { setStatus('idle'); setStatusMessage(''); }, 5000);
    } catch {
      setStatus('error');
      setError('Something went wrong. Check the backend is running.');
    }
  };

  const estimatedChunks = () => {
    if (chunkSize <= overlap) return '—';
    return Math.ceil(6000 / (chunkSize - overlap));
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-[60vh]">
        <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  const isBusy = status === 'saving' || status === 'reprocessing';

  return (
    <div className="max-w-2xl mx-auto space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent mb-4">
          Settings
        </h1>
        <p className="text-gray-600 dark:text-gray-400">Configure how your notes are processed</p>
      </div>

      <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-2xl p-8 shadow-xl border border-white/20 dark:border-gray-700/30 space-y-8">
        <div>
          <h2 className="text-lg font-bold text-gray-900 dark:text-white mb-1">Chunking Configuration</h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mb-6">
            Controls how uploaded documents are split before embedding. Saving will automatically re-embed all existing notes.
          </p>

          <div className="space-y-6">
            <div>
              <div className="flex justify-between items-center mb-2">
                <label className="text-sm font-semibold text-gray-700 dark:text-gray-300">Chunk Size</label>
                <span className="text-sm font-mono bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 px-2.5 py-0.5 rounded-lg">{chunkSize} chars</span>
              </div>
              <input
                type="range" min={100} max={2000} step={50} value={chunkSize}
                onChange={e => setChunkSize(Number(e.target.value))}
                disabled={isBusy}
                className="w-full accent-blue-600 disabled:opacity-50"
              />
              <div className="flex justify-between text-xs text-gray-400 mt-1">
                <span>100 — precise</span>
                <span>2000 — broad</span>
              </div>
              <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                Smaller chunks return more precise search results. Larger chunks capture more context but may include irrelevant text.
              </p>
            </div>

            <div>
              <div className="flex justify-between items-center mb-2">
                <label className="text-sm font-semibold text-gray-700 dark:text-gray-300">Overlap</label>
                <span className="text-sm font-mono bg-purple-50 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300 px-2.5 py-0.5 rounded-lg">{overlap} chars</span>
              </div>
              <input
                type="range" min={0} max={Math.min(200, chunkSize - 50)} step={10} value={overlap}
                onChange={e => setOverlap(Number(e.target.value))}
                disabled={isBusy}
                className="w-full accent-purple-600 disabled:opacity-50"
              />
              <div className="flex justify-between text-xs text-gray-400 mt-1">
                <span>0 — no overlap</span>
                <span>{Math.min(200, chunkSize - 50)} — max</span>
              </div>
              <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                Overlap repeats the last N characters of each chunk at the start of the next, preventing sentences from being cut at boundaries.
              </p>
            </div>
          </div>
        </div>

        <div className="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-4 space-y-2">
          <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide">Preview</p>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-gray-500 dark:text-gray-400">Effective step</span>
              <p className="font-semibold text-gray-900 dark:text-white">{chunkSize - overlap} chars</p>
            </div>
            <div>
              <span className="text-gray-500 dark:text-gray-400">~1000 word doc</span>
              <p className="font-semibold text-gray-900 dark:text-white">~{estimatedChunks()} chunks</p>
            </div>
          </div>
        </div>

        {status === 'reprocessing' && (
          <div className="flex items-start space-x-3 p-4 bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-700 rounded-xl">
            <div className="w-4 h-4 border-2 border-amber-500 border-t-transparent rounded-full animate-spin flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-sm font-semibold text-amber-800 dark:text-amber-300">Re-embedding all notes</p>
              <p className="text-xs text-amber-700 dark:text-amber-400 mt-0.5">This may take a while depending on the number of notes. Do not close the page.</p>
            </div>
          </div>
        )}

        {status === 'done' && (
          <div className="p-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-700 rounded-xl text-green-800 dark:text-green-300 text-sm font-medium">
            ✓ {statusMessage}
          </div>
        )}

        {error && (
          <div className="p-3 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-700 rounded-xl text-red-700 dark:text-red-400 text-sm">
            {error}
          </div>
        )}

        <div className="flex items-center justify-between pt-2">
          <p className="text-xs text-gray-400">Saving will re-embed all existing notes with the new config.</p>
          <button
            onClick={handleSave}
            disabled={isBusy || overlap >= chunkSize}
            className="px-6 py-2.5 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl hover:shadow-lg transform hover:scale-105 transition-all duration-200 font-medium disabled:opacity-50 disabled:transform-none flex items-center space-x-2"
          >
            {isBusy && <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />}
            <span>{status === 'saving' ? 'Saving…' : status === 'reprocessing' ? 'Processing…' : 'Save & Reprocess'}</span>
          </button>
        </div>
      </div>
    </div>
  );
}