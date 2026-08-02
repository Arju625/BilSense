import React from 'react';

export function ModelComparison({ predictions = [] }) {
  if (!predictions.length) return null;

  return (
    <div className="space-y-4">
      <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
        3-Vision-LLM Extraction Comparison
      </h4>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 text-xs">
        {predictions.map((p, idx) => {
          const struct = p.structured_response || {};
          const vendor = struct.vendor || {};
          const financials = struct.financials || {};
          const invoice = struct.invoice || {};

          const providerColors = {
            Gemini: 'border-sky-500/40 bg-sky-950/20 text-sky-400',
            OpenAI: 'border-emerald-500/40 bg-emerald-950/20 text-emerald-400',
            Claude: 'border-purple-500/40 bg-purple-950/20 text-purple-400',
          };

          return (
            <div key={idx} className={`glass-card p-4 rounded-xl border ${providerColors[p.provider_name] || 'border-slate-800'}`}>
              <div className="flex items-center justify-between border-b border-slate-800/80 pb-2 mb-3">
                <span className="font-bold text-sm">{p.provider_name}</span>
                <span className="text-[10px] font-mono text-slate-400">{p.latency_ms} ms | ${p.estimated_cost}</span>
              </div>
              <div className="space-y-2 text-slate-300">
                <div className="flex justify-between">
                  <span className="text-slate-500">Vendor:</span>
                  <span className="font-semibold text-slate-100">{vendor.name || 'N/A'}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">GSTIN:</span>
                  <span className="font-mono text-xs">{vendor.gstin || 'N/A'}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Invoice #:</span>
                  <span className="font-mono">{invoice.number || 'N/A'}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Date:</span>
                  <span>{invoice.date || 'N/A'}</span>
                </div>
                <div className="flex justify-between pt-2 border-t border-slate-800 font-bold">
                  <span className="text-slate-400">Total:</span>
                  <span className="font-mono text-white">₹{financials.total ? financials.total.toFixed(2) : 'N/A'}</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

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
