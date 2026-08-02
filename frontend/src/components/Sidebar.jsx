import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  UploadCloud,
  Cpu,
  CheckSquare,
  History,
  BarChart3,
  BookOpen
} from 'lucide-react';

export default function Sidebar() {
  const navItems = [
    { label: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
    { label: 'Upload Receipt', path: '/upload', icon: UploadCloud },
    { label: 'Processing Pipeline', path: '/processing', icon: Cpu },
    { label: 'Human Review', path: '/review', icon: CheckSquare },
    { label: 'Receipt History', path: '/history', icon: History },
    { label: 'Analytics & Benchmarks', path: '/analytics', icon: BarChart3 },
  ];

  return (
    <aside className="w-64 border-r border-slate-800 glass-panel flex flex-col justify-between hidden md:flex min-h-[calc(100vh-4rem)]">
      <div className="p-4 space-y-1">
        <div className="px-3 py-2 text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
          Core Application
        </div>
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center space-x-3 px-3 py-2.5 rounded-xl text-xs font-medium transition-all ${
                  isActive
                    ? 'bg-gradient-to-r from-sky-500/20 to-indigo-500/10 text-sky-400 border border-sky-500/30 shadow-sm'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                }`
              }
            >
              <Icon className="w-4 h-4" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </div>

      <div className="p-4 border-t border-slate-800/80">
        <div className="bg-slate-900/90 rounded-xl p-3 border border-slate-800 text-xs">
          <div className="flex items-center space-x-2 text-sky-400 font-semibold mb-1">
            <BookOpen className="w-4 h-4" />
            <span>Zoho Books Sync</span>
          </div>
          <p className="text-[11px] text-slate-400 mb-2">OAuth 2.0 Auto-Sync Enabled</p>
          <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
            <div className="bg-sky-400 h-full w-[85%]"></div>
          </div>
        </div>
      </div>
    </aside>
  );
}
