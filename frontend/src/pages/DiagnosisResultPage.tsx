import { Link, useParams } from "react-router-dom";
import { DiagnosisReportView } from "@/components/diagnosis/DiagnosisReportView";
import { EmptyState } from "@/components/feedback/EmptyState";
import { PageHeader } from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { loadDiagnosisReport } from "@/services/reportStorage";

export function DiagnosisResultPage() {
  const { sessionId } = useParams();
  const result = sessionId ? loadDiagnosisReport(sessionId) : null;

  if (!sessionId || !result) {
    return (
      <div className="space-y-5">
        <PageHeader title="Diagnosis report" description="The report is not available in this browser session." />
        <EmptyState
          title="No report found"
          description="Run a new diagnosis to generate a mock report."
        />
        <Button asChild className="w-full">
          <Link to="/ask">Start diagnosis</Link>
        </Button>
      </div>
    );
  }

  return <DiagnosisReportView result={result} />;
}
