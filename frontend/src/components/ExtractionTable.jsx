import React from 'react';

export function ExtractionTable({ data }) {
  if (!data) return null;

  const vendor = data.vendor || {};
  const invoice = data.invoice || {};
  const items = data.items || [];
  const financials = data.financials || {};
  const payment = data.payment || {};

  return (
    <div className="space-y-6 text-xs">
      {/* Vendor & Invoice Metadata Header */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800 space-y-2">
          <h5 className="font-bold text-sky-400 uppercase text-[10px] tracking-wider">Vendor Details</h5>
          <div className="flex justify-between border-b border-slate-800/60 pb-1">
            <span className="text-slate-400">Name:</span>
            <span className="font-semibold text-slate-100">{vendor.name || 'N/A'}</span>
          </div>
          <div className="flex justify-between border-b border-slate-800/60 pb-1">
            <span className="text-slate-400">GSTIN:</span>
            <span className="font-mono text-emerald-400 font-semibold">{vendor.gstin || 'N/A'}</span>
          </div>
          <div className="flex justify-between border-b border-slate-800/60 pb-1">
            <span className="text-slate-400">Phone:</span>
            <span className="text-slate-200">{vendor.phone || 'N/A'}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">Address:</span>
            <span className="text-slate-300 truncate max-w-[200px]">{vendor.address || 'N/A'}</span>
          </div>
        </div>

        <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800 space-y-2">
          <h5 className="font-bold text-indigo-400 uppercase text-[10px] tracking-wider">Invoice Metadata</h5>
          <div className="flex justify-between border-b border-slate-800/60 pb-1">
            <span className="text-slate-400">Invoice Number:</span>
            <span className="font-mono font-semibold text-slate-100">{invoice.number || 'N/A'}</span>
          </div>
          <div className="flex justify-between border-b border-slate-800/60 pb-1">
            <span className="text-slate-400">Invoice Date:</span>
            <span className="font-semibold text-slate-200">{invoice.date || 'N/A'}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">Payment Method:</span>
            <span className="font-semibold text-sky-300">{payment.method || 'N/A'}</span>
          </div>
        </div>
      </div>

      {/* Items Table */}
      <div className="bg-slate-900/80 rounded-xl border border-slate-800 overflow-hidden">
        <div className="px-4 py-2.5 bg-slate-950/60 font-bold text-slate-300 text-[11px] border-b border-slate-800">
          Line Items ({items.length})
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead className="bg-slate-950/40 text-[10px] uppercase text-slate-400 border-b border-slate-800">
              <tr>
                <th className="px-4 py-2">Item Description</th>
                <th className="px-4 py-2 text-right">Qty</th>
                <th className="px-4 py-2 text-right">Unit Price (₹)</th>
                <th className="px-4 py-2 text-right">Amount (₹)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-200">
              {items.map((it, idx) => (
                <tr key={idx} className="hover:bg-slate-800/40">
                  <td className="px-4 py-2.5 font-medium">{it.name || 'Unspecified Item'}</td>
                  <td className="px-4 py-2.5 text-right font-mono">{it.quantity ?? 1}</td>
                  <td className="px-4 py-2.5 text-right font-mono">₹{it.unit_price ? it.unit_price.toFixed(2) : '0.00'}</td>
                  <td className="px-4 py-2.5 text-right font-mono font-semibold text-sky-400">
                    ₹{it.amount ? it.amount.toFixed(2) : '0.00'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Financials Summary */}
      <div className="bg-gradient-to-br from-slate-900 via-slate-900 to-sky-950/30 p-4 rounded-xl border border-slate-800 space-y-2 max-w-xs ml-auto">
        <div className="flex justify-between text-slate-400">
          <span>Subtotal:</span>
          <span className="font-mono text-slate-200">₹{financials.subtotal ? financials.subtotal.toFixed(2) : '0.00'}</span>
        </div>
        {financials.discount > 0 && (
          <div className="flex justify-between text-rose-400">
            <span>Discount:</span>
            <span className="font-mono">-₹{financials.discount.toFixed(2)}</span>
          </div>
        )}
        <div className="flex justify-between text-slate-400">
          <span>CGST:</span>
          <span className="font-mono text-slate-200">₹{financials.cgst ? financials.cgst.toFixed(2) : '0.00'}</span>
        </div>
        <div className="flex justify-between text-slate-400">
          <span>SGST:</span>
          <span className="font-mono text-slate-200">₹{financials.sgst ? financials.sgst.toFixed(2) : '0.00'}</span>
        </div>
        {financials.igst > 0 && (
          <div className="flex justify-between text-slate-400">
            <span>IGST:</span>
            <span className="font-mono text-slate-200">₹{financials.igst.toFixed(2)}</span>
          </div>
        )}
        <div className="flex justify-between pt-2 border-t border-slate-700 text-sm font-bold text-white">
          <span className="text-sky-400">Grand Total:</span>
          <span className="font-mono text-sky-400">₹{financials.total ? financials.total.toFixed(2) : '0.00'}</span>
        </div>
      </div>
    </div>
  );
}
