import React, { useRef } from 'react';

interface UploadZoneProps {
  files: File[];
  onAddFiles: (newFiles: File[]) => void;
  onClear: () => void;
  onAnalyze: () => void;
  onSwitchToCamera: () => void;
  isLoading: boolean;
}

export const UploadZone: React.FC<UploadZoneProps> = ({
  files,
  onAddFiles,
  onClear,
  onAnalyze,
  onSwitchToCamera,
  isLoading,
}) => {
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files) return;
    const valid = Array.from(e.target.files).filter((f) => f.type.startsWith('image/'));
    onAddFiles(valid);
  };

  const handleDrop = (e: React.DragEvent<HTMLLabelElement>) => {
    e.preventDefault();
    const valid = Array.from(e.dataTransfer.files).filter((f) => f.type.startsWith('image/'));
    onAddFiles(valid);
  };

  return (
    <div>
      <label
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
        className="flex flex-col items-center justify-center text-center border-2 border-dashed border-blue-300 dark:border-slate-700 hover:border-[#1D56D8] dark:hover:border-yellow-400 rounded-xl p-8 cursor-pointer transition bg-blue-50/30 dark:bg-slate-950/40"
      >
        <div className="w-12 h-12 rounded-xl bg-blue-100 dark:bg-slate-800 text-[#1D56D8] dark:text-yellow-400 flex items-center justify-center mb-3">
          <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
            />
          </svg>
        </div>
        <span className="font-bold text-sm sm:text-base text-slate-900 dark:text-white">
          Drag & drop your card image here
        </span>
        <span className="text-xs text-slate-500 dark:text-slate-400 mt-1 max-w-sm">
          or use the buttons below — JPG, PNG or WEBP up to 10 MB. Select several files to analyze a batch.
        </span>
        <input ref={inputRef} type="file" accept="image/*" multiple onChange={handleFileChange} className="hidden" />
      </label>

      <div className="grid grid-cols-1 sm:grid-cols-12 gap-3 mt-4">
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          className="sm:col-span-8 py-2.5 px-4 rounded-xl bg-[#1D56D8] hover:bg-[#1746B3] dark:bg-yellow-400 dark:hover:bg-yellow-300 text-white dark:text-slate-950 font-bold text-sm flex items-center justify-center gap-2 shadow-sm transition"
        >
          Upload Image
        </button>
        <button
          type="button"
          onClick={onSwitchToCamera}
          className="sm:col-span-4 py-2.5 px-4 rounded-xl bg-white dark:bg-slate-800 hover:bg-slate-50 dark:hover:bg-slate-700 border border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-200 font-semibold text-sm flex items-center justify-center gap-2 transition"
        >
          Use Camera
        </button>
      </div>

      {files.length > 0 && (
        <div className="mt-5 pt-5 border-t border-slate-200 dark:border-slate-800">
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-bold text-slate-700 dark:text-slate-300">
              {files.length} card(s) ready
            </span>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={onClear}
                className="px-3 py-1.5 text-xs font-medium rounded-lg bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300"
              >
                Clear
              </button>
              <button
                type="button"
                disabled={isLoading}
                onClick={onAnalyze}
                className="px-4 py-1.5 text-xs font-bold rounded-lg bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white shadow-sm transition"
              >
                {isLoading ? 'Analyzing...' : 'Analyze Batch Now'}
              </button>
            </div>
          </div>

          <div className="grid grid-cols-4 sm:grid-cols-6 gap-2.5">
            {files.map((file, idx) => (
              <div
                key={`${file.name}-${idx}`}
                className="rounded-lg overflow-hidden border border-slate-200 dark:border-slate-700 aspect-[2.5/3.5] bg-slate-100 dark:bg-slate-800"
              >
                <img src={URL.createObjectURL(file)} alt={file.name} className="w-full h-full object-cover" />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};