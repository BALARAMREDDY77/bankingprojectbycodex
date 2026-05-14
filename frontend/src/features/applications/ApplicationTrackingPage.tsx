import { ProgressTimeline } from "@/components/charts/ProgressTimeline";

export function ApplicationTrackingPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Application tracking</h1>
        <p className="mt-1 text-sm text-muted-foreground">Track loan application milestones and review status.</p>
      </div>
      <section className="rounded-md border border-border bg-background p-5">
        <div className="mb-5 flex items-center justify-between">
          <div>
            <div className="font-medium">Personal loan application</div>
            <div className="text-sm text-muted-foreground">Application ID APP-2026-0184</div>
          </div>
          <span className="rounded-md bg-primary px-3 py-1 text-xs font-medium text-primary-foreground">In review</span>
        </div>
        <ProgressTimeline
          steps={[
            { label: "Submitted", status: "complete" },
            { label: "KYC verified", status: "complete" },
            { label: "Income review", status: "current" },
            { label: "Risk decision", status: "upcoming" },
            { label: "Offer generation", status: "upcoming" },
          ]}
        />
      </section>
    </div>
  );
}
