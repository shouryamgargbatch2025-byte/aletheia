import React, { useEffect, useState } from 'react';
import { Gauge, Zap, AlertTriangle, ShieldCheck, CheckCircle2 } from 'lucide-react';

export default function ValidityGaugeMeter({ score = 0.85, metrics }) {
  const [animatedScore, setAnimatedScore] = useState(0);

  // Smooth needle animation on score change
  useEffect(() => {
    let start = 0;
    const end = Math.min(Math.max(score, 0), 1) * 100;
    const duration = 1200;
    const startTime = performance.now();

    const animate = (currentTime) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      // Ease out cubic
      const ease = 1 - Math.pow(1 - progress, 3);
      const current = Math.round(start + (end - start) * ease);
      setAnimatedScore(current);

      if (progress < 1) {
        requestAnimationFrame(animate);
      }
    };

    requestAnimationFrame(animate);
  }, [score]);

  // Needle angle mapping: 0% -> -90deg (or -120deg), 100% -> +90deg (or +120deg)
  const minAngle = -110;
  const maxAngle = 110;
  const needleRotation = minAngle + (animatedScore / 100) * (maxAngle - minAngle);

  // Status tiers
  let statusText = 'HIGH INTEGRITY';
  let statusColor = 'text-emerald-400';
  let statusBg = 'bg-emerald-500/10 border-emerald-500/30';
  let statusGlow = 'rgba(16, 185, 129, 0.4)';
  let StatusIcon = ShieldCheck;

  if (animatedScore < 45) {
    statusText = 'HIGH RISK / CONTRADICTED';
    statusColor = 'text-rose-400';
    statusBg = 'bg-rose-500/10 border-rose-500/30';
    statusGlow = 'rgba(244, 63, 94, 0.4)';
    StatusIcon = AlertTriangle;
  } else if (animatedScore < 75) {
    statusText = 'MODERATE / UNVERIFIED CLAIMS';
    statusColor = 'text-amber-400';
    statusBg = 'bg-amber-500/10 border-amber-500/30';
    statusGlow = 'rgba(245, 158, 11, 0.4)';
    StatusIcon = Zap;
  }

  // Ticks generation
  const ticks = [0, 20, 40, 60, 80, 100];

  return (
    <div className="relative w-full rounded-2xl bg-gradient-to-b from-slate-900 via-slate-950 to-slate-950 border border-slate-800 p-6 shadow-2xl overflow-hidden">
      {/* Ambient background lighting */}
      <div
        className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-64 h-64 rounded-full blur-[90px] pointer-events-none transition-all duration-700 opacity-25"
        style={{ background: statusGlow }}
      />

      <div className="flex items-center justify-between border-b border-slate-800/80 pb-3 mb-4">
        <div className="flex items-center space-x-2">
          <Gauge className="w-4 h-4 text-indigo-400" />
          <span className="font-mono text-xs font-bold text-slate-300 uppercase tracking-wider">
            FACTUALITY ACCELEROMETER
          </span>
        </div>
        <span className="text-[10px] font-mono text-slate-500 uppercase">
          Dynamic Entailment Index
        </span>
      </div>

      <div className="flex flex-col lg:flex-row items-center justify-between gap-6">
        {/* Speedometer Gauge Dial (SVG) */}
        <div className="relative w-[280px] h-[170px] sm:w-[320px] sm:h-[190px] flex items-center justify-center flex-shrink-0">
          <svg
            className="w-full h-full overflow-visible"
            viewBox="0 0 320 200"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <defs>
              {/* Gauge Arc Gradient */}
              <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#f43f5e" />   {/* Red: Contradiction */}
                <stop offset="40%" stopColor="#f59e0b" />  {/* Amber: Warning */}
                <stop offset="70%" stopColor="#6366f1" />  {/* Indigo: Normal */}
                <stop offset="100%" stopColor="#10b981" /> {/* Emerald: Verified */}
              </linearGradient>

              <filter id="glowFilter" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="3" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
            </defs>

            {/* Background Arc Track */}
            <path
              d="M 40 160 A 120 120 0 1 1 280 160"
              stroke="#1e293b"
              strokeWidth="14"
              strokeLinecap="round"
              fill="none"
            />

            {/* Colored Metric Arc */}
            <path
              d="M 40 160 A 120 120 0 1 1 280 160"
              stroke="url(#gaugeGradient)"
              strokeWidth="14"
              strokeLinecap="round"
              fill="none"
              opacity="0.85"
              filter="url(#glowFilter)"
            />

            {/* Tick Marks & Labels */}
            {ticks.map((t) => {
              const tickAngle = minAngle + (t / 100) * (maxAngle - minAngle);
              const rad = ((tickAngle - 90) * Math.PI) / 180;
              const x1 = 160 + 102 * Math.cos(rad);
              const y1 = 160 + 102 * Math.sin(rad);
              const x2 = 160 + 114 * Math.cos(rad);
              const y2 = 160 + 114 * Math.sin(rad);
              const labelX = 160 + 82 * Math.cos(rad);
              const labelY = 160 + 82 * Math.sin(rad) + 4;

              return (
                <g key={t}>
                  <line
                    x1={x1}
                    y1={y1}
                    x2={x2}
                    y2={y2}
                    stroke="#475569"
                    strokeWidth="2"
                    strokeLinecap="round"
                  />
                  <text
                    x={labelX}
                    y={labelY}
                    fill="#94a3b8"
                    fontSize="10"
                    fontFamily="DM Mono, monospace"
                    fontWeight="600"
                    textAnchor="middle"
                  >
                    {t}
                  </text>
                </g>
              );
            })}

            {/* Needle Line with Spring Rotation */}
            <g
              transform={`rotate(${needleRotation} 160 160)`}
              style={{
                transition: 'transform 0.4s cubic-bezier(0.34, 1.56, 0.64, 1)',
              }}
            >
              {/* Needle Body */}
              <polygon
                points="157,160 160,50 163,160 160,175"
                fill="#f8fafc"
                filter="drop-shadow(0 0 6px rgba(255,255,255,0.7))"
              />
              <circle cx="160" cy="50" r="3" fill="#6366f1" />
            </g>

            {/* Center Hub */}
            <circle cx="160" cy="160" r="16" fill="#0f172a" stroke="#334155" strokeWidth="3" />
            <circle cx="160" cy="160" r="8" fill="#6366f1" />
            <circle cx="160" cy="160" r="4" fill="#ffffff" />
          </svg>
        </div>

        {/* Readout Dashboard & Metrics */}
        <div className="flex-1 w-full flex flex-col justify-center space-y-4">
          <div className="flex items-baseline space-x-3">
            <span className="text-5xl sm:text-6xl font-black font-mono tracking-tight text-white drop-shadow-md">
              {animatedScore}%
            </span>
            <div>
              <span className="font-mono text-xs text-slate-400 block uppercase">
                Integrity Gauge
              </span>
              <span className="text-xs text-slate-500 font-mono">
                Speed of Entailment
              </span>
            </div>
          </div>

          {/* Status Badge */}
          <div
            className={`inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-xl border text-xs font-mono font-bold w-fit ${statusBg} ${statusColor}`}
          >
            <StatusIcon className="w-4 h-4 flex-shrink-0" />
            <span>{statusText}</span>
          </div>

          {/* Mini Accelerometer Sub-gauges */}
          <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-800/80">
            <div className="p-2.5 rounded-xl bg-slate-950/70 border border-slate-800/60">
              <span className="text-[10px] font-mono text-slate-400 uppercase block">
                Corpus Entail
              </span>
              <span className="text-sm font-bold font-mono text-emerald-400">
                {metrics ? `${metrics.supported_claims || 0} / ${metrics.total_claims || 0}` : '—'}
              </span>
            </div>

            <div className="p-2.5 rounded-xl bg-slate-950/70 border border-slate-800/60">
              <span className="text-[10px] font-mono text-slate-400 uppercase block">
                Contradiction
              </span>
              <span className="text-sm font-bold font-mono text-rose-400">
                {metrics ? `${Math.round((metrics.contradicted_ratio || 0) * 100)}%` : '—'}
              </span>
            </div>

            <div className="p-2.5 rounded-xl bg-slate-950/70 border border-slate-800/60">
              <span className="text-[10px] font-mono text-slate-400 uppercase block">
                Avg G-Conf
              </span>
              <span className="text-sm font-bold font-mono text-indigo-400">
                {metrics ? `${Math.round((metrics.average_confidence || 0) * 100)}%` : '—'}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
