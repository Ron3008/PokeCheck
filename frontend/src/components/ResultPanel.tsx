import React from 'react';
import { PredictionItem } from '../types/prediction';

interface ResultPanelProps {
  results: PredictionItem[];
  isLoading: boolean;
  onReset: () => void;
}

export const ResultPanel: React.FC<ResultPanelProps> = ({ results, isLoading, onReset }) => {
  if (isLoading) {
    return (
      <div className="py-14 text-center">
        <div className="inline-block w-8 h-8 border-4 border-[#1D56D8] dark:border-yellow-400 border-t-transparent rounded-full animate-spin" />
        <p className="text-xs font-semibold text-slate-600 dark:text-slate-300 mt-3">
          Running ResNet50 inference...
        </p>
      </div>
    );
  }

  if (results.length > 0) {
    return (
      <div>
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-bold text-base text-slate-900 dark:text-white">Prediction Results</h3>
          <button
            type="button"
            onClick={onReset}
            className="text-xs font-semibold text-[#1D56D8] dark:text-yellow-400 hover:underline"
          >
            Reset
          </button>
        </div>
        <div className="space-y-3 max-h-[540px] overflow-y-auto pr-1">
          {results.map((item, idx) => {
            const isReal = item.label === 'REAL';
            return (
              <div
                key={`${item.filename}-${idx}`}
                className={`flex items-center gap-3.5 p-3 rounded-xl border ${
                  isReal
                    ? 'bg-emerald-50/70 dark:bg-emerald-500/10 border-emerald-200 dark:border-emerald-500/30'
                    : 'bg-rose-50/70 dark:bg-rose-500/10 border-rose-200 dark:border-rose-500/30'
                }`}
              >
                <img
                  src={item.previewUrl}
                  alt={item.filename}
                  className="w-12 h-16 object-cover rounded-lg border border-slate-200 dark:border-slate-700 shrink-0"
                />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-bold text-sm text-slate-900 dark:text-white">
                      {isReal ? 'Authentic Card' : 'Fake / Reprint'}
                    </span>
                    <span
                      className={`font-extrabold text-base ${
                        isReal ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'
                      }`}
                    >
                      {item.confidence}%
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-500 dark:text-slate-400 truncate mt-0.5">{item.filename}</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="relative rounded-xl overflow-hidden bg-slate-100 dark:bg-slate-800 aspect-[16/10] mb-5 border border-slate-200 dark:border-slate-700">
        <span className="absolute top-3 left-3 z-10 px-2.5 py-0.5 rounded-md bg-[#1D56D8] text-white text-[10px] font-extrabold tracking-wider uppercase shadow">
          SAMPLE
        </span>
        <div className="w-full h-full bg-gradient-to-br from-amber-200 via-emerald-200 to-indigo-300 dark:from-slate-800 dark:via-indigo-950 dark:to-slate-900 p-4 flex flex-col justify-between">
          <div className="flex justify-between items-center bg-white/80 dark:bg-slate-900/80 backdrop-blur px-3 py-1 rounded-lg">
            <span className="font-extrabold text-xs text-slate-900 dark:text-white">TRAINER · Marnie</span>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-rose-500 text-white">Supporter</span>
          </div>
          <div className="my-auto text-center">
            <div className="inline-block px-3 py-1 rounded-full bg-white/70 dark:bg-slate-900/70 text-[11px] font-semibold text-slate-700 dark:text-slate-300">
              Holo Foil Texture & Micro-Print Sample
            </div>
          </div>
        </div>
      </div>

      <h3 className="font-bold text-base text-slate-900 dark:text-white mb-3">Example result you'll get</h3>

      <div className="flex items-center justify-between px-4 py-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-500/10 border border-emerald-200 dark:border-emerald-500/30 mb-3">
        <span className="font-bold text-sm text-emerald-900 dark:text-emerald-300">Authentic Card</span>
        <span className="font-extrabold text-lg text-emerald-600 dark:text-emerald-400">97.7%</span>
      </div>

      <p className="text-[11px] text-slate-500 dark:text-slate-400 leading-relaxed mb-5">
        Illustrative example only — your actual result is computed by the ResNet50 model from the image you upload.
      </p>

      <div className="border-t border-slate-100 dark:border-slate-800 pt-4">
        <h4 className="font-bold text-xs uppercase tracking-wider text-slate-800 dark:text-slate-200 mb-3">
          What the model inspects
        </h4>
        <ul className="space-y-2.5 text-xs text-slate-600 dark:text-slate-400">
          <li className="flex items-center gap-2.5">
            <span className="w-5 h-5 rounded-full bg-blue-50 dark:bg-slate-800 text-[#1D56D8] dark:text-yellow-400 flex items-center justify-center font-bold">
              ⌖
            </span>
            Card texture, holo pattern and print quality
          </li>
          <li className="flex items-center gap-2.5">
            <span className="w-5 h-5 rounded-full bg-blue-50 dark:bg-slate-800 text-[#1D56D8] dark:text-yellow-400 flex items-center justify-center font-bold">
              ✓
            </span>
            Font rendering and alignment of official prints
          </li>
          <li className="flex items-center gap-2.5">
            <span className="w-5 h-5 rounded-full bg-rose-50 dark:bg-slate-800 text-rose-500 flex items-center justify-center font-bold">
              ◎
            </span>
            Artifacts typical of counterfeit reprints
          </li>
        </ul>
      </div>
    </div>
  );
};