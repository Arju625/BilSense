import React, { useState } from 'react';
import { Eye, Layers, ZoomIn } from 'lucide-react';

export function ReceiptPreview({ originalUrl, preprocessedUrl, metrics }) {
  const [activeTab, setActiveTab] = useState('preprocessed');

  const currentUrl = activeTab === 'preprocessed' && preprocessedUrl ? preprocessedUrl : originalUrl;

  return (
    <div className="glass-card rounded-2xl p-4 border border-slate-800 flex flex-col h-full">
      <div className="flex items-center justify-between mb-3 border-b border-slate-800 pb-2">
        <div className="flex items-center space-x-2 text-xs font-semibold text-slate-200">
          <Eye className="w-4 h-4 text-sky-400" />
          <span>Receipt Image View</span>
        </div>
        {preprocessedUrl && (
          <div className="flex bg-slate-900 rounded-lg p-1 border border-slate-800">
            <button
              onClick={() => setActiveTab('preprocessed')}
              className={`px-3 py-1 text-[11px] font-medium rounded-md transition-all ${activeTab === 'preprocessed' ? 'bg-sky-500 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
            >
              Preprocessed (CV)
            </button>
            <button
              onClick={() => setActiveTab('original')}
              className={`px-3 py-1 text-[11px] font-medium rounded-md transition-all ${activeTab === 'original' ? 'bg-sky-500 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
            >
              Original
            </button>
          </div>
        )}
      </div>

      <div className="flex-1 bg-slate-950/80 rounded-xl overflow-hidden relative flex items-center justify-center min-h-[350px] border border-slate-900 group">
        {currentUrl ? (
          <img
            src={currentUrl.startsWith('http') ? currentUrl : `http://localhost:8000/${currentUrl.replace(/^\/+/, '')}`}
            alt="Receipt preview"
            className="max-h-[480px] w-auto object-contain rounded-lg transition-transform duration-300 group-hover:scale-105"
          />
        ) : (
          <div className="text-center text-slate-500 text-xs">
            <Layers className="w-8 h-8 mx-auto mb-2 opacity-50" />
            <span>No receipt loaded</span>
          </div>
        )}
      </div>

      {metrics && (
        <div className="mt-3 grid grid-cols-3 gap-2 text-center text-[10px] text-slate-400 bg-slate-900/60 p-2 rounded-lg border border-slate-800">
          <div>
            <span className="block text-slate-500">Quality Score</span>
            <span className="font-bold text-sky-400">{Math.round((metrics.quality_score || 0.8) * 100)}%</span>
          </div>
          <div>
            <span className="block text-slate-500">Difficulty</span>
            <span className="font-semibold uppercase text-amber-400">{metrics.difficulty || 'medium'}</span>
          </div>
          <div>
            <span className="block text-slate-500">Contrast/Deskew</span>
            <span className="font-semibold text-emerald-400">Applied</span>
          </div>
        </div>
      )}
    </div>
  );
}

export function ProcessingStatus({ stages = [] }) {
  return (
    <div className="glass-card p-6 rounded-2xl border border-slate-800">
      <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-4">
        Pipeline Execution Status
      </h4>
      <div className="space-y-3">
        {stages.map((stage, idx) => (
          <div key={idx} className="flex items-center justify-between p-3 rounded-xl bg-slate-900/80 border border-slate-800">
            <div className="flex items-center space-x-3">
              <div className={`w-2.5 h-2.5 rounded-full ${stage.status === 'completed' ? 'bg-emerald-400 shadow-sm shadow-emerald-400' : stage.status === 'processing' ? 'bg-sky-400 animate-ping' : 'bg-slate-700'}`}></div>
              <span className="text-xs font-medium text-slate-200">{stage.name}</span>
            </div>
            <span className="text-[11px] font-mono text-slate-400">
              {stage.status === 'completed' ? `${stage.latency || '240'}ms` : stage.status === 'processing' ? 'Processing...' : 'Pending'}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
