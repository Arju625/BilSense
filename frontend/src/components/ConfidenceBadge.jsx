import React from 'react';
import { ShieldCheck, ShieldAlert, ShieldX } from 'lucide-react';

export function ConfidenceBadge({ level, score }) {
  if (level === 'HIGH' || score >= 0.85) {
    return (
      <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
        <ShieldCheck className="w-3.5 h-3.5" />
        <span>HIGH ({score ? Math.round(score * 100) : 95}%)</span>
      </span>
    );
  }
  if (level === 'MEDIUM' || (score >= 0.65 && score < 0.85)) {
    return (
      <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/30">
        <ShieldAlert className="w-3.5 h-3.5" />
        <span>MEDIUM ({score ? Math.round(score * 100) : 72}%)</span>
      </span>
    );
  }
  return (
    <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/30">
      <ShieldX className="w-3.5 h-3.5" />
      <span>LOW ({score ? Math.round(score * 100) : 48}%)</span>
    </span>
  );
}

export function ZohoSyncStatus({ status }) {
  if (status === 'synced_zoho' || status === 'success') {
    return (
      <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-sky-500/10 text-sky-400 border border-sky-500/30">
        <span className="w-1.5 h-1.5 rounded-full bg-sky-400 animate-pulse"></span>
        <span>Synced to Zoho</span>
      </span>
    );
  }
  return (
    <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-slate-800 text-slate-400 border border-slate-700">
      <span>Not Synced</span>
    </span>
  );
}
