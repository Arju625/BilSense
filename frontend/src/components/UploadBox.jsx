import React, { useState } from 'react';
import { UploadCloud, FileImage, CheckCircle, AlertCircle, ArrowRight } from 'lucide-react';

export default function UploadBox({ onUploadSuccess }) {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFiles(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleFiles(e.target.files[0]);
    }
  };

  const handleFiles = async (file) => {
    if (!file.type.startsWith('image/')) {
      setError('Please upload a valid image file (JPEG, PNG, WEBP).');
      return;
    }
    setError(null);
    setUploading(true);
    try {
      if (onUploadSuccess) {
        await onUploadSuccess(file);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="glass-card p-8 rounded-3xl border border-dashed border-slate-700/80 text-center relative overflow-hidden group">
      <form
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        className="flex flex-col items-center justify-center space-y-4"
      >
        <input
          type="file"
          id="receipt-upload-input"
          accept="image/*"
          onChange={handleChange}
          className="hidden"
        />

        <div className={`p-4 rounded-2xl transition-all duration-300 ${dragActive ? 'bg-sky-500/20 text-sky-400 scale-110' : 'bg-slate-800/80 text-slate-400 group-hover:text-sky-400 group-hover:bg-slate-800'}`}>
          <UploadCloud className="w-10 h-10 animate-bounce" />
        </div>

        <div>
          <h4 className="text-base font-semibold text-slate-200">
            Drag & drop handwritten receipt image
          </h4>
          <p className="text-xs text-slate-400 mt-1">
            Supports Indian bills, GST invoices, thermal print & messy handwritten slips (JPG, PNG, WEBP)
          </p>
        </div>

        <label
          htmlFor="receipt-upload-input"
          className="cursor-pointer bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white text-xs font-semibold px-6 py-2.5 rounded-xl shadow-lg shadow-sky-500/20 transition-all flex items-center space-x-2"
        >
          <span>Select File</span>
          <ArrowRight className="w-4 h-4" />
        </label>

        {error && (
          <div className="flex items-center space-x-2 text-rose-400 text-xs bg-rose-500/10 px-4 py-2 rounded-lg border border-rose-500/20">
            <AlertCircle className="w-4 h-4" />
            <span>{error}</span>
          </div>
        )}

        {uploading && (
          <div className="flex items-center space-x-2 text-sky-400 text-xs bg-sky-500/10 px-4 py-2 rounded-lg border border-sky-500/20">
            <div className="w-3.5 h-3.5 border-2 border-sky-400 border-t-transparent rounded-full animate-spin"></div>
            <span>Uploading & Analyzing Receipt...</span>
          </div>
        )}
      </form>
    </div>
  );
}
