import React from 'react';
import { ShieldCheck, Layers, AlertOctagon, HelpCircle } from 'lucide-react';

export default function MetricsCards({ metrics }) {
  if (!metrics) return null;

  const cards = [
    {
      label: 'INTEGRITY SCORE',
      value: `${Math.round((metrics.integrity_score || 0) * 100)}%`,
      caption: 'Estimated factual reliability',
      icon: ShieldCheck,
      primary: true,
    },
    {
      label: 'CLAIMS REVIEWED',
      value: String(metrics.total_claims || 0),
      caption: `${metrics.supported_claims || 0} supported by corpus`,
      icon: Layers,
      primary: false,
    },
    {
      label: 'CONTRADICTIONS',
      value: String(metrics.contradicted_claims || 0),
      caption: `${Math.round((metrics.contradicted_ratio || 0) * 100)}% of total claims`,
      icon: AlertOctagon,
      primary: false,
      isDanger: (metrics.contradicted_claims || 0) > 0,
    },
    {
      label: 'NEEDS REVIEW',
      value: String(metrics.unverifiable_claims || 0),
      caption: `${Math.round((metrics.average_confidence || 0) * 100)}% avg confidence`,
      icon: HelpCircle,
      primary: false,
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card, i) => {
        const Icon = card.icon;
        return (
          <div
            key={i}
            className={`rounded-2xl p-5 border transition-all duration-200 hover:-translate-y-1 ${
              card.primary
                ? 'bg-gradient-to-br from-indigo-950 via-slate-900 to-slate-950 border-indigo-500/40 shadow-xl shadow-indigo-950/30'
                : 'bg-slate-900/90 border-slate-800 shadow-lg'
            }`}
          >
            <div className="flex items-center justify-between">
              <span
                className={`font-mono text-[11px] font-bold tracking-wider ${
                  card.primary ? 'text-indigo-300' : 'text-slate-400'
                }`}
              >
                {card.label}
              </span>
              <Icon
                className={`w-4 h-4 ${
                  card.primary
                    ? 'text-indigo-400'
                    : card.isDanger
                    ? 'text-rose-400'
                    : 'text-slate-500'
                }`}
              />
            </div>

            <div
              className={`text-3xl sm:text-4xl font-extrabold tracking-tight mt-3 mb-1 font-mono ${
                card.primary
                  ? 'text-white'
                  : card.isDanger
                  ? 'text-rose-300'
                  : 'text-slate-100'
              }`}
            >
              {card.value}
            </div>

            <div
              className={`text-xs ${
                card.primary ? 'text-indigo-200/80' : 'text-slate-400'
              }`}
            >
              {card.caption}
            </div>
          </div>
        );
      })}
    </div>
  );
}
