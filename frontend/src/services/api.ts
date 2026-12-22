import { PredictionItem } from '../types/prediction';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:7860';

export async function classifyCards(files: File[]): Promise<PredictionItem[]> {
  const formData = new FormData();
  files.forEach((file) => formData.append('files', file));

  const response = await fetch(`${API_BASE_URL}/predict`, {
    method: 'POST',
    body: formData,
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || 'Gagal memproses gambar di server.');
  }

  return data.results.map((item: Omit<PredictionItem, 'previewUrl'>, idx: number) => ({
    ...item,
    previewUrl: URL.createObjectURL(files[idx]),
  }));
}