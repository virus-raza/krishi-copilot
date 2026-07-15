import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Clock, Leaf } from "lucide-react";
import { EmptyState } from "@/components/feedback/EmptyState";
import { LoadingState } from "@/components/feedback/LoadingState";
import { PageHeader } from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { listSessions } from "@/services/diagnosisService";
import type { DiagnosisSession } from "@/types/diagnosis";

function formatDate(value: string) {
  return new Intl.DateTimeFormat("en", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));
}

export function HistoryPage() {
  const [sessions, setSessions] = useState<DiagnosisSession[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let ignore = false;

    async function load() {
      try {
        const response = await listSessions();
        if (!ignore) {
          setSessions(response.items);
        }
      } catch (caught) {
        if (!ignore) {
          setError(caught instanceof Error ? caught.message : "Could not load history.");
        }
      } finally {
        if (!ignore) {
          setIsLoading(false);
        }
      }
    }

    load();
    return () => {
      ignore = true;
    };
  }, []);

  return (
    <div className="space-y-5">
      <PageHeader title="History" description="Saved diagnosis sessions from this backend." />

      {isLoading ? <LoadingState label="Loading diagnosis sessions..." /> : null}

      {error ? (
        <div className="rounded-lg border border-destructive/30 bg-destructive/10 p-3 text-sm text-destructive">
          {error}
        </div>
      ) : null}

      {!isLoading && !error && sessions.length === 0 ? (
        <EmptyState
          title="No saved sessions"
          description="Run a diagnosis and it will appear here."
        />
      ) : null}

      <div className="space-y-3">
        {sessions.map((session) => (
          <article key={session.id} className="rounded-lg border bg-card p-4 shadow-sm">
            <div className="flex items-start gap-3">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-primary/10 text-primary">
                <Leaf className="h-5 w-5" aria-hidden="true" />
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-3">
                  <h2 className="truncate text-base font-semibold">
                    {session.crop || "Crop not specified"}
                  </h2>
                  <span className="rounded-md bg-muted px-2 py-1 text-xs text-muted-foreground">
                    {session.status}
                  </span>
                </div>
                <p className="mt-2 line-clamp-2 text-sm leading-5 text-muted-foreground">
                  {session.query_text || "No description saved."}
                </p>
                <div className="mt-3 flex items-center gap-2 text-xs text-muted-foreground">
                  <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>{formatDate(session.created_at)}</span>
                </div>
              </div>
            </div>
          </article>
        ))}
      </div>

      <Button asChild className="w-full">
        <Link to="/ask">Start new diagnosis</Link>
      </Button>
    </div>
  );
}
