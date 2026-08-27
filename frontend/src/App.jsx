import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import HeroSection from './components/HeroSection';
import InputSection from './components/InputSection';
import ResultsSection from './components/ResultsSection';
import UiverseLoader from './components/UiverseLoader';
import { checkBackendHealth, runVerification } from './services/api';

export default function App() {
  const [backendOnline, setBackendOnline] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState('');
  const [globalError, setGlobalError] = useState('');

  // Periodically check backend API health
  useEffect(() => {
    let isMounted = true;
    const check = async () => {
      const res = await checkBackendHealth();
      if (isMounted) {
        setBackendOnline(!!res);
      }
    };
    check();
    const interval = setInterval(check, 5000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  const handleVerify = async (answerInput) => {
    setLoading(true);
    setGlobalError('');
    setCurrentQuestion(answerInput.question);

    const minLoadingTime = new Promise((resolve) => setTimeout(resolve, 2500)); // 2.5 seconds minimum

    try {
      const [data] = await Promise.all([
        runVerification(answerInput),
        minLoadingTime,
      ]);

      setResult(data);

      // Smooth scroll to results
      setTimeout(() => {
        const resultsEl = document.getElementById('results-view');
        if (resultsEl) {
          resultsEl.scrollIntoView({ behavior: 'smooth' });
        } else {
          window.scrollTo({
            top: window.innerHeight * 0.45,
            behavior: 'smooth',
          });
        }
      }, 150);
    } catch (err) {
      console.error('Verification failed:', err);
      // Still wait out the 2.5s for visual consistency
      await minLoadingTime;
      setGlobalError(err.message || 'Failed to verify answer with backend pipeline.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#090d16] text-slate-100 flex flex-col font-sans selection:bg-indigo-500 selection:text-white">
      {/* Top Navbar */}
      <Navbar backendOnline={backendOnline} />

      {/* Main Content Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        {/* Native WebGL WarpText Hero with Matrix Rain */}
        <HeroSection />

        {/* Global Error Banner if any */}
        {globalError && (
          <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm flex items-center justify-between">
            <span>{globalError}</span>
            <button
              type="button"
              onClick={() => setGlobalError('')}
              className="text-xs uppercase font-mono tracking-wider font-bold text-rose-400 hover:text-rose-200"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Review Form with Sparkle Button */}
        <InputSection onVerify={handleVerify} loading={loading} />

        {/* 2.5s UIverse Geometric Masked Loader Card when verifying */}
        {loading && (
          <div className="w-full rounded-2xl bg-gradient-to-b from-slate-900/90 to-slate-950 border border-amber-500/30 p-10 shadow-2xl flex flex-col items-center justify-center animate-fadeIn">
            <UiverseLoader
              size={1}
              label="EXTRACTING CLAIMS & RETRIEVING EVIDENCE..."
            />
          </div>
        )}

        {/* Verification Results View */}
        {result && !loading && (
          <div id="results-view">
            <ResultsSection result={result} question={currentQuestion} />
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="w-full border-t border-slate-900 bg-slate-950 py-6 mt-12 text-center text-xs text-slate-500 font-mono">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>Aletheia Factuality Verification System</span>
          <span className="text-slate-600">Local Reference Corpus · Pluggable Entailment Classifier</span>
        </div>
      </footer>
    </div>
  );
}
