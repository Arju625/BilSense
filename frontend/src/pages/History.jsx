import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { listReceipts } from '../services/api';
import { ConfidenceBadge, ZohoSyncStatus } from '../components/ConfidenceBadge';
import { FileText, Search, Filter, ArrowRight } from 'lucide-react';

export default function History() {
  const navigate = useNavigate();
  const [receipts, setReceipts] = useState([]);
  const [filterStatus, setFilterStatus] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchHistory();
  }, [filterStatus]);

  const fetchHistory = async () => {
    setLoading(true);
    try {
      const res = await listReceipts({ status: filterStatus || undefined, limit: 100 });
      setReceipts(res.receipts || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const filteredReceipts = receipts.filter((r) => {
    if (!searchQuery) return true;
    const q = searchQuery.toLowerCase();
    return (
      (r.original_filename && r.original_filename.toLowerCase().includes(q)) ||
      (r.vendor_name && r.vendor_name.toLowerCase().includes(q))
    );
  });

  return (
    <div className="space-y-6">
      {/* Header & Controls */}
      <div className="glass-panel p-6 rounded-3xl border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-100">Receipt Processing History</h2>
          <p className="text-xs text-slate-400 mt-1">Audit log of all uploaded bills, extractions & Zoho sync status</p>
        </div>

        <div className="flex items-center space-x-3">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search filename or vendor..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-slate-900 border border-slate-800 rounded-xl pl-9 pr-4 py-2 text-xs text-slate-200 focus:outline-none focus:border-sky-500 w-56"
            />
          </div>

          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-sky-500"
          >
            <option value="">All Statuses</option>
            <option value="uploaded">Uploaded</option>
            <option value="preprocessed">Preprocessed</option>
            <option value="processed">Processed (Auto)</option>
            <option value="review_required">Review Required</option>
            <option value="approved">Approved</option>
            <option value="synced_zoho">Synced to Zoho</option>
          </select>
        </div>
      </div>

      {/* Receipts Table */}
      <div className="glass-card rounded-2xl border border-slate-800 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/80 text-slate-400 uppercase text-[10px] border-b border-slate-800">
              <tr>
                <th className="px-4 py-3">Receipt File</th>
                <th className="px-4 py-3">Vendor</th>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3 text-right">Total Amount</th>
                <th className="px-4 py-3">Difficulty</th>
                <th className="px-4 py-3">Confidence</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-200">
              {loading ? (
                <tr>
                  <td colSpan={8} className="px-4 py-8 text-center text-slate-400">Loading history...</td>
                </tr>
              ) : filteredReceipts.length > 0 ? (
                filteredReceipts.map((r) => (
                  <tr key={r.id} className="hover:bg-slate-800/40 transition-all">
                    <td className="px-4 py-3 font-medium text-slate-100 flex items-center space-x-2">
                      <FileText className="w-4 h-4 text-sky-400 shrink-0" />
                      <span className="truncate max-w-[140px]">{r.original_filename}</span>
                    </td>
                    <td className="px-4 py-3 font-semibold text-slate-200">{r.vendor_name || 'N/A'}</td>
                    <td className="px-4 py-3 text-slate-400">{r.invoice_date || 'N/A'}</td>
                    <td className="px-4 py-3 text-right font-mono font-bold text-sky-400">
                      {r.total_amount ? `₹${r.total_amount.toFixed(2)}` : 'N/A'}
                    </td>
                    <td className="px-4 py-3 uppercase text-[10px] font-semibold text-amber-400">
                      {r.difficulty || 'medium'}
                    </td>
                    <td className="px-4 py-3">
                      <ConfidenceBadge level={r.confidence_level} score={r.confidence_score} />
                    </td>
                    <td className="px-4 py-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${r.status === 'processed' || r.status === 'approved' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : r.status === 'synced_zoho' ? 'bg-sky-500/10 text-sky-400 border border-sky-500/20' : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'}`}>
                        {r.status.replace('_', ' ')}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={() => navigate(`/review?id=${r.id}`)}
                        className="px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg text-[11px] font-medium transition-all"
                      >
                        Inspect
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={8} className="px-4 py-8 text-center text-slate-500">No receipts found matching filters.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
