import React from 'react';
import { CheckCircle2, AlertTriangle, HelpCircle } from 'lucide-react';

export function ExtractionTable({ data, fieldConfidence = {} }) {
  if (!data) return null;

  const vendor = data.vendor || {};
  const invoice = data.invoice || {};
  const items = data.items || [];
  const financials = data.financials || {};
  const payment = data.payment || {};

  const renderBadge = (fieldKey, defaultConf = 0.95) => {
    const info = fieldConfidence[fieldKey];
    const conf = info?.confidence ?? defaultConf;
    const isVerified = conf >= 0.80 && info?.value !== null && info?.status === 'verified';
    const isMissing = info?.value === null || info?.status === 'missing';

    if (isMissing) {
      return (
        <span className="inline-flex items-center space-x-1 px-1.5 py-0.5 rounded text-[10px] bg-slate-800 text-slate-400 border border-slate-700">
          <HelpCircle className="w-2.5 h-2.5" />
          <span>Needs verification</span>
        </span>
      );
    }

    if (isVerified) {
      return (
        <span className="inline-flex items-center space-x-1 px-1.5 py-0.5 rounded text-[10px] bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-mono">
          <CheckCircle2 className="w-2.5 h-2.5" />
          <span>{Math.round(conf * 100)}%</span>
        </span>
      );
    }

    return (
      <span className="inline-flex items-center space-x-1 px-1.5 py-0.5 rounded text-[10px] bg-amber-500/10 text-amber-400 border border-amber-500/20 font-mono">
        <AlertTriangle className="w-2.5 h-2.5" />
        <span>{Math.round(conf * 100)}% (Needs check)</span>
      </span>
    );
  };

  return (
    <div className="space-y-6 text-xs">
      {/* Vendor & Invoice Metadata Header */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800 space-y-2.5">
          <div className="flex items-center justify-between">
            <h5 className="font-bold text-sky-400 uppercase text-[10px] tracking-wider">Vendor Details</h5>
            {renderBadge('vendor.name')}
          </div>
          <div className="flex justify-between items-center border-b border-slate-800/60 pb-1.5">
            <span className="text-slate-400">Name:</span>
            <span className="font-semibold text-slate-100">{vendor.name || 'N/A'}</span>
          </div>
          <div className="flex justify-between items-center border-b border-slate-800/60 pb-1.5">
            <div className="flex items-center space-x-2">
              <span className="text-slate-400">GSTIN:</span>
              {renderBadge('vendor.gstin')}
            </div>
            <span className="font-mono text-emerald-400 font-semibold">{vendor.gstin || 'N/A'}</span>
          </div>
          <div className="flex justify-between items-center border-b border-slate-800/60 pb-1.5">
            <span className="text-slate-400">Phone:</span>
            <span className="text-slate-200">{vendor.phone || 'N/A'}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-slate-400">Address:</span>
            <span className="text-slate-300 truncate max-w-[200px]">{vendor.address || 'N/A'}</span>
          </div>
        </div>

        <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800 space-y-2.5">
          <div className="flex items-center justify-between">
            <h5 className="font-bold text-indigo-400 uppercase text-[10px] tracking-wider">Invoice Metadata</h5>
            {renderBadge('invoice.date')}
          </div>
          <div className="flex justify-between items-center border-b border-slate-800/60 pb-1.5">
            <div className="flex items-center space-x-2">
              <span className="text-slate-400">Invoice Number:</span>
              {renderBadge('invoice.number')}
            </div>
            <span className="font-mono font-semibold text-slate-100">{invoice.number || 'N/A'}</span>
          </div>
          <div className="flex justify-between items-center border-b border-slate-800/60 pb-1.5">
            <span className="text-slate-400">Invoice Date:</span>
            <span className="font-semibold text-slate-200">{invoice.date || 'N/A'}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-slate-400">Payment Method:</span>
            <span className="font-semibold text-sky-300">{payment.method || 'N/A'}</span>
          </div>
        </div>
      </div>

      {/* Items Table */}
      <div className="bg-slate-900/80 rounded-xl border border-slate-800 overflow-hidden">
        <div className="px-4 py-2.5 bg-slate-950/60 font-bold text-slate-300 text-[11px] border-b border-slate-800 flex items-center justify-between">
          <span>Line Items ({items.length})</span>
          <span className="text-[10px] text-slate-400 font-normal">Column-Aware Extraction Active</span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead className="bg-slate-950/40 text-[10px] uppercase text-slate-400 border-b border-slate-800">
              <tr>
                <th className="px-4 py-2">Item Description</th>
                <th className="px-4 py-2 text-right">Qty</th>
                <th className="px-4 py-2 text-right">Unit Price (₹)</th>
                <th className="px-4 py-2 text-right">Amount (₹)</th>
                <th className="px-4 py-2 text-center">Conf</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-200">
              {items.map((it, idx) => (
                <tr key={idx} className="hover:bg-slate-800/40">
                  <td className="px-4 py-2.5 font-medium">{it.name || 'Unspecified Item'}</td>
                  <td className="px-4 py-2.5 text-right font-mono">
                    {it.quantity !== null && it.quantity !== undefined ? it.quantity : <span className="text-slate-500 font-sans italic">null</span>}
                  </td>
                  <td className="px-4 py-2.5 text-right font-mono">
                    {it.unit_price !== null && it.unit_price !== undefined ? `₹${Number(it.unit_price).toFixed(2)}` : <span className="text-slate-500 font-sans italic">null</span>}
                  </td>
                  <td className="px-4 py-2.5 text-right font-mono font-semibold text-sky-400">
                    {it.amount !== null && it.amount !== undefined ? `₹${Number(it.amount).toFixed(2)}` : <span className="text-slate-500 font-sans italic">null</span>}
                  </td>
                  <td className="px-4 py-2.5 text-center">
                    {renderBadge(`items[${idx}].amount`)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Financials Summary */}
      <div className="bg-gradient-to-br from-slate-900 via-slate-900 to-sky-950/30 p-4 rounded-xl border border-slate-800 space-y-2 max-w-xs ml-auto">
        <div className="flex justify-between items-center text-slate-400">
          <span>Subtotal:</span>
          <span className="font-mono text-slate-200">₹{financials.subtotal ? Number(financials.subtotal).toFixed(2) : '0.00'}</span>
        </div>
        {financials.discount > 0 && (
          <div className="flex justify-between items-center text-rose-400">
            <span>Discount:</span>
            <span className="font-mono">-₹{Number(financials.discount).toFixed(2)}</span>
          </div>
        )}
        <div className="flex justify-between items-center text-slate-400">
          <span>CGST:</span>
          <span className="font-mono text-slate-200">₹{financials.cgst ? Number(financials.cgst).toFixed(2) : '0.00'}</span>
        </div>
        <div className="flex justify-between items-center text-slate-400">
          <span>SGST:</span>
          <span className="font-mono text-slate-200">₹{financials.sgst ? Number(financials.sgst).toFixed(2) : '0.00'}</span>
        </div>
        {financials.igst > 0 && (
          <div className="flex justify-between items-center text-slate-400">
            <span>IGST:</span>
            <span className="font-mono text-slate-200">₹{Number(financials.igst).toFixed(2)}</span>
          </div>
        )}
        <div className="flex justify-between items-center pt-2 border-t border-slate-700 text-sm font-bold text-white">
          <div className="flex items-center space-x-2">
            <span className="text-sky-400">Grand Total:</span>
            {renderBadge('financials.total')}
          </div>
          <span className="font-mono text-sky-400">₹{financials.total ? Number(financials.total).toFixed(2) : '0.00'}</span>
        </div>
      </div>
    </div>
  );
}
