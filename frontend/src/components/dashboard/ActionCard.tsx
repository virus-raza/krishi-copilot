import type { LucideIcon } from "lucide-react";
import { cn } from "@/utils/cn";

interface ActionCardProps {
  icon: LucideIcon;
  title: string;
  description: string;
  tone?: "default" | "primary";
  onClick?: () => void;
}

export function ActionCard({ icon: Icon, title, description, tone = "default", onClick }: ActionCardProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "group flex min-h-28 w-full items-center gap-4 rounded-lg border bg-card p-4 text-left shadow-sm transition hover:border-primary/40 hover:shadow-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
        tone === "primary" && "border-primary/25 bg-primary text-primary-foreground",
      )}
    >
      <span
        className={cn(
          "flex h-12 w-12 shrink-0 items-center justify-center rounded-md bg-primary/10 text-primary",
          tone === "primary" && "bg-white/15 text-primary-foreground",
        )}
      >
        <Icon className="h-6 w-6" aria-hidden="true" />
      </span>
      <span className="min-w-0">
        <span className="block text-base font-semibold">{title}</span>
        <span
          className={cn(
            "mt-1 block text-sm leading-5 text-muted-foreground",
            tone === "primary" && "text-primary-foreground/85",
          )}
        >
          {description}
        </span>
      </span>
    </button>
  );
}
