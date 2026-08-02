import React from 'react';

export function ValidationResults({ validation }) {
  if (!validation) return null;

  return (
    <div className="glass-card p-4 rounded-xl border border-slate-800 space-y-3 text-xs">
      <div className="flex items-center justify-between">
        <h4 className="font-bold text-slate-300 uppercase tracking-wider text-[11px]">Financial & Format Validation</h4>
        <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${validation.status === 'valid' ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' : 'bg-amber-500/20 text-amber-400 border border-amber-500/30'}`}>
          {validation.status}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-2 text-[11px]">
        <div className="p-2 rounded bg-slate-900/60 border border-slate-800">
          <span className="text-slate-400 block">Arithmetic Check</span>
          <span className={`font-semibold ${validation.arithmetic_valid ? 'text-emerald-400' : 'text-rose-400'}`}>
            {validation.arithmetic_valid ? 'PASSED (Items & Taxes match)' : 'WARNINGS FOUND'}
          </span>
        </div>
        <div className="p-2 rounded bg-slate-900/60 border border-slate-800">
          <span className="text-slate-400 block">GSTIN Format Check</span>
          <span className={`font-semibold ${validation.gstin_format_valid ? 'text-emerald-400' : 'text-amber-400'}`}>
            {validation.gstin_format_valid ? 'FORMAT VALID (15-Char GSTIN)' : 'UNVERIFIED / MISSING'}
          </span>
        </div>
      </div>

      {validation.warnings && validation.warnings.length > 0 && (
        <div className="bg-amber-500/10 p-3 rounded-lg border border-amber-500/20 space-y-1">
          <span className="font-semibold text-amber-400 block text-[11px]">Validation Warnings:</span>
          <ul className="list-disc list-inside text-amber-300/90 text-[10px] space-y-0.5">
            {validation.warnings.map((w, idx) => (
              <li key={idx}>{w}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default ValidationResults;
