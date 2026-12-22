export interface PredictionItem {
  filename: string;
  label: 'REAL' | 'FAKE';
  confidence: number;
  raw_score: number;
  previewUrl: string;
}