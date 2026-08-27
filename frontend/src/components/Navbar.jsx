import React from 'react';
import { ShieldCheck } from 'lucide-react';

export default function Navbar({ backendOnline }) {
  return (
    <header className="w-full border-b border-slate-900 bg-[#060911]/95 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-14 flex items-center justify-between">
        {/* Retro Font Brand Logo & Name */}
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2">
            <span
              style={{ fontFamily: "'Silkscreen', 'Press Start 2P', monospace" }}
              className="text-base sm:text-lg tracking-[0.2em] font-bold text-white uppercase drop-shadow-[0_0_8px_rgba(165,180,252,0.4)] select-none"
            >
              ALETHEIA
            </span>

            <span
              style={{ fontFamily: "'VT323', monospace" }}
              className="text-lg text-indigo-400 tracking-wider hidden sm:inline select-none"
            >
              :: v1.0_FACTUALITY_CORE
            </span>
          </div>
        </div>

        {/* Retro Terminal Telemetry Badges */}
        <div className="flex items-center space-x-3 font-mono text-[11px]">
          <div className="flex items-center space-x-2 px-2.5 py-1 rounded bg-black/60 border border-slate-800/90 text-slate-300">
            <span
              className={`w-2 h-2 rounded-full ${
                backendOnline
                  ? 'bg-emerald-400 shadow-[0_0_8px_#34d399]'
                  : 'bg-amber-400 animate-pulse'
              }`}
            />
            <span
              style={{ fontFamily: "'VT323', monospace" }}
              className={`text-base tracking-widest ${backendOnline ? 'text-emerald-400' : 'text-amber-400'}`}
            >
              {backendOnline ? 'PORT:8000 [ONLINE]' : 'PORT:8000 [CONNECTING]'}
            </span>
          </div>

          <div className="hidden md:flex items-center space-x-1.5 px-2.5 py-1 rounded bg-black/60 border border-slate-800/90 text-slate-400">
            <ShieldCheck className="w-3.5 h-3.5 text-indigo-400" />
            <span
              style={{ fontFamily: "'VT323', monospace" }}
              className="text-base tracking-widest text-slate-300"
            >
              CORPUS:ACTIVE
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
