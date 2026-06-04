// ─────────────────────────────────────────────────────────────────────────────
// Types mirror the FastAPI backend contract exactly. Do not change the backend —
// these shapes match backend/schemas/*.py and backend/routes/*.py.
// ─────────────────────────────────────────────────────────────────────────────

// ── Auth ─────────────────────────────────────────────────────────────────────
// POST /auth/login  → OAuth2PasswordRequestForm (x-www-form-urlencoded)
// POST /auth/signup → JSON { username, password }
export interface Credentials {
  username: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

export interface User {
  username: string;
}

// ── Prediction ───────────────────────────────────────────────────────────────
// Patient profile features consumed by the ML model (schemas/prediction.py).
export interface PatientProfile {
  diabetes: 0 | 1;
  hypertension: 0 | 1;
  hospital_before: 0 | 1;
  age: number; // 0–120
  gender: 0 | 1; // 0 = Female, 1 = Male
  month: number; // 1–12
  infection_freq: number; // 0–50
}

// POST /predict/  → single bacterial species
export interface PredictionRequest extends PatientProfile {
  souches: string;
}

// POST /predict/batch → same patient, multiple species
export interface BatchPredictionRequest extends PatientProfile {
  souches_list: string[];
}

export type ResistanceLabel = 'Resistant' | 'Susceptible';

// Response for a single organism (schemas/prediction.py:PredictionResponse)
export interface PredictionResult {
  prediction: string; // overall: "Resistant" | "Susceptible"
  confidence: number; // 0–1
  explanation: string; // LLM-generated clinical explanation
  top_features: Record<string, number>; // SHAP feature importances
  suggestions: string[]; // recommended antibiotics
  antibiotic_predictions: Record<string, ResistanceLabel>;
  antibiotic_confidences: Record<string, number>;
}

// POST /predict/batch response: { results: { organism: PredictionResult } }
export interface BatchPredictionResponse {
  results: Record<string, PredictionResult>;
}

// ── Chat ─────────────────────────────────────────────────────────────────────
export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

// POST /chat/start | /chat/message
export interface ChatRequest {
  message?: string;
  prediction_context?: BatchPredictionResponse | null;
  session_id?: number | null;
}

// ChatResponse (schemas/chat.py)
export interface ChatResponse {
  reply: string;
  history: ChatMessage[];
  session_id: number;
}

// GET /chat/sessions
export interface ChatSessionSummary {
  id: number;
  title: string | null;
  created_at: string;
}

export interface ChatHistoryResponse {
  sessions: ChatSessionSummary[];
}

// ── Generic API error shape (FastAPI HTTPException) ───────────────────────────
export interface ApiError {
  detail: string;
}
