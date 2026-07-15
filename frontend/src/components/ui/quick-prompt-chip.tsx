import type { PropsWithChildren } from "react";

interface QuickPromptChipProps {
  onClick?: () => void;
}

export function QuickPromptChip({ children, onClick }: PropsWithChildren<QuickPromptChipProps>) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="shrink-0 rounded-md border bg-card px-3 py-2 text-sm font-medium text-card-foreground shadow-sm transition hover:border-primary/40 hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
    >
      {children}
    </button>
  );
}
