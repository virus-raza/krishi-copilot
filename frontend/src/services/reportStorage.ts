import type { DiagnosisAnalyzeResponse } from "@/types/diagnosis";

const keyPrefix = "krishi-copilot:diagnosis-report:";

export function saveDiagnosisReport(sessionId: string, report: DiagnosisAnalyzeResponse) {
  sessionStorage.setItem(`${keyPrefix}${sessionId}`, JSON.stringify(report));
}

export function loadDiagnosisReport(sessionId: string): DiagnosisAnalyzeResponse | null {
  const raw = sessionStorage.getItem(`${keyPrefix}${sessionId}`);
  if (!raw) {
    return null;
  }

  try {
    return JSON.parse(raw) as DiagnosisAnalyzeResponse;
  } catch {
    return null;
  }
}
