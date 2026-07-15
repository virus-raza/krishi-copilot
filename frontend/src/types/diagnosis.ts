export type SessionStatus = "draft" | "ready_for_analysis" | "completed" | "needs_clarification";
export type InputType = "text" | "image" | "voice" | "mixed";

export interface DiagnosisSessionCreate {
  language: string;
  crop?: string | null;
  input_type: InputType;
  query_text?: string | null;
  image_uri?: string | null;
  audio_uri?: string | null;
  location_name?: string | null;
}

export interface DiagnosisSession {
  id: string;
  language: string;
  crop: string | null;
  status: SessionStatus;
  input_type: InputType;
  query_text: string | null;
  image_uri: string | null;
  audio_uri: string | null;
  location_name: string | null;
  confidence: number | null;
  created_at: string;
  updated_at: string;
}

export interface DiagnosisSessionList {
  items: DiagnosisSession[];
  total: number;
}

export interface DiagnosisAnalyzeRequest {
  session_id?: string | null;
  language: string;
  text?: string | null;
  crop?: string | null;
  image_uri?: string | null;
  audio_uri?: string | null;
  location_name?: string | null;
  soil_info?: string | null;
  weather_summary?: string | null;
}

export interface ActionPlan {
  today: string[];
  next_three_days: string[];
  next_week: string[];
  prevention: string[];
}

export interface DiagnosisReport {
  crop: string | null;
  detected_issue: string;
  confidence: number;
  severity: string;
  explanation: string;
  action_plan: ActionPlan;
  organic_options: string[];
  low_cost_options: string[];
  preventive_measures: string[];
  follow_up_questions: string[];
  sources: Array<{
    content?: string;
    source?: string;
    title?: string;
    score?: number;
    metadata?: Record<string, unknown>;
  }>;
}

export interface DiagnosisAnalyzeResponse {
  status: string;
  mode: string;
  session_id: string | null;
  language: string;
  report: DiagnosisReport;
  prompt_version: string;
  guardrails: string[];
}

export type FeedbackRating = "useful" | "not_useful" | "incorrect";

export interface FeedbackCreate {
  rating: FeedbackRating;
  comment?: string | null;
}

export interface FeedbackResponse {
  id: string;
  session_id: string;
  rating: FeedbackRating;
  comment: string | null;
  created_at: string;
}

export interface UploadResponse {
  uri: string;
  path: string;
  content_type: string;
  size_bytes: number;
}

export interface VisionAnalysisResponse {
  status: string;
  provider: string;
  result: {
    crop: string | null;
    visible_symptoms: string[];
    possible_issues: string[];
    confidence: number | null;
  };
  message: string;
}

export interface SpeechTranscriptionResponse {
  status: string;
  provider: string;
  result: {
    transcript: string;
    detected_language: string | null;
    confidence: number | null;
  };
  message: string;
}

export interface WeatherContextResponse {
  status: string;
  provider: string;
  result: {
    location_name: string | null;
    summary: string | null;
    temperature_c: number | null;
    humidity_percent: number | null;
    rainfall_mm: number | null;
  };
  message: string;
}
