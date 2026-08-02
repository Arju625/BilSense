import React, { useState } from 'react';
import { Check, X, Edit3, Save } from 'lucide-react';

export function ReviewPanel({ extractionData, onSubmitReview }) {
  const [formData, setFormData] = useState(extractionData || {
    vendor: { name: '', address: '', phone: '', gstin: '' },
    invoice: { number: '', date: '' },
    financials: { subtotal: 0, discount: 0, cgst: 0, sgst: 0, igst: 0, total: 0 },
    payment: { method: '' },
    items: []
  });

  const [notes, setNotes] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleFieldChange = (section, field, value) => {
    setFormData((prev) => ({
      ...prev,
      [section]: {
        ...prev[section],
        [field]: value
      }
    }));
  };

  const handleAction = async (action) => {
    setSubmitting(true);
    try {
      if (onSubmitReview) {
        await onSubmitReview({
          modified_data: formData,
          review_notes: notes,
          action: action
        });
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="glass-card p-6 rounded-2xl border border-slate-800 space-y-5 text-xs">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <h4 className="font-bold text-slate-200 flex items-center space-x-2">
          <Edit3 className="w-4 h-4 text-sky-400" />
          <span>Human Review & Field Editing</span>
        </h4>
        <span className="text-[11px] text-slate-400">Record all field modifications</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Vendor */}
        <div className="space-y-3 bg-slate-900/60 p-4 rounded-xl border border-slate-800">
          <h5 className="font-semibold text-sky-400 uppercase text-[10px]">Vendor Info</h5>
          <div>
            <label className="block text-slate-400 mb-1">Vendor Name</label>
            <input
              type="text"
              value={formData.vendor?.name || ''}
              onChange={(e) => handleFieldChange('vendor', 'name', e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 text-slate-100 focus:border-sky-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-slate-400 mb-1">GSTIN</label>
            <input
              type="text"
              value={formData.vendor?.gstin || ''}
              onChange={(e) => handleFieldChange('vendor', 'gstin', e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 font-mono text-emerald-400 focus:border-sky-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Invoice */}
        <div className="space-y-3 bg-slate-900/60 p-4 rounded-xl border border-slate-800">
          <h5 className="font-semibold text-indigo-400 uppercase text-[10px]">Invoice Info</h5>
          <div>
            <label className="block text-slate-400 mb-1">Invoice Number</label>
            <input
              type="text"
              value={formData.invoice?.number || ''}
              onChange={(e) => handleFieldChange('invoice', 'number', e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 font-mono text-slate-100 focus:border-sky-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-slate-400 mb-1">Date (YYYY-MM-DD)</label>
            <input
              type="text"
              value={formData.invoice?.date || ''}
              onChange={(e) => handleFieldChange('invoice', 'date', e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 text-slate-100 focus:border-sky-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Financials */}
        <div className="space-y-3 bg-slate-900/60 p-4 rounded-xl border border-slate-800 md:col-span-2">
          <h5 className="font-semibold text-emerald-400 uppercase text-[10px]">Financial Summary</h5>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <div>
              <label className="block text-slate-400 mb-1">Subtotal (₹)</label>
              <input
                type="number"
                step="0.01"
                value={formData.financials?.subtotal ?? 0}
                onChange={(e) => handleFieldChange('financials', 'subtotal', parseFloat(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 font-mono text-slate-100"
              />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">CGST (₹)</label>
              <input
                type="number"
                step="0.01"
                value={formData.financials?.cgst ?? 0}
                onChange={(e) => handleFieldChange('financials', 'cgst', parseFloat(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 font-mono text-slate-100"
              />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">SGST (₹)</label>
              <input
                type="number"
                step="0.01"
                value={formData.financials?.sgst ?? 0}
                onChange={(e) => handleFieldChange('financials', 'sgst', parseFloat(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 font-mono text-slate-100"
              />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Total (₹)</label>
              <input
                type="number"
                step="0.01"
                value={formData.financials?.total ?? 0}
                onChange={(e) => handleFieldChange('financials', 'total', parseFloat(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-1.5 font-mono text-sky-400 font-bold"
              />
            </div>
          </div>
        </div>
      </div>

      <div>
        <label className="block text-slate-400 mb-1">Review Notes / Reason for Modification</label>
        <textarea
          rows={2}
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Optional notes regarding corrections made..."
          className="w-full bg-slate-950 border border-slate-800 rounded p-2 text-slate-200 focus:border-sky-500 focus:outline-none"
        />
      </div>

      <div className="flex items-center justify-end space-x-3 pt-3 border-t border-slate-800">
        <button
          onClick={() => handleAction('reject')}
          disabled={submitting}
          className="px-4 py-2 rounded-xl text-rose-400 bg-rose-500/10 hover:bg-rose-500/20 border border-rose-500/20 transition-all font-semibold flex items-center space-x-1.5"
        >
          <X className="w-4 h-4" />
          <span>Reject Receipt</span>
        </button>

        <button
          onClick={() => handleAction('approve')}
          disabled={submitting}
          className="px-6 py-2 rounded-xl text-white bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 shadow-lg shadow-sky-500/20 transition-all font-semibold flex items-center space-x-1.5"
        >
          <Check className="w-4 h-4" />
          <span>Approve & Save Changes</span>
        </button>
      </div>
    </div>
  );
}
