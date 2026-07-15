import { AlertTriangle, CheckCircle2, Leaf } from "lucide-react";
import { ActionTimeline } from "@/components/diagnosis/ActionTimeline";
import { FeedbackPanel } from "@/components/diagnosis/FeedbackPanel";
import { SourceList } from "@/components/diagnosis/SourceList";
import { SectionHeader } from "@/components/layout/SectionHeader";
import { ConfidenceBadge } from "@/components/ui/confidence-badge";
import type { DiagnosisAnalyzeResponse } from "@/types/diagnosis";

interface DiagnosisReportViewProps {
  result: DiagnosisAnalyzeResponse;
}

function confidenceLevel(confidence: number): "high" | "medium" | "low" {
  if (confidence >= 0.8) return "high";
  if (confidence >= 0.55) return "medium";
  return "low";
}

const copy = {
  en: {
    cropFallback: "Crop not specified",
    confidence: "confidence",
    severity: "severity",
    actionPlan: "Action plan",
    options: "Organic and low-cost options",
    followUps: "Follow-up questions",
    sources: "Sources",
    actionLabels: {
      today: "Today",
      next_three_days: "Next 3 days",
      next_week: "Next week",
      prevention: "Prevention",
    },
  },
  hi: {
    cropFallback: "\u092b\u0938\u0932 \u0928\u093f\u0930\u094d\u0926\u093f\u0937\u094d\u091f \u0928\u0939\u0940\u0902",
    confidence: "\u0935\u093f\u0936\u094d\u0935\u093e\u0938",
    severity: "\u0917\u0902\u092d\u0940\u0930\u0924\u093e",
    actionPlan: "\u0915\u093e\u0930\u094d\u092f \u092f\u094b\u091c\u0928\u093e",
    options: "\u091c\u0948\u0935\u093f\u0915 \u0914\u0930 \u0915\u092e \u0932\u093e\u0917\u0924 \u0935\u093e\u0932\u0947 \u0935\u093f\u0915\u0932\u094d\u092a",
    followUps: "\u0905\u0928\u0941\u0935\u0930\u094d\u0924\u0940 \u092a\u094d\u0930\u0936\u094d\u0928",
    sources: "\u0938\u094d\u0930\u094b\u0924",
    actionLabels: {
      today: "\u0906\u091c",
      next_three_days: "\u0905\u0917\u0932\u0947 3 \u0926\u093f\u0928",
      next_week: "\u0905\u0917\u0932\u093e \u0938\u092a\u094d\u0924\u093e\u0939",
      prevention: "\u0930\u094b\u0915\u0925\u093e\u092e",
    },
  },
  bn: {
    cropFallback: "\u09ab\u09b8\u09b2 \u0989\u09b2\u09cd\u09b2\u09c7\u0996 \u0995\u09b0\u09be \u09b9\u09df\u09a8\u09bf",
    confidence: "\u0986\u09b8\u09cd\u09a5\u09be",
    severity: "\u0997\u09c1\u09b0\u09c1\u09a4\u09cd\u09ac",
    actionPlan: "\u0995\u09b0\u09a3\u09c0\u09df \u09aa\u09b0\u09bf\u0995\u09b2\u09cd\u09aa\u09a8\u09be",
    options: "\u099c\u09c8\u09ac \u0993 \u0995\u09ae \u0996\u09b0\u099a\u09c7\u09b0 \u09ac\u09bf\u0995\u09b2\u09cd\u09aa",
    followUps: "\u09aa\u09b0\u09ac\u09b0\u09cd\u09a4\u09c0 \u09aa\u09cd\u09b0\u09b6\u09cd\u09a8",
    sources: "\u0989\u09ce\u09b8",
    actionLabels: {
      today: "\u0986\u099c",
      next_three_days: "\u09aa\u09b0\u09ac\u09b0\u09cd\u09a4\u09c0 3 \u09a6\u09bf\u09a8",
      next_week: "\u09aa\u09b0\u09ac\u09b0\u09cd\u09a4\u09c0 \u09b8\u09aa\u09cd\u09a4\u09be\u09b9",
      prevention: "\u09aa\u09cd\u09b0\u09a4\u09bf\u09b0\u09cb\u09a7",
    },
  },
} as const;

export function DiagnosisReportView({ result }: DiagnosisReportViewProps) {
  const report = result.report;
  const lang = result.language === "hi" || result.language === "bn" ? result.language : "en";
  const t = copy[lang];
  const confidenceLabel = `${Math.round(report.confidence * 100)}% ${t.confidence}`;
  const hasActionPlan =
    report.action_plan.today.length > 0 ||
    report.action_plan.next_three_days.length > 0 ||
    report.action_plan.next_week.length > 0 ||
    report.action_plan.prevention.length > 0;
  const hasOptions = report.organic_options.length > 0 || report.low_cost_options.length > 0;
  const hasFollowUps = report.follow_up_questions.length > 0;
  const hasSources = report.sources.length > 0;
  const isSkipped = result.status === "safe_refusal" || result.status === "safe_skip";

  return (
    <div className="space-y-5">
      <section className="rounded-lg border bg-card p-5 shadow-sm">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-sm text-muted-foreground">{report.crop ?? t.cropFallback}</p>
            <h1 className="mt-1 text-2xl font-semibold">{report.detected_issue}</h1>
          </div>
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-md bg-primary/10 text-primary">
            <Leaf className="h-5 w-5" aria-hidden="true" />
          </div>
        </div>
        <div className="mt-4 flex flex-wrap gap-2">
          <ConfidenceBadge level={confidenceLevel(report.confidence)} label={confidenceLabel} />
          <span className="inline-flex rounded-md bg-muted px-2.5 py-1 text-xs font-semibold text-muted-foreground">
            {report.severity} {t.severity}
          </span>
          <span className="inline-flex rounded-md bg-muted px-2.5 py-1 text-xs font-semibold text-muted-foreground">
            {result.status}
          </span>
        </div>
        <p className="mt-4 text-sm leading-6 text-muted-foreground">{report.explanation}</p>
      </section>

      {hasActionPlan ? (
        <section className="space-y-3">
          <SectionHeader title={t.actionPlan} />
          <ActionTimeline plan={report.action_plan} labels={t.actionLabels} />
        </section>
      ) : null}

      {hasOptions || hasFollowUps ? (
        <section className="grid gap-3">
          {hasOptions ? (
            <div className="rounded-lg border bg-card p-4 shadow-sm">
              <CheckCircle2 className="h-5 w-5 text-primary" aria-hidden="true" />
              <h2 className="mt-3 text-base font-semibold">{t.options}</h2>
              <div className="mt-3 space-y-2 text-sm leading-6 text-muted-foreground">
                {[...report.organic_options, ...report.low_cost_options].map((item) => (
                  <p key={item}>{item}</p>
                ))}
              </div>
            </div>
          ) : null}

          {hasFollowUps ? (
            <div className="rounded-lg border bg-card p-4 shadow-sm">
              <AlertTriangle className="h-5 w-5 text-amber-600" aria-hidden="true" />
              <h2 className="mt-3 text-base font-semibold">{t.followUps}</h2>
              <ul className="mt-3 space-y-2">
                {report.follow_up_questions.map((question) => (
                  <li key={question} className="text-sm leading-6 text-muted-foreground">
                    {question}
                  </li>
                ))}
              </ul>
            </div>
          ) : null}
        </section>
      ) : null}

      {hasSources ? (
        <section className="space-y-3">
          <SectionHeader title={t.sources} />
          <SourceList sources={report.sources} />
        </section>
      ) : null}

      {!isSkipped ? <FeedbackPanel sessionId={result.session_id} /> : null}
    </div>
  );
}
