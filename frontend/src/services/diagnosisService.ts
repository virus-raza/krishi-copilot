import { apiGet, apiPatch, apiPost, apiUpload } from "@/services/apiClient";
import type {
  DiagnosisAnalyzeRequest,
  DiagnosisAnalyzeResponse,
  DiagnosisSession,
  DiagnosisSessionCreate,
  DiagnosisSessionList,
  FeedbackCreate,
  FeedbackResponse,
  SpeechTranscriptionResponse,
  UploadResponse,
  VisionAnalysisResponse,
  WeatherContextResponse,
} from "@/types/diagnosis";

export function createSession(payload: DiagnosisSessionCreate) {
  return apiPost<DiagnosisSession, DiagnosisSessionCreate>("/sessions", payload);
}

export function listSessions() {
  return apiGet<DiagnosisSessionList>("/sessions");
}

export function updateSessionStatus(sessionId: string, status: DiagnosisSession["status"]) {
  return apiPatch<DiagnosisSession, { status: DiagnosisSession["status"] }>(`/sessions/${sessionId}`, {
    status,
  });
}

export function analyzeDiagnosis(payload: DiagnosisAnalyzeRequest) {
  return apiPost<DiagnosisAnalyzeResponse, DiagnosisAnalyzeRequest>("/diagnosis/analyze", payload);
}

export function submitFeedback(sessionId: string, payload: FeedbackCreate) {
  return apiPost<FeedbackResponse, FeedbackCreate>(`/sessions/${sessionId}/feedback`, payload);
}

export function uploadMedia(file: File | Blob, filename: string) {
  return apiUpload<UploadResponse>("/uploads", file, filename);
}

export function analyzeImage(payload: {
  image: { uri: string; content_type: string; size_bytes: number };
  language: string;
  crop_hint?: string | null;
}) {
  return apiPost<VisionAnalysisResponse, typeof payload>("/vision/analyze", payload);
}

export function transcribeAudio(payload: {
  audio: { uri: string; content_type: string; size_bytes: number };
  expected_language?: string | null;
}) {
  return apiPost<SpeechTranscriptionResponse, typeof payload>("/speech/transcribe", payload);
}

export function getWeatherContext(payload: {
  latitude?: number | null;
  longitude?: number | null;
  location_name?: string | null;
}) {
  return apiPost<WeatherContextResponse, typeof payload>("/weather/context", payload);
}
