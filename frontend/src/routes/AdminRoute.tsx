import type { ReactNode } from "react";
import { Navigate } from "react-router-dom";

import { useAppStore } from "@/store/app-store";

const allowedRoles = new Set(["admin", "employee", "fraud_reviewer"]);

export function AdminRoute({ children }: { children: ReactNode }) {
  const isAuthenticated = useAppStore((state) => state.isAuthenticated);
  const role = useAppStore((state) => state.role);

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  if (!allowedRoles.has(role)) {
    return <Navigate to="/app" replace />;
  }
  return children;
}
