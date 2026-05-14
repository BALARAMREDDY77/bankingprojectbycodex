import { CheckCircle2, Circle, Clock3 } from "lucide-react";

import type { ApplicationProgress } from "@/types/domain";

const iconMap = {
  complete: CheckCircle2,
  current: Clock3,
  upcoming: Circle,
};

export function ProgressTimeline({ steps }: { steps: ApplicationProgress[] }) {
  return (
    <ol className="space-y-3">
      {steps.map((step) => {
        const Icon = iconMap[step.status];
        return (
          <li key={step.label} className="flex items-center gap-3 text-sm">
            <Icon className="h-4 w-4 text-primary" />
            <span className={step.status === "upcoming" ? "text-muted-foreground" : "text-foreground"}>
              {step.label}
            </span>
          </li>
        );
      })}
    </ol>
  );
}
