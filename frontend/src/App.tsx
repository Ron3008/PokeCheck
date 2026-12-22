import React, { useEffect, useState } from 'react';
import { Navbar } from './components/Navbar';
import { UploadZone } from './components/UploadZone';
import { CameraScanner } from './components/CameraScanner';
import { ResultPanel } from './components/ResultPanel';
import { classifyCards } from './services/api';
import { PredictionItem } from './types/prediction';

export default function App() {
  const [isDark, setIsDark] = useState(false);
  const [mode, setMode] = useState<'upload' | 'camera'>('upload');
  const [queuedFiles, setQueuedFiles] = useState<File[]>([]);
  const [results, setResults] = useState<PredictionItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    const root = document.documentElement;
    if (isDark) {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
  }, [isDark]);

  const handleRunInference = async (filesToProcess: File[]) => {
    if (filesToProcess.length === 0) return;
    setIsLoading(true);
    try {
      const predictions = await classifyCards(filesToProcess);
      setResults((prev) => [...predictions, ...prev]);
    } catch (err) {
      alert((err as Error).message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-[#F8FAFC] dark:bg-slate-950 text-slate-900 dark:text-slate-100 min-h-screen transition-colors duration-200">
      <Navbar isDark={isDark} onToggleTheme={() => setIsDark((prev) => !prev)} />

      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-8 md:py-12">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div className="lg:col-span-7 space-y-6">
            <div>
              <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-50 dark:bg-yellow-400/10 border border-blue-200 dark:border-yellow-400/30 text-[#1849B8] dark:text-yellow-300 text-xs font-semibold mb-3">
                <span>✦</span> AI-powered authenticity check
              </div>
              <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-tight">
                Detect Your Pokémon Cards Authenticity Using AI
              </h1>
              <p className="text-slate-600 dark:text-slate-400 text-sm sm:text-base mt-3 leading-relaxed">
                Not sure if that card is the real deal? Upload one or several card photos, or snap them with your camera — our ResNet50 vision model analyzes print texture, fonts and holo patterns to tell you whether each Pokémon card looks Authentic or Fake.
              </p>
            </div>

            <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-5 sm:p-6 shadow-sm">
              <div className="flex gap-2 mb-4">
                <button
                  type="button"
                  onClick={() => setMode('upload')}
                  className={`flex-1 py-2 px-3 rounded-xl text-xs sm:text-sm transition ${
                    mode === 'upload'
                      ? 'font-bold bg-[#1D56D8] dark:bg-yellow-400 text-white dark:text-slate-950'
                      : 'font-semibold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300'
                  }`}
                >
                  Batch Upload Image
                </button>
                <button
                  type="button"
                  onClick={() => setMode('camera')}
                  className={`flex-1 py-2 px-3 rounded-xl text-xs sm:text-sm transition ${
                    mode === 'camera'
                      ? 'font-bold bg-[#1D56D8] dark:bg-yellow-400 text-white dark:text-slate-950'
                      : 'font-semibold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300'
                  }`}
                >
                  Use Camera Scanner
                </button>
              </div>

              {mode === 'upload' ? (
                <UploadZone
                  files={queuedFiles}
                  onAddFiles={(newFiles) => setQueuedFiles((prev) => [...prev, ...newFiles])}
                  onClear={() => setQueuedFiles([])}
                  onAnalyze={() => handleRunInference(queuedFiles)}
                  onSwitchToCamera={() => setMode('camera')}
                  isLoading={isLoading}
                />
              ) : (
                <CameraScanner onCapture={(file) => handleRunInference([file])} isLoading={isLoading} />
              )}
            </div>
          </div>

          <div className="lg:col-span-5">
            <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-5 shadow-sm">
              <ResultPanel results={results} isLoading={isLoading} onReset={() => setResults([])} />
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}