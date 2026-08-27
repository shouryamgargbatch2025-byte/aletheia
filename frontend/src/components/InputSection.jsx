import React, { useState, useEffect } from 'react';
import { PenTool, BookmarkCheck, UploadCloud, AlertCircle, FileText, CheckCircle2, RefreshCw } from 'lucide-react';
import SparkleButton from './SparkleButton';
import { fetchFixtures } from '../services/api';

export default function InputSection({ onVerify, loading }) {
  const [mode, setMode] = useState('compose'); // 'compose' | 'examples' | 'import'
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [context, setContext] = useState('');
  const [fixtures, setFixtures] = useState(null);
  const [selectedScenario, setSelectedScenario] = useState('contradicted');
  const [errorMessage, setErrorMessage] = useState('');
  const [importFileName, setImportFileName] = useState('');

  useEffect(() => {
    fetchFixtures().then((data) => {
      setFixtures(data);
      if (data && data.contradicted) {
        // Preload default example
      }
    });
  }, []);

  const handleScenarioChange = (scenarioKey) => {
    setSelectedScenario(scenarioKey);
    if (fixtures && fixtures[scenarioKey]) {
      const item = fixtures[scenarioKey];
      setQuestion(item.question || '');
      setAnswer(item.answer || '');
      setContext(item.context || '');
    }
  };

  const handleFileUpload = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setImportFileName(file.name);
    setErrorMessage('');

    const reader = new FileReader();
    reader.onload = (event) => {
      try {
        const json = JSON.parse(event.target.result);
        if (!json.question || !json.answer) {
          throw new Error("JSON must contain at least 'question' and 'answer' fields.");
        }
        setQuestion(json.question);
        setAnswer(json.answer);
        setContext(json.context || '');
      } catch (err) {
        setErrorMessage(`Invalid JSON file: ${err.message}`);
      }
    };
    reader.readAsText(file);
  };

  const handleSubmit = (e) => {
    if (e) e.preventDefault();
    setErrorMessage('');

    if (!question.trim() || !answer.trim()) {
      setErrorMessage('Please provide both the original question and the answer to verify.');
      return;
    }

    onVerify({
      question: question.trim(),
      answer: answer.trim(),
      context: context.trim() || null,
    });
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      {/* Left Column: Input Form Card */}
      <div className="lg:col-span-8 bg-slate-900/80 border border-slate-800 rounded-2xl p-6 shadow-xl backdrop-blur-sm">
        {/* Step Indicator & Tabs */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-slate-800">
          <div>
            <span className="font-mono text-xs text-indigo-400 font-semibold tracking-wider uppercase">
              01 / Create Review
            </span>
            <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight mt-0.5">
              Bring an answer into review
            </h2>
          </div>

          <div className="flex bg-slate-950/80 p-1 rounded-xl border border-slate-800">
            <button
              type="button"
              onClick={() => {
                setMode('compose');
                setErrorMessage('');
              }}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                mode === 'compose'
                  ? 'bg-indigo-600 text-white shadow-sm shadow-indigo-600/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <PenTool className="w-3.5 h-3.5" />
              <span>Compose</span>
            </button>

            <button
              type="button"
              onClick={() => {
                setMode('examples');
                handleScenarioChange('contradicted');
                setErrorMessage('');
              }}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                mode === 'examples'
                  ? 'bg-indigo-600 text-white shadow-sm shadow-indigo-600/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <BookmarkCheck className="w-3.5 h-3.5" />
              <span>Examples</span>
            </button>

            <button
              type="button"
              onClick={() => {
                setMode('import');
                setErrorMessage('');
              }}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                mode === 'import'
                  ? 'bg-indigo-600 text-white shadow-sm shadow-indigo-600/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <UploadCloud className="w-3.5 h-3.5" />
              <span>Import</span>
            </button>
          </div>
        </div>

        {/* Form Body */}
        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          {/* Examples Mode Selector */}
          {mode === 'examples' && (
            <div className="bg-indigo-950/30 border border-indigo-500/20 rounded-xl p-3.5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
              <span className="text-xs font-medium text-indigo-300">
                Select a preset benchmark scenario:
              </span>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => handleScenarioChange('contradicted')}
                  className={`px-3 py-1 text-xs font-medium rounded-lg transition-colors ${
                    selectedScenario === 'contradicted'
                      ? 'bg-rose-500/20 text-rose-300 border border-rose-500/40'
                      : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
                  }`}
                >
                  Contradicted Example
                </button>
                <button
                  type="button"
                  onClick={() => handleScenarioChange('supported')}
                  className={`px-3 py-1 text-xs font-medium rounded-lg transition-colors ${
                    selectedScenario === 'supported'
                      ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
                      : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
                  }`}
                >
                  Supported Example
                </button>
              </div>
            </div>
          )}

          {/* Import JSON Mode */}
          {mode === 'import' && (
            <div className="border-2 border-dashed border-slate-700/80 hover:border-indigo-500/60 rounded-xl p-5 text-center bg-slate-950/40 transition-colors">
              <input
                type="file"
                id="json-upload"
                accept=".json"
                onChange={handleFileUpload}
                className="hidden"
              />
              <label
                htmlFor="json-upload"
                className="cursor-pointer flex flex-col items-center justify-center space-y-2"
              >
                <div className="w-10 h-10 rounded-full bg-indigo-500/10 flex items-center justify-center text-indigo-400">
                  <UploadCloud className="w-5 h-5" />
                </div>
                <div className="text-xs text-slate-300 font-medium">
                  {importFileName ? (
                    <span className="text-emerald-400 font-mono">Loaded: {importFileName}</span>
                  ) : (
                    <>
                      <span className="text-indigo-400 underline">Click to upload</span> or drag and drop AnswerInput JSON
                    </>
                  )}
                </div>
                <span className="text-[11px] text-slate-500 font-mono">Accepts valid AnswerInput JSON schema</span>
              </label>
            </div>
          )}

          {/* Question Input */}
          <div>
            <label className="block text-xs font-bold text-slate-300 uppercase tracking-wider mb-1.5">
              Original Question
            </label>
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="What question was the answer responding to?"
              className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-slate-100 placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 transition-all font-medium"
            />
          </div>

          {/* Answer Input */}
          <div>
            <label className="block text-xs font-bold text-slate-300 uppercase tracking-wider mb-1.5">
              Answer to Verify
            </label>
            <textarea
              rows={4}
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              placeholder="Paste the AI-generated or candidate response here. We will isolate claims and verify them against the evidence corpus."
              className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-slate-100 placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 transition-all font-medium leading-relaxed resize-y"
            />
          </div>

          {/* Optional Context */}
          <div>
            <label className="block text-xs font-bold text-slate-400 uppercase tracking-wider mb-1.5">
              Context <span className="text-slate-600 font-normal">(Optional)</span>
            </label>
            <input
              type="text"
              value={context}
              onChange={(e) => setContext(e.target.value)}
              placeholder="Domain notes, constraints, or document reference metadata..."
              className="w-full px-3.5 py-2 bg-slate-950/70 border border-slate-800/80 rounded-xl text-slate-300 placeholder-slate-600 text-xs focus:outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 transition-all"
            />
          </div>

          {/* Error Banner */}
          {errorMessage && (
            <div className="flex items-center space-x-2 p-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-300 text-xs">
              <AlertCircle className="w-4 h-4 flex-shrink-0 text-rose-400" />
              <span>{errorMessage}</span>
            </div>
          )}

          {/* Submit Area with SparkleButton */}
          <div className="pt-2 flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="text-xs text-slate-400 font-mono flex items-center space-x-1.5">
              <CheckCircle2 className="w-3.5 h-3.5 text-indigo-400" />
              <span>Checking against bundled reference corpus</span>
            </div>

            <SparkleButton
              type="submit"
              disabled={loading}
              onClick={handleSubmit}
            >
              {loading ? (
                <span className="flex items-center space-x-2">
                  <RefreshCw className="w-4 h-4 animate-spin text-purple-200" />
                  <span>Verifying claims...</span>
                </span>
              ) : (
                'Generate evidence review'
              )}
            </SparkleButton>
          </div>
        </form>
      </div>

      {/* Right Column: Workflow Guide Card */}
      <div className="lg:col-span-4 bg-gradient-to-b from-slate-900 via-slate-900/90 to-slate-950 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col justify-between h-full">
        <div>
          <span className="font-mono text-[11px] text-purple-400 font-bold tracking-wider uppercase">
            HOW IT WORKS
          </span>
          <h3 className="text-lg font-bold text-white mt-1 mb-2">
            Evidence, not guesswork.
          </h3>
          <p className="text-xs text-slate-300 leading-relaxed">
            Each factual assertion is isolated into atomic claims, checked against the reference corpus, evaluated for semantic entailment, and presented in an auditable ledger.
          </p>
        </div>

        <div className="mt-6 pt-5 border-t border-slate-800 space-y-3 font-mono text-xs">
          <div className="flex items-center space-x-3 text-slate-300">
            <span className="w-6 h-6 rounded-md bg-indigo-500/10 text-indigo-400 font-bold flex items-center justify-center text-[11px]">
              01
            </span>
            <span>EXTRACT ATOMIC CLAIMS</span>
          </div>

          <div className="flex items-center space-x-3 text-slate-300">
            <span className="w-6 h-6 rounded-md bg-purple-500/10 text-purple-400 font-bold flex items-center justify-center text-[11px]">
              02
            </span>
            <span>RETRIEVE RELEVANT PASSAGES</span>
          </div>

          <div className="flex items-center space-x-3 text-slate-300">
            <span className="w-6 h-6 rounded-md bg-pink-500/10 text-pink-400 font-bold flex items-center justify-center text-[11px]">
              03
            </span>
            <span>CLASSIFY VERDICTS & RATIONALE</span>
          </div>

          <div className="flex items-center space-x-3 text-slate-300">
            <span className="w-6 h-6 rounded-md bg-emerald-500/10 text-emerald-400 font-bold flex items-center justify-center text-[11px]">
              04
            </span>
            <span>REVISE & EXPORT AUDIT TRAIL</span>
          </div>
        </div>
      </div>
    </div>
  );
}
