import React from 'react';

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

export default ZohoSyncStatus;
