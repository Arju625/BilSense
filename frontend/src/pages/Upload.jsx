import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import UploadBox from '../components/UploadBox';
import { uploadReceipt, preprocessReceipt } from '../services/api';
import { Sparkles, ArrowRight, CheckCircle2 } from 'lucide-react';

export default function Upload() {
  const navigate = useNavigate();
  const [uploadedReceipt, setUploadedReceipt] = useState(null);
  const [preprocessing, setPreprocessing] = useState(false);

  const handleUploadSuccess = async (file) => {
    const res = await uploadReceipt(file);
    setUploadedReceipt(res);
  };

  const handleStartPipeline = async () => {
    if (!uploadedReceipt) return;
    setPreprocessing(true);
    try {
      await preprocessReceipt(uploadedReceipt.id);
      navigate(`/processing?id=${uploadedReceipt.id}`);
    } catch (err) {
      console.error(err);
      navigate(`/processing?id=${uploadedReceipt.id}`);
    } finally {
      setPreprocessing(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="glass-panel p-6 rounded-3xl border border-slate-800 text-center">
        <h2 className="text-xl font-bold text-slate-100">Upload Handwritten Indian Receipt</h2>
        <p className="text-xs text-slate-400 mt-1 max-w-lg mx-auto">
          Upload any bill image. Our computer vision pipeline will sharpen contrast, deskew handwriting, and trigger parallel Gemini, OpenAI, and Claude vision model benchmarking.
        </p>
      </div>

      <UploadBox onUploadSuccess={handleUploadSuccess} />

      {uploadedReceipt && (
        <div className="glass-card p-6 rounded-2xl border border-sky-500/30 bg-sky-950/20 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <CheckCircle2 className="w-6 h-6 text-emerald-400" />
            <div>
              <h4 className="text-sm font-semibold text-slate-100">{uploadedReceipt.original_filename}</h4>
              <p className="text-xs text-slate-400">File size: {(uploadedReceipt.file_size / 1024).toFixed(1)} KB | Status: Uploaded</p>
            </div>
          </div>

          <button
            onClick={handleStartPipeline}
            disabled={preprocessing}
            className="bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white text-xs font-semibold px-6 py-2.5 rounded-xl shadow-lg shadow-sky-500/20 transition-all flex items-center space-x-2"
          >
            {preprocessing ? (
              <span>Preprocessing...</span>
            ) : (
              <>
                <Sparkles className="w-4 h-4" />
                <span>Run 3-LLM Extraction Pipeline</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>
      )}
    </div>
  );
}
