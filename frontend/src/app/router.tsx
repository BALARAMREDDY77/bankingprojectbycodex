import { createBrowserRouter } from "react-router-dom";

import { RootLayout } from "@/layouts/RootLayout";
import { ProtectedRoute } from "@/routes/ProtectedRoute";
import { PublicRoute } from "@/routes/PublicRoute";

export const router = createBrowserRouter([
  {
    element: <RootLayout />,
    children: [
      {
        path: "/",
        element: (
          <PublicRoute>
            <div className="text-sm text-muted-foreground">Platform foundation</div>
          </PublicRoute>
        ),
      },
      {
        path: "/app",
        element: (
          <ProtectedRoute>
            <div className="text-sm text-muted-foreground">Protected shell placeholder</div>
          </ProtectedRoute>
        ),
      },
    ],
  },
]);
