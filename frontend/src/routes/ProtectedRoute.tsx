import type { ReactNode } from "react";
import { Navigate } from "react-router-dom";

import { useAppStore } from "@/store/app-store";

export function ProtectedRoute({ children }: { children: ReactNode }) {
  const isAuthenticated = useAppStore((state) => state.isAuthenticated);
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  return children;
}
