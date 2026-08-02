import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import StatsCard from '../components/StatsCard';
import { ConfidenceBadge, ZohoSyncStatus } from '../components/ConfidenceBadge';
import { getAnalytics, listReceipts } from '../services/api';
import {
  FileText,
  CheckCircle2,
  AlertTriangle,
  RefreshCw,
  Clock,
  DollarSign,
  TrendingUp,
  ArrowRight,
  UploadCloud
} from 'lucide-react';

export default function Dashboard() {
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [recentReceipts, setRecentReceipts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const [analyticsRes, receiptsRes] = await Promise.all([
        getAnalytics(),
        listReceipts({ limit: 5 })
      ]);
      setStats(analyticsRes.summary);
      setRecentReceipts(receiptsRes.receipts || []);
    } catch (err) {
      console.error("Failed to load dashboard data", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 glass-panel p-6 rounded-3xl border border-slate-800">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center space-x-2">
            <span>BillSense AI Executive Dashboard</span>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-sky-500/10 text-sky-400 border border-sky-500/20">
              Indian Receipt Intelligence
            </span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Real-time benchmarking across Gemini, OpenAI, Claude with automated field consensus & Zoho Books sync.
          </p>
        </div>
        <button
          onClick={() => navigate('/upload')}
          className="bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white text-xs font-semibold px-5 py-2.5 rounded-xl shadow-lg shadow-sky-500/20 transition-all flex items-center space-x-2 shrink-0"
        >
          <UploadCloud className="w-4 h-4" />
          <span>Upload Receipt Image</span>
        </button>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard
          title="Total Receipts"
          value={stats?.total_receipts ?? 0}
          subtitle="All processed & pending"
          icon={FileText}
          color="sky"
          trend="+12%"
        />
        <StatsCard
          title="Auto-Approved"
          value={stats?.processed ?? 0}
          subtitle="High confidence consensus"
          icon={CheckCircle2}
          color="emerald"
          trend="+9.4%"
        />
        <StatsCard
          title="Review Required"
          value={stats?.review_required ?? 0}
          subtitle="Uncertain fields or low score"
          icon={AlertTriangle}
          color="amber"
        />
        <StatsCard
          title="Zoho Books Synced"
          value={stats?.zoho_synced ?? 0}
          subtitle="Accounting expenses created"
          icon={RefreshCw}
          color="indigo"
        />
      </div>

      {/* Secondary Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatsCard
          title="Average Confidence"
          value={`${Math.round((stats?.average_confidence ?? 0.88) * 100)}%`}
          subtitle="Across 3-LLM field consensus"
          icon={TrendingUp}
          color="purple"
        />
        <StatsCard
          title="Average Latency"
          value={`${stats?.average_latency_ms ?? 340} ms`}
          subtitle="Parallel model execution"
          icon={Clock}
          color="sky"
        />
        <StatsCard
          title="Total API Expense"
          value={`$${(stats?.total_api_cost ?? 0.0084).toFixed(4)}`}
          subtitle="Estimated token cost"
          icon={DollarSign}
          color="emerald"
        />
      </div>

      {/* Recent Receipts Table */}
      <div className="glass-card rounded-2xl border border-slate-800 p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-slate-200">Recent Receipt Extractions</h3>
            <p className="text-[11px] text-slate-400">Latest handwritten bills processed by BillSense AI</p>
          </div>
          <button
            onClick={() => navigate('/history')}
            className="text-xs text-sky-400 hover:text-sky-300 flex items-center space-x-1 font-medium"
          >
            <span>View All</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 text-slate-400 uppercase text-[10px] border-b border-slate-800">
              <tr>
                <th className="px-4 py-3">Receipt File</th>
                <th className="px-4 py-3">Vendor</th>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3 text-right">Amount</th>
                <th className="px-4 py-3">Confidence</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-200">
              {recentReceipts.length > 0 ? (
                recentReceipts.map((r) => (
                  <tr key={r.id} className="hover:bg-slate-800/40 transition-all">
                    <td className="px-4 py-3 font-medium text-slate-100 flex items-center space-x-2">
                      <FileText className="w-4 h-4 text-sky-400 shrink-0" />
                      <span className="truncate max-w-[150px]">{r.original_filename}</span>
                    </td>
                    <td className="px-4 py-3 font-semibold text-slate-200">{r.vendor_name || 'Processing...'}</td>
                    <td className="px-4 py-3 text-slate-400">{r.invoice_date || 'N/A'}</td>
                    <td className="px-4 py-3 text-right font-mono font-bold text-sky-400">
                      {r.total_amount ? `₹${r.total_amount.toFixed(2)}` : 'N/A'}
                    </td>
                    <td className="px-4 py-3">
                      <ConfidenceBadge level={r.confidence_level} score={r.confidence_score} />
                    </td>
                    <td className="px-4 py-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${r.status === 'processed' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'}`}>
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
                  <td colSpan={7} className="px-4 py-8 text-center text-slate-500">
                    No receipts uploaded yet. Click 'Upload Receipt Image' to test extraction!
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
