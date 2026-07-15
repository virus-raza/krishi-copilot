import { EmptyState } from "@/components/feedback/EmptyState";
import { PageHeader } from "@/components/layout/PageHeader";

export function InsightsPage() {
  return (
    <div className="space-y-5">
      <PageHeader title="Insights" description="Farm summaries and advisory signals will appear here." />
      <EmptyState
        title="Insights coming later"
        description="Weather trends, crop health patterns, and recommendations will be added after data flows exist."
      />
    </div>
  );
}
