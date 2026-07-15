import type { LucideIcon } from "lucide-react";

interface SectionHeaderProps {
  title: string;
  actionLabel?: string;
  icon?: LucideIcon;
}

export function SectionHeader({ title, actionLabel, icon: Icon }: SectionHeaderProps) {
  return (
    <div className="flex items-center justify-between gap-3">
      <h2 className="text-base font-semibold">{title}</h2>
      {actionLabel ? (
        <button
          type="button"
          className="inline-flex items-center gap-1 text-sm font-medium text-primary"
        >
          <span>{actionLabel}</span>
          {Icon ? <Icon className="h-4 w-4" aria-hidden="true" /> : null}
        </button>
      ) : null}
    </div>
  );
}
