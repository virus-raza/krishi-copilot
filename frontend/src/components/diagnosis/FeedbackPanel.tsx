import { useState } from "react";
import { Button } from "@/components/ui/button";
import { submitFeedback } from "@/services/diagnosisService";
import type { FeedbackRating } from "@/types/diagnosis";

interface FeedbackPanelProps {
  sessionId: string | null;
}

const ratings: Array<{ value: FeedbackRating; label: string }> = [
  { value: "useful", label: "Useful" },
  { value: "not_useful", label: "Not useful" },
  { value: "incorrect", label: "Incorrect" },
];

export function FeedbackPanel({ sessionId }: FeedbackPanelProps) {
  const [rating, setRating] = useState<FeedbackRating>("useful");
  const [comment, setComment] = useState("");
  const [status, setStatus] = useState<"idle" | "submitting" | "submitted" | "error">("idle");

  async function handleSubmit() {
    if (!sessionId) return;
    setStatus("submitting");
    try {
      await submitFeedback(sessionId, { rating, comment: comment || null });
      setStatus("submitted");
    } catch {
      setStatus("error");
    }
  }

  return (
    <section className="rounded-lg border bg-card p-4 shadow-sm">
      <h2 className="text-base font-semibold">Feedback</h2>
      <p className="mt-2 text-sm leading-6 text-muted-foreground">
        Help improve future recommendations.
      </p>

      <div className="mt-4 grid grid-cols-3 gap-2">
        {ratings.map((item) => (
          <button
            key={item.value}
            type="button"
            onClick={() => setRating(item.value)}
            className={`rounded-md border px-2 py-2 text-sm font-medium ${
              rating === item.value ? "border-primary bg-primary/10 text-primary" : "bg-card"
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      <textarea
        value={comment}
        onChange={(event) => setComment(event.target.value)}
        rows={3}
        placeholder="Optional comment"
        className="mt-3 w-full resize-none rounded-md border bg-card px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-ring"
      />

      <Button
        type="button"
        className="mt-3 w-full"
        disabled={!sessionId || status === "submitting" || status === "submitted"}
        onClick={handleSubmit}
      >
        {status === "submitted" ? "Feedback saved" : "Submit feedback"}
      </Button>

      {status === "error" ? (
        <p className="mt-2 text-sm text-destructive">Feedback could not be saved. Please try again.</p>
      ) : null}
    </section>
  );
}
