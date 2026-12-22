import React, { useEffect, useRef, useState } from 'react';

interface CameraScannerProps {
  onCapture: (file: File) => void;
  isLoading: boolean;
}

export const CameraScanner: React.FC<CameraScannerProps> = ({ onCapture, isLoading }) => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [useBackCamera, setUseBackCamera] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let stream: MediaStream | null = null;

    async function initCamera() {
      setError(null);
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: useBackCamera ? 'environment' : 'user', width: { ideal: 1280 }, height: { ideal: 1280 } },
          audio: false,
        });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      } catch (err) {
        setError('Tidak dapat mengakses kamera: ' + (err as Error).message);
      }
    }

    initCamera();

    return () => {
      if (stream) {
        stream.getTracks().forEach((track) => track.stop());
      }
    };
  }, [useBackCamera]);

  const handleSnap = () => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!video || !canvas || !video.videoWidth) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const vw = video.videoWidth;
    const vh = video.videoHeight;
    const targetRatio = 2.5 / 3.5;

    let cropH = vh * 0.72;
    let cropW = cropH * targetRatio;
    if (cropW > vw * 0.85) {
      cropW = vw * 0.85;
      cropH = cropW / targetRatio;
    }

    canvas.width = Math.round(cropW);
    canvas.height = Math.round(cropH);
    ctx.drawImage(video, (vw - cropW) / 2, (vh - cropH) / 2, cropW, cropH, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        const file = new File([blob], `camera_scan_${Date.now()}.jpg`, { type: 'image/jpeg' });
        onCapture(file);
      },
      'image/jpeg',
      0.95
    );
  };

  return (
    <div>
      {error ? (
        <div className="p-6 rounded-xl bg-rose-50 dark:bg-rose-500/10 text-rose-600 dark:text-rose-400 text-xs text-center">
          {error}
        </div>
      ) : (
        <div className="relative w-full max-w-sm mx-auto overflow-hidden rounded-xl bg-black aspect-[3/4] flex items-center justify-center">
          <video ref={videoRef} autoPlay playsInline className="w-full h-full object-cover" />
          <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none p-5">
            <div className="card-guide-box w-48 sm:w-56 relative flex items-end justify-center p-2">
              <span className="bg-black/75 text-white text-[10px] font-semibold px-2.5 py-0.5 rounded-full">
                Align card inside frame
              </span>
            </div>
          </div>
        </div>
      )}

      <div className="flex justify-center gap-3 mt-4">
        <button
          type="button"
          onClick={() => setUseBackCamera((prev) => !prev)}
          className="px-4 py-2 rounded-xl bg-slate-100 dark:bg-slate-800 text-xs font-semibold text-slate-700 dark:text-slate-200"
        >
          Flip Camera
        </button>
        <button
          type="button"
          disabled={isLoading || !!error}
          onClick={handleSnap}
          className="px-5 py-2 rounded-xl bg-[#1D56D8] dark:bg-yellow-400 disabled:opacity-50 text-white dark:text-slate-950 text-xs font-bold shadow"
        >
          {isLoading ? 'Checking...' : 'Capture & Check Card'}
        </button>
      </div>
      <canvas ref={canvasRef} className="hidden" />
    </div>
  );
};