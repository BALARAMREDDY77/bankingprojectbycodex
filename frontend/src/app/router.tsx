import { createBrowserRouter } from "react-router-dom";

import { AppShell } from "@/components/shell/AppShell";
import { AdminShell } from "@/components/admin/AdminShell";
import { AIMetricsPage } from "@/features/admin/pages/AIMetricsPage";
import { AdminOverviewPage } from "@/features/admin/pages/AdminOverviewPage";
import { AgentTracesPage } from "@/features/admin/pages/AgentTracesPage";
import { BankAnalyticsPage } from "@/features/admin/pages/BankAnalyticsPage";
import { FraudAnalyticsPage } from "@/features/admin/pages/FraudAnalyticsPage";
import { RiskTrendPage } from "@/features/admin/pages/RiskTrendPage";
import { SecurityEventsPage } from "@/features/admin/pages/SecurityEventsPage";
import { RealtimeAlertsPage } from "@/features/admin/pages/RealtimeAlertsPage";
import { AlertsPage } from "@/features/alerts/AlertsPage";
import { ApplicationTrackingPage } from "@/features/applications/ApplicationTrackingPage";
import { AssistantPage } from "@/features/assistant/AssistantPage";
import { AuthPage } from "@/features/auth/AuthPage";
import { AnalyticsPage } from "@/features/analytics/AnalyticsPage";
import { DashboardPage } from "@/features/dashboard/DashboardPage";
import { DocumentUploadPage } from "@/features/documents/DocumentUploadPage";
import { LoanEligibilityPage } from "@/features/loans/LoanEligibilityPage";
import { ProfileSettingsPage } from "@/features/profile/ProfileSettingsPage";
import { AdminRoute } from "@/routes/AdminRoute";
import { ProtectedRoute } from "@/routes/ProtectedRoute";
import { PublicRoute } from "@/routes/PublicRoute";

export const router = createBrowserRouter([
  {
    path: "/",
    element: (
      <PublicRoute>
        <AuthPage mode="login" />
      </PublicRoute>
    ),
  },
  {
    path: "/login",
    element: (
      <PublicRoute>
        <AuthPage mode="login" />
      </PublicRoute>
    ),
  },
  {
    path: "/register",
    element: (
      <PublicRoute>
        <AuthPage mode="register" />
      </PublicRoute>
    ),
  },
  {
    path: "/app",
    element: (
      <ProtectedRoute>
        <AppShell>
          <DashboardPage />
        </AppShell>
      </ProtectedRoute>
    ),
  },
  {
    path: "/app/documents",
    element: <ProtectedRoute><AppShell><DocumentUploadPage /></AppShell></ProtectedRoute>,
  },
  {
    path: "/app/loans",
    element: <ProtectedRoute><AppShell><LoanEligibilityPage /></AppShell></ProtectedRoute>,
  },
  {
    path: "/app/assistant",
    element: <ProtectedRoute><AppShell><AssistantPage /></AppShell></ProtectedRoute>,
  },
  {
    path: "/app/applications",
    element: <ProtectedRoute><AppShell><ApplicationTrackingPage /></AppShell></ProtectedRoute>,
  },
  {
    path: "/app/analytics",
    element: <ProtectedRoute><AppShell><AnalyticsPage /></AppShell></ProtectedRoute>,
  },
  {
    path: "/app/alerts",
    element: <ProtectedRoute><AppShell><AlertsPage /></AppShell></ProtectedRoute>,
  },
  {
    path: "/app/profile",
    element: <ProtectedRoute><AppShell><ProfileSettingsPage /></AppShell></ProtectedRoute>,
  },
  {
    path: "/admin",
    element: <AdminRoute><AdminShell><AdminOverviewPage /></AdminShell></AdminRoute>,
  },
  {
    path: "/admin/fraud",
    element: <AdminRoute><AdminShell><FraudAnalyticsPage /></AdminShell></AdminRoute>,
  },
  {
    path: "/admin/ai",
    element: <AdminRoute><AdminShell><AIMetricsPage /></AdminShell></AdminRoute>,
  },
  {
    path: "/admin/traces",
    element: <AdminRoute><AdminShell><AgentTracesPage /></AdminShell></AdminRoute>,
  },
  {
    path: "/admin/security",
    element: <AdminRoute><AdminShell><SecurityEventsPage /></AdminShell></AdminRoute>,
  },
  {
    path: "/admin/realtime",
    element: <AdminRoute><AdminShell><RealtimeAlertsPage /></AdminShell></AdminRoute>,
  },
  {
    path: "/admin/banks",
    element: <AdminRoute><AdminShell><BankAnalyticsPage /></AdminShell></AdminRoute>,
  },
  {
    path: "/admin/risk",
    element: <AdminRoute><AdminShell><RiskTrendPage /></AdminShell></AdminRoute>,
  },
]);
