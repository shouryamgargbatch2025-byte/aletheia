import React, { useState } from 'react';
import {
  FileCheck2,
  CheckCircle2,
  XCircle,
  HelpCircle,
  Download,
  Copy,
  Check,
  ChevronDown,
  ChevronUp,
  Sparkles,
  BookOpen,
} from 'lucide-react';
import MetricsCards from './MetricsCards';
import ValidityGaugeMeter from './ValidityGaugeMeter';

export default function ResultsSection({ result, question }) {
  const [activeTab, setActiveTab] = useState('summary'); // 'summary' | 'ledger' | 'revision' | 'export'
  const [expandedClaims, setExpandedClaims] = useState({ 0: true });
  const [copiedAudit, setCopiedAudit] = useState(false);
  const [copiedVerification, setCopiedVerification] = useState(false);

  if (!result) return null;

  const toggleClaim = (index) => {
    setExpandedClaims((prev) => ({
      ...prev,
      [index]: !prev[index],
    }));
  };

  const getVerdictBadge = (label) => {
    switch (label?.toLowerCase()) {
      case 'supported':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-mono font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <CheckCircle2 className="w-3 h-3 text-emerald-400" />
            <span>Supported</span>
          </span>
        );
      case 'contradicted':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-mono font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/20">
            <XCircle className="w-3 h-3 text-rose-400" />
            <span>Contradicted</span>
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-mono font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/20">
            <HelpCircle className="w-3 h-3 text-amber-400" />
            <span>Needs review</span>
          </span>
        );
    }
  };

  const handleDownload = (jsonData, filename) => {
    const blob = new Blob([JSON.stringify(jsonData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const handleCopy = (text, type) => {
    navigator.clipboard.writeText(text);
    if (type === 'audit') {
      setCopiedAudit(true);
      setTimeout(() => setCopiedAudit(false), 2000);
    } else {
      setCopiedVerification(true);
      setTimeout(() => setCopiedVerification(false), 2000);
    }
  };

  const stem = (question || 'aletheia_review').replace(/[^a-zA-Z0-9_-]/g, '_').slice(0, 35);
  const verdictsMap = {};
  result.verification_report?.verdicts?.forEach((v) => {
    verdictsMap[v.claim_id] = v;
  });

  const evidenceMap = {};
  result.verification_report?.evidence?.forEach((e) => {
    evidenceMap[e.id] = e;
  });

  return (
    <section className="space-y-6 pt-6 border-t border-slate-800">
      {/* Title & Status */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-2">
        <div>
          <span className="font-mono text-xs text-indigo-400 font-semibold tracking-wider uppercase">
            02 / Review Output
          </span>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight mt-0.5">
            Verification Results
          </h2>
        </div>
        <div className="flex items-center space-x-2 text-xs font-mono text-emerald-400 bg-emerald-500/10 px-3 py-1 rounded-full border border-emerald-500/20 w-fit">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          <span>Audit evaluation complete</span>
        </div>
      </div>

      {/* Accelerometer Validity Gauge */}
      <ValidityGaugeMeter
        score={result.metrics?.integrity_score || 0}
        metrics={result.metrics}
      />

      {/* 4 Metric Cards */}
      <MetricsCards metrics={result.metrics} />

      {/* Main Tabs Container */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl backdrop-blur-sm">
        {/* Navigation Tabs Header */}
        <div className="flex border-b border-slate-800 bg-slate-950/60 overflow-x-auto">
          {[
            { id: 'summary', label: 'Summary', icon: FileCheck2 },
            {
              id: 'ledger',
              label: `Claim Ledger (${result.verification_report?.claims?.length || 0})`,
              icon: BookOpen,
            },
            { id: 'revision', label: 'Suggested Revision', icon: Sparkles },
            { id: 'export', label: 'Export Data', icon: Download },
          ].map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-2 px-5 py-3.5 text-xs sm:text-sm font-semibold whitespace-nowrap transition-colors border-b-2 -mb-px ${
                  isActive
                    ? 'border-indigo-500 text-white bg-slate-900/80'
                    : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-900/40'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-indigo-400' : 'text-slate-500'}`} />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>

        {/* Tab 1: Summary */}
        {activeTab === 'summary' && (
          <div className="p-6 space-y-6">
            <div>
              <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-2">
                Executive Audit Summary
              </h3>
              <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-slate-200 text-sm leading-relaxed whitespace-pre-wrap font-sans">
                {result.audit_report?.summary || 'No audit summary available.'}
              </div>
            </div>

            {result.audit_report?.flags && result.audit_report.flags.length > 0 && (
              <div>
                <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-2">
                  Key Findings & Flags
                </h3>
                <div className="space-y-2">
                  {result.audit_report.flags.map((flag, idx) => (
                    <div
                      key={idx}
                      className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs flex items-start space-x-2"
                    >
                      <HelpCircle className="w-4 h-4 text-amber-400 flex-shrink-0 mt-0.5" />
                      <span>{flag}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Tab 2: Claim Ledger */}
        {activeTab === 'ledger' && (
          <div className="p-6 space-y-4">
            {result.verification_report?.claims?.map((claim, idx) => {
              const verdict = verdictsMap[claim.id];
              const isExpanded = expandedClaims[idx];

              return (
                <div
                  key={claim.id || idx}
                  className="rounded-xl border border-slate-800 bg-slate-950/70 overflow-hidden transition-all duration-150 hover:border-slate-700"
                >
                  <button
                    type="button"
                    onClick={() => toggleClaim(idx)}
                    className="w-full p-4 text-left flex items-start sm:items-center justify-between gap-4 cursor-pointer focus:outline-none"
                  >
                    <div className="flex items-start sm:items-center space-x-3 flex-1">
                      <span className="font-mono text-xs text-slate-500 font-bold px-2 py-1 bg-slate-900 rounded-md">
                        {String(idx + 1).padStart(2, '0')}
                      </span>
                      <p className="text-sm sm:text-base font-semibold text-slate-100 line-clamp-1 flex-1">
                        {claim.text}
                      </p>
                    </div>

                    <div className="flex items-center space-x-3 flex-shrink-0">
                      {verdict && getVerdictBadge(verdict.label)}
                      {isExpanded ? (
                        <ChevronUp className="w-4 h-4 text-slate-400" />
                      ) : (
                        <ChevronDown className="w-4 h-4 text-slate-400" />
                      )}
                    </div>
                  </button>

                  {isExpanded && (
                    <div className="px-4 pb-4 pt-1 border-t border-slate-800/80 space-y-3 bg-slate-900/30">
                      <div className="flex flex-wrap gap-4 text-xs font-mono text-slate-400">
                        <span>
                          Type: <strong className="text-slate-200">{claim.claim_type}</strong>
                        </span>
                        {verdict && (
                          <span>
                            Confidence:{' '}
                            <strong className="text-indigo-400">
                              {Math.round((verdict.confidence || 0) * 100)}%
                            </strong>
                          </span>
                        )}
                      </div>

                      {verdict?.reasoning && (
                        <div className="p-3 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300 leading-relaxed">
                          <strong className="text-indigo-300 font-semibold block mb-1">
                            Rationale:
                          </strong>
                          {verdict.reasoning}
                        </div>
                      )}

                      {/* Associated Evidence */}
                      {verdict?.evidence_ids && verdict.evidence_ids.length > 0 && (
                        <div className="space-y-2 pt-1">
                          <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
                            Associated Evidence Passages
                          </span>
                          {verdict.evidence_ids.map((evId) => {
                            const ev = evidenceMap[evId];
                            if (!ev) return null;
                            const title = ev.metadata?.title || ev.doc_id || ev.source;

                            return (
                              <div
                                key={evId}
                                className="p-3 rounded-lg bg-indigo-950/20 border-l-2 border-l-indigo-500 border border-indigo-500/10 text-xs text-slate-300 space-y-1"
                              >
                                <div className="flex items-center justify-between text-[11px] font-mono text-indigo-300">
                                  <span>{title}</span>
                                  <span>Relevance: {Math.round((ev.retrieval_score || 0) * 100)}%</span>
                                </div>
                                <p className="text-slate-200 font-normal leading-relaxed">
                                  {ev.text}
                                </p>
                              </div>
                            );
                          })}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}

        {/* Tab 3: Suggested Revision */}
        {activeTab === 'revision' && (
          <div className="p-6 space-y-5">
            <div>
              <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-2">
                Evidence-Informed Corrected Answer
              </h3>
              <div className="p-4 rounded-xl bg-emerald-950/20 border border-emerald-500/30 text-emerald-200 text-sm leading-relaxed whitespace-pre-wrap">
                {result.correction?.corrected_answer || 'No revised answer generated.'}
              </div>
            </div>

            {result.correction?.corrections && result.correction.corrections.length > 0 && (
              <div>
                <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-2">
                  Applied Corrections Log
                </h3>
                <div className="space-y-2">
                  {result.correction.corrections.map((item, idx) => (
                    <div
                      key={idx}
                      className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs space-y-1"
                    >
                      <div className="text-rose-400 line-through">
                        Original: {item.original || item.claim_text}
                      </div>
                      <div className="text-emerald-400">
                        Revision: {item.corrected || item.replacement}
                      </div>
                      {item.explanation && (
                        <div className="text-slate-400 text-[11px]">
                          Reason: {item.explanation}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Tab 4: Export */}
        {activeTab === 'export' && (
          <div className="p-6 space-y-6">
            <div>
              <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-2">
                Download Audit & Verification Packages
              </h3>
              <p className="text-xs text-slate-400 mb-4">
                Export complete machine-readable audit trails and verification reports in JSON format.
              </p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-3">
                  <div>
                    <h4 className="text-sm font-bold text-white">Audit Report Package</h4>
                    <p className="text-xs text-slate-400">
                      Includes summary, metrics, flags, and high-level verdicts.
                    </p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => handleDownload(result.audit_report, `${stem}_audit.json`)}
                      className="flex-1 flex items-center justify-center space-x-1.5 px-3 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold transition-colors"
                    >
                      <Download className="w-3.5 h-3.5" />
                      <span>Download JSON</span>
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        handleCopy(JSON.stringify(result.audit_report, null, 2), 'audit')
                      }
                      className="px-3 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-semibold transition-colors"
                    >
                      {copiedAudit ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                    </button>
                  </div>
                </div>

                <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-3">
                  <div>
                    <h4 className="text-sm font-bold text-white">Raw Verification Data</h4>
                    <p className="text-xs text-slate-400">
                      Full atomic claims ledger, raw evidence passages, and retrieval scores.
                    </p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() =>
                        handleDownload(result.verification_report, `${stem}_verification.json`)
                      }
                      className="flex-1 flex items-center justify-center space-x-1.5 px-3 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold transition-colors"
                    >
                      <Download className="w-3.5 h-3.5" />
                      <span>Download JSON</span>
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        handleCopy(
                          JSON.stringify(result.verification_report, null, 2),
                          'verification'
                        )
                      }
                      className="px-3 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-semibold transition-colors"
                    >
                      {copiedVerification ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
