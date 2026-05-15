import { apiClient } from "@/services/http";

export type AdminMetricPoint = {
  label: string;
  value: number;
};

export type AdminDashboard = {
  summary: {
    open_fraud_reports: number;
    critical_alerts: number;
    suspicious_users: number;
    avg_agent_latency_ms: number;
    failed_agent_runs: number;
    security_events: number;
  };
  fraud: {
    by_status: AdminMetricPoint[];
    by_severity: AdminMetricPoint[];
    trend: AdminMetricPoint[];
  };
  ai: {
    latency_by_agent: AdminMetricPoint[];
    status_distribution: AdminMetricPoint[];
    confidence_trend: AdminMetricPoint[];
    langsmith_enabled: boolean;
    langsmith_project: string;
  };
  bank_analytics: Array<{
    bank_id: string | null;
    bank_name: string;
    transactions: number;
    fraud_reports: number;
    loan_applications: number;
    alerts: number;
  }>;
  risk_trend: AdminMetricPoint[];
  generated_at: string;
};

export async function fetchAdminDashboard() {
  const response = await apiClient.get<AdminDashboard>("/admin/observability/dashboard");
  return response.data;
}

export async function fetchAgentTraces(search?: string) {
  const response = await apiClient.get("/admin/observability/traces", { params: { search } });
  return response.data;
}

export async function fetchAuditLogs(search?: string) {
  const response = await apiClient.get("/admin/observability/audit-logs", { params: { search } });
  return response.data;
}
