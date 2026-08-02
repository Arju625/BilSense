import React from 'react';
import { Bell, Search, Sparkles, UserCheck } from 'lucide-react';

export default function Navbar() {
  return (
    <header className="h-16 border-b border-slate-800 glass-panel sticky top-0 z-30 px-6 flex items-center justify-between">
      <div className="flex items-center space-x-3">
        <div className="bg-gradient-to-tr from-sky-500 to-indigo-600 p-2 rounded-xl text-white shadow-lg shadow-sky-500/20">
          <Sparkles className="w-5 h-5 animate-pulse" />
        </div>
        <div>
          <h1 className="text-lg font-bold bg-gradient-to-r from-sky-400 via-indigo-300 to-purple-400 bg-clip-text text-transparent">
            BillSense AI
          </h1>
          <p className="text-xs text-slate-400">Handwritten Receipt Understanding & Consensus Platform</p>
        </div>
      </div>

      <div className="flex items-center space-x-4">
        <div className="relative hidden md:block">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search vendor, invoice, GSTIN..."
            className="bg-slate-900/80 border border-slate-800 rounded-full pl-9 pr-4 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-sky-500 w-64 transition-all"
          />
        </div>

        <button className="p-2 text-slate-400 hover:text-slate-200 hover:bg-slate-800/60 rounded-full transition-all relative">
          <Bell className="w-4 h-4" />
          <span className="absolute top-1 right-1 w-2 h-2 bg-sky-400 rounded-full"></span>
        </button>

        <div className="flex items-center space-x-2 pl-3 border-l border-slate-800">
          <div className="w-8 h-8 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-xs font-semibold text-sky-400">
            AI
          </div>
          <div className="hidden lg:block">
            <p className="text-xs font-medium text-slate-200">Admin Engineer</p>
            <p className="text-[10px] text-slate-400">Zoho Connected</p>
          </div>
        </div>
      </div>
    </header>
  );
}
