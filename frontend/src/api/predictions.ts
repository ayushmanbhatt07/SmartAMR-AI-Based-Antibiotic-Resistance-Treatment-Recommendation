import { apiClient } from './client';
import type {
  PredictionRequest,
  PredictionResult,
  BatchPredictionRequest,
  BatchPredictionResponse,
} from '../types';

export const predictionApi = {
  // POST /predict/ → single bacterial species.
  predict: (data: PredictionRequest): Promise<PredictionResult> =>
    apiClient.post<PredictionResult>('/predict/', data),

  // POST /predict/batch → same patient, multiple species.
  batchPredict: (data: BatchPredictionRequest): Promise<BatchPredictionResponse> =>
    apiClient.post<BatchPredictionResponse>('/predict/batch', data),
};
