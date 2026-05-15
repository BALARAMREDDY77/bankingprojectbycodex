import type { AdminDashboard } from "@/services/admin-api";

export const adminDashboard: AdminDashboard = {
  summary: {
    open_fraud_reports: 18,
    critical_alerts: 4,
    suspicious_users: 9,
    avg_agent_latency_ms: 842,
    failed_agent_runs: 3,
    security_events: 126,
  },
  fraud: {
    by_status: [
      { label: "open", value: 18 },
      { label: "under_review", value: 11 },
      { label: "confirmed", value: 6 },
    ],
    by_severity: [
      { label: "low", value: 22 },
      { label: "medium", value: 15 },
      { label: "high", value: 8 },
      { label: "critical", value: 4 },
    ],
    trend: [
      { label: "Mon", value: 7 },
      { label: "Tue", value: 11 },
      { label: "Wed", value: 9 },
      { label: "Thu", value: 14 },
      { label: "Fri", value: 10 },
    ],
  },
  ai: {
    latency_by_agent: [
      { label: "kyc", value: 620 },
      { label: "fraud", value: 890 },
      { label: "risk", value: 760 },
      { label: "support", value: 540 },
    ],
    status_distribution: [
      { label: "succeeded", value: 94 },
      { label: "failed", value: 3 },
      { label: "started", value: 5 },
    ],
    confidence_trend: [
      { label: "09:00", value: 0.81 },
      { label: "10:00", value: 0.84 },
      { label: "11:00", value: 0.79 },
      { label: "12:00", value: 0.86 },
    ],
    langsmith_enabled: true,
    langsmith_project: "enterprise-ai-banking-production",
  },
  bank_analytics: [
    { bank_id: "1", bank_name: "Northstar Bank", transactions: 12840, fraud_reports: 22, loan_applications: 318, alerts: 17 },
    { bank_id: "2", bank_name: "Axis Enterprise", transactions: 10450, fraud_reports: 14, loan_applications: 224, alerts: 11 },
    { bank_id: "3", bank_name: "Urban Cooperative", transactions: 6890, fraud_reports: 9, loan_applications: 141, alerts: 8 },
  ],
  risk_trend: [
    { label: "Jan", value: 34 },
    { label: "Feb", value: 41 },
    { label: "Mar", value: 38 },
    { label: "Apr", value: 45 },
    { label: "May", value: 39 },
  ],
  generated_at: new Date().toISOString(),
};
