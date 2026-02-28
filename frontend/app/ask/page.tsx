'use client';

import { useState } from 'react';
import { askQuestion, summarizeNote, getAllNotes } from '@/app/lib/api';
import { Note } from '@/app/lib/types';
import Link from 'next/link';

interface QAResult {
  answer: string;
  sources: Array<{
    note_id: string;
    title: string;
    file_type: string;
    similarity: number;
  }>;
  confidence: number;
  chunks_used: number;
}

const EXAMPLE_QUESTIONS = [
  'What are the main topics in my notes?',
  'Summarize what I know about machine learning',
  'What did I write about project planning?',
  'Find information about deadlines or dates',
];

export default function AskPage() {
  const [question, setQuestion] = useState('');
  const [isAsking, setIsAsking] = useState(false);
  const [result, setResult] = useState<QAResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [history, setHistory] = useState<Array<{ question: string; result: QAResult }>>([]);

  const handleAsk = async (q?: string) => {
    const finalQuestion = q || question;
    if (!finalQuestion.trim()) return;

    setIsAsking(true);
    setError(null);
    setResult(null);

    try {
      const data = await askQuestion(finalQuestion, 5);
      setResult(data);
      setHistory(prev => [{ question: finalQuestion, result: data }, ...prev.slice(0, 4)]);
      if (q) setQuestion(q);
    } catch (err) {
      setError('Failed to get answer. Make sure the backend is running.');
      console.error(err);
    } finally {
      setIsAsking(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleAsk();
    }
  };

  const getConfidenceColor = (conf: number) => {
    if (conf >= 0.7) return 'text-green-700 bg-green-100 border-green-200';
    if (conf >= 0.4) return 'text-yellow-700 bg-yellow-100 border-yellow-200';
    return 'text-red-700 bg-red-100 border-red-200';
  };

  const getConfidenceLabel = (conf: number) => {
    if (conf >= 0.7) return 'High confidence';
    if (conf >= 0.4) return 'Medium confidence';
    return 'Low confidence';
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

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div className="text-center">
        <div className="flex items-center justify-center space-x-3 mb-3">
          <div className="w-12 h-12 bg-gradient-to-br from-green-500 to-emerald-600 rounded-2xl flex items-center justify-center shadow-lg">
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
          </div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-green-600 to-emerald-600 bg-clip-text text-transparent">
            Ask AI
          </h1>
        </div>
      </div>

      <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-6 shadow-xl border border-white/20">
        <label className="block text-sm font-semibold text-gray-700 mb-3">Your question</label>
        <div className="flex gap-3">
          <div className="relative flex-1">
            <textarea
              value={question}
              onChange={e => setQuestion(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask anything about your notes..."
              rows={2}
              className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-green-400 focus:ring-2 focus:ring-green-100 outline-none transition-all text-gray-800 placeholder-gray-400 resize-none"
            />
          </div>
          <button
            onClick={() => handleAsk()}
            disabled={!question.trim() || isAsking}
            className="px-6 py-3 bg-gradient-to-r from-green-500 to-emerald-600 text-white rounded-xl font-medium hover:shadow-lg transform hover:scale-105 transition-all duration-200 disabled:opacity-50 disabled:transform-none disabled:cursor-not-allowed flex items-center space-x-2 self-start mt-0"
          >
            {isAsking ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Thinking...</span>
              </>
            ) : (
              <>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                </svg>
                <span>Ask</span>
              </>
            )}
          </button>
        </div>
        <p className="text-xs text-gray-400 mt-2">Press Enter to ask, Shift+Enter for new line</p>

        {error && (
          <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-xl text-red-700 text-sm">
            {error}
          </div>
        )}

        <div className="mt-4">
          <p className="text-xs text-gray-500 mb-2 font-medium">Try asking:</p>
          <div className="flex flex-wrap gap-2">
            {EXAMPLE_QUESTIONS.map(q => (
              <button
                key={q}
                onClick={() => handleAsk(q)}
                className="px-3 py-1.5 bg-gray-50 hover:bg-green-50 border border-gray-200 hover:border-green-300 text-gray-600 hover:text-green-700 rounded-lg text-xs transition-all duration-200"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      </div>

      {isAsking && (
        <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-8 shadow-xl border border-white/20 text-center">
          <div className="flex items-center justify-center space-x-3 text-green-600 mb-3">
            <div className="w-6 h-6 border-3 border-green-500 border-t-transparent rounded-full animate-spin" />
            <span className="font-medium">Searching your notes...</span>
          </div>
          <p className="text-gray-400 text-sm">Retrieving relevant chunks and generating an answer</p>
        </div>
      )}

      {result && !isAsking && (
        <div className="space-y-4">
          <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-6 shadow-xl border border-white/20">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 bg-gradient-to-br from-green-500 to-emerald-600 rounded-lg flex items-center justify-center">
                  <span className="text-white text-sm">🤖</span>
                </div>
                <h2 className="font-bold text-gray-900">Answer</h2>
              </div>
              <div className={`flex items-center space-x-2 px-3 py-1.5 rounded-full text-xs font-semibold border ${getConfidenceColor(result.confidence)}`}>
                <span>{getConfidenceLabel(result.confidence)}</span>
                <span>({Math.round(result.confidence * 100)}%)</span>
              </div>
            </div>

            <div className="prose prose-sm max-w-none">
              <div className="whitespace-pre-wrap text-gray-700 leading-relaxed bg-gray-50 rounded-xl p-4 border border-gray-100">
                {result.answer}
              </div>
            </div>

            <div className="flex items-center space-x-4 mt-4 pt-4 border-t border-gray-100 text-xs text-gray-400">
              <span>📄 {result.chunks_used} chunks used</span>
              <span>📚 {result.sources.length} source{result.sources.length !== 1 ? 's' : ''}</span>
            </div>
          </div>

          {result.sources.length > 0 && (
            <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-6 shadow-xl border border-white/20">
              <h3 className="font-bold text-gray-900 mb-4 flex items-center space-x-2">
                <svg className="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                <span>Sources</span>
              </h3>
              <div className="space-y-2">
                {result.sources.map((source, idx) => (
                  <div key={source.note_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-xl hover:bg-gray-100 transition-colors">
                    <div className="flex items-center space-x-3">
                      <div className={`w-8 h-8 bg-gradient-to-br ${getFileGradient(source.file_type)} rounded-lg flex items-center justify-center`}>
                        <span className="text-sm">{getFileIcon(source.file_type)}</span>
                      </div>
                      <div>
                        <p className="font-medium text-gray-900 text-sm">{source.title}</p>
                        <p className="text-xs text-gray-500 uppercase">{source.file_type}</p>
                      </div>
                    </div>
                    <span className="text-xs font-semibold text-gray-500 bg-white px-2 py-1 rounded-lg border border-gray-200">
                      {Math.round(source.similarity * 100)}% relevant
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="flex justify-center">
            <button
              onClick={() => { setResult(null); setQuestion(''); }}
              className="px-5 py-2.5 bg-white border-2 border-gray-200 hover:border-green-400 text-gray-600 hover:text-green-700 rounded-xl text-sm font-medium transition-all duration-200 hover:shadow-md"
            >
              ✏️ Ask another question
            </button>
          </div>
        </div>
      )}

      {history.length > 1 && (
        <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-6 shadow-xl border border-white/20">
          <h3 className="font-bold text-gray-700 mb-3 text-sm uppercase tracking-wide">Recent Questions</h3>
          <div className="space-y-2">
            {history.slice(1).map((item, idx) => (
              <button
                key={idx}
                onClick={() => handleAsk(item.question)}
                className="w-full text-left p-3 bg-gray-50 hover:bg-green-50 rounded-xl transition-colors text-sm text-gray-700 hover:text-green-700 border border-transparent hover:border-green-200"
              >
                💬 {item.question}
              </button>
            ))}
          </div>
        </div>
      )}

      {!result && !isAsking && history.length === 0 && (
        <div className="text-center py-12 text-gray-400">
          <div className="text-5xl mb-4 opacity-40">💬</div>
          <p className="text-lg">Ask a question to get started</p>
          <p className="text-sm mt-1">
            Don&apos;t have notes yet?{' '}
            <Link href="/upload" className="text-green-600 hover:underline">Upload some first</Link>
          </p>
        </div>
      )}
    </div>
  );
}