import { cn } from "@/utils/cn";

interface ConfidenceBadgeProps {
  level: "high" | "medium" | "low";
  label: string;
}

const levelClasses = {
  high: "bg-primary/10 text-primary",
  medium: "bg-amber-100 text-amber-800",
  low: "bg-destructive/10 text-destructive",
};

export function ConfidenceBadge({ level, label }: ConfidenceBadgeProps) {
  return (
    <span className={cn("inline-flex rounded-md px-2.5 py-1 text-xs font-semibold", levelClasses[level])}>
      {label}
    </span>
  );
}
