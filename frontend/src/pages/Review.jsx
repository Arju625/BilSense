import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { getReceiptResult, getReceiptDetail, submitReview, syncToZoho } from '../services/api';
import { ReceiptPreview } from '../components/ReceiptPreview';
import { ExtractionTable } from '../components/ExtractionTable';
import { ModelComparison } from '../components/ModelComparison';
import { ValidationResults } from '../components/ValidationResults';
import { ConfidenceBadge, ZohoSyncStatus } from '../components/ConfidenceBadge';
import { ReviewPanel } from '../components/ReviewPanel';
import { RefreshCw, CheckCircle, ShieldAlert } from 'lucide-react';

export default function Review() {
  const [searchParams] = useSearchParams();
  const receiptId = searchParams.get('id');

  const [receiptData, setReceiptData] = useState(null);
  const [detailData, setDetailData] = useState(null);
  const [mode, setMode] = useState('view'); // view or edit
  const [syncingZoho, setSyncingZoho] = useState(false);
  const [zohoMessage, setZohoMessage] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (receiptId) {
      loadData();
    } else {
      setLoading(false);
    }
  }, [receiptId]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [res, det] = await Promise.all([
        getReceiptResult(receiptId),
        getReceiptDetail(receiptId)
      ]);
      setReceiptData(res);
      setDetailData(det);
    } catch (err) {
      console.error("Failed to load receipt result", err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitReview = async (reviewSubmission) => {
    try {
      await submitReview(receiptId, reviewSubmission);
      await loadData();
      setMode('view');
    } catch (err) {
      alert("Failed to submit review");
    }
  };

  const handleZohoSync = async (type = 'expense') => {
    setSyncingZoho(true);
    try {
      const res = await syncToZoho(receiptId, type);
      setZohoMessage(`Synced successfully to Zoho Books! (Entity ID: ${res.zoho_entity_id})`);
      await loadData();
    } catch (err) {
      setZohoMessage("Zoho sync failed or credentials not configured.");
    } finally {
      setSyncingZoho(false);
    }
  };

  if (loading) {
    return (
      <div className="p-12 text-center text-slate-400">
        <div className="w-8 h-8 border-4 border-sky-500 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
        <p>Loading receipt review data...</p>
      </div>
    );
  }

  if (!receiptId || !receiptData) {
    return (
      <div className="glass-panel p-12 rounded-3xl text-center space-y-3">
        <ShieldAlert className="w-12 h-12 text-amber-400 mx-auto" />
        <h3 className="text-lg font-bold text-slate-200">No Receipt Selected for Review</h3>
        <p className="text-xs text-slate-400">Please select a receipt from Dashboard or History page to review extracted fields.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="glass-panel p-6 rounded-3xl border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-3">
            <h2 className="text-xl font-bold text-slate-100">Receipt Verification & Accounting Sync</h2>
            <ConfidenceBadge level={receiptData.confidence_level} score={receiptData.confidence_score} />
            <ZohoSyncStatus status={detailData?.status} />
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Status: <span className="uppercase font-semibold text-sky-400">{receiptData.status}</span> | Difficulty: <span className="uppercase font-semibold text-amber-400">{receiptData.difficulty}</span>
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => setMode(mode === 'view' ? 'edit' : 'view')}
            className="px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-all"
          >
            {mode === 'view' ? 'Edit Extraction Fields' : 'Cancel Edit'}
          </button>

          <button
            onClick={() => handleZohoSync('expense')}
            disabled={syncingZoho}
            className="bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white text-xs font-semibold px-5 py-2 rounded-xl shadow-lg shadow-sky-500/20 transition-all flex items-center space-x-2"
          >
            <RefreshCw className={`w-4 h-4 ${syncingZoho ? 'animate-spin' : ''}`} />
            <span>Sync to Zoho Books</span>
          </button>
        </div>
      </div>

      {zohoMessage && (
        <div className="bg-sky-500/10 border border-sky-500/30 text-sky-300 p-3 rounded-xl text-xs font-medium flex items-center space-x-2">
          <CheckCircle className="w-4 h-4 text-sky-400 shrink-0" />
          <span>{zohoMessage}</span>
        </div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Image Preview */}
        <div className="lg:col-span-1 space-y-4">
          <ReceiptPreview
            originalUrl={detailData?.storage_path}
            preprocessedUrl={detailData?.preprocessed_path}
            metrics={{
              quality_score: receiptData.quality_score,
              difficulty: receiptData.difficulty
            }}
          />

          <ValidationResults validation={receiptData.validation_results} />
        </div>

        {/* Right: Data / Form & Model Comparison */}
        <div className="lg:col-span-2 space-y-6">
          {mode === 'edit' ? (
            <ReviewPanel
              extractionData={receiptData.final_extraction}
              onSubmitReview={handleSubmitReview}
            />
          ) : (
            <div className="glass-card p-6 rounded-2xl border border-slate-800 space-y-6">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <h3 className="text-sm font-bold text-slate-200">Consensus Extraction Summary</h3>
                <span className="text-[11px] text-slate-400">
                  Consensus Agreement: {Math.round((receiptData.consensus_details?.overall_agreement_ratio || 0.8) * 100)}%
                </span>
              </div>

              <ExtractionTable data={receiptData.final_extraction} />
            </div>
          )}

          <ModelComparison predictions={receiptData.model_predictions} />
        </div>
      </div>
    </div>
  );
}
