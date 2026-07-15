import type { DiagnosisReport } from "@/types/diagnosis";

interface SourceListProps {
  sources: DiagnosisReport["sources"];
}

export function SourceList({ sources }: SourceListProps) {
  if (sources.length === 0) {
    return (
      <div className="rounded-lg border border-dashed bg-card p-4 text-sm text-muted-foreground">
        No retrieved sources were attached to this mock report.
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {sources.map((source, index) => (
        <article key={`${source.title}-${index}`} className="rounded-lg border bg-card p-4 shadow-sm">
          <h3 className="text-sm font-semibold">{source.title ?? "Knowledge source"}</h3>
          <p className="mt-1 text-xs text-muted-foreground">{source.source ?? "Unknown source"}</p>
          {source.content ? (
            <p className="mt-3 line-clamp-4 text-sm leading-6 text-muted-foreground">{source.content}</p>
          ) : null}
        </article>
      ))}
    </div>
  );
}
