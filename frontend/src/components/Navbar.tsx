import React from 'react';

interface NavbarProps {
  isDark: boolean;
  onToggleTheme: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({ isDark, onToggleTheme }) => {
  return (
    <nav className="bg-[#1849B8] dark:bg-slate-900 border-b border-blue-800 dark:border-slate-800 text-white sticky top-0 z-30 shadow-sm">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-full bg-white p-0.5 shadow flex items-center justify-center">
            <svg viewBox="0 0 36 36" className="w-full h-full">
              <path d="M18 2a16 16 0 0 1 16 16H2A16 16 0 0 1 18 2z" fill="#EF4444" />
              <path d="M2 18h32a16 16 0 0 1-32 0z" fill="#FFFFFF" />
              <rect x="2" y="16.5" width="32" height="3" fill="#0F172A" />
              <circle cx="18" cy="18" r="5" fill="#FFFFFF" stroke="#0F172A" strokeWidth="2.5" />
            </svg>
          </div>
          <div>
            <span className="font-extrabold text-lg tracking-tight block leading-none">PokéCheck</span>
            <span className="text-[11px] text-blue-200 dark:text-slate-400 font-medium">
              AI Authenticator · ResNet50 Vision
            </span>
          </div>
        </div>

        <button
          onClick={onToggleTheme}
          className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold bg-white/15 hover:bg-white/25 dark:bg-slate-800 dark:hover:bg-slate-700 border border-white/20 dark:border-slate-700 transition"
        >
          <span>{isDark ? '☀️' : '🌙'}</span>
          <span>{isDark ? 'Light Mode' : 'Dark Mode'}</span>
        </button>
      </div>
    </nav>
  );
};