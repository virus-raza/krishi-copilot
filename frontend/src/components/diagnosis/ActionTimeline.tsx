import type { ActionPlan } from "@/types/diagnosis";

type ActionPlanLabels = Record<keyof ActionPlan, string>;

const defaultLabels: ActionPlanLabels = {
  today: "Today",
  next_three_days: "Next 3 days",
  next_week: "Next week",
  prevention: "Prevention",
};

const sections: Array<keyof ActionPlan> = ["today", "next_three_days", "next_week", "prevention"];

interface ActionTimelineProps {
  plan: ActionPlan;
  labels?: ActionPlanLabels;
}

export function ActionTimeline({ plan, labels = defaultLabels }: ActionTimelineProps) {
  return (
    <div className="space-y-3">
      {sections.map((section) => (
        <div key={section} className="rounded-lg border bg-card p-4 shadow-sm">
          <h3 className="text-sm font-semibold">{labels[section]}</h3>
          <ul className="mt-3 space-y-2">
            {plan[section].map((item) => (
              <li key={item} className="text-sm leading-6 text-muted-foreground">
                {item}
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}
