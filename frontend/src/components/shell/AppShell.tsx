import { Bell, Bot, ChartNoAxesCombined, FileUp, Gauge, Home, ListChecks, ShieldCheck, Settings } from "lucide-react";
import type { ReactNode } from "react";
import { NavLink } from "react-router-dom";

import { BankSelector } from "@/components/shell/BankSelector";
import { cn } from "@/lib/utils";

const navItems = [
  { to: "/app", label: "Dashboard", icon: Home },
  { to: "/app/documents", label: "Documents", icon: FileUp },
  { to: "/app/loans", label: "Eligibility", icon: Gauge },
  { to: "/app/assistant", label: "AI Assistant", icon: Bot },
  { to: "/app/applications", label: "Applications", icon: ListChecks },
  { to: "/app/analytics", label: "Analytics", icon: ChartNoAxesCombined },
  { to: "/app/alerts", label: "Alerts", icon: Bell },
  { to: "/app/profile", label: "Settings", icon: Settings },
  { to: "/admin", label: "Admin", icon: ShieldCheck },
];

export function AppShell({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-muted/30 text-foreground">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-border bg-background lg:block">
        <div className="border-b border-border px-5 py-5">
          <div className="text-base font-semibold">Enterprise AI Banking</div>
          <div className="mt-1 text-xs text-muted-foreground">Customer portal</div>
        </div>
        <nav className="space-y-1 px-3 py-4">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/app"}
              className={({ isActive }) =>
                cn(
                  "flex h-10 items-center gap-3 rounded-md px-3 text-sm font-medium text-muted-foreground",
                  isActive && "bg-primary text-primary-foreground",
                )
              }
            >
              <item.icon className="h-4 w-4" aria-hidden="true" />
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <div className="lg:pl-64">
        <header className="sticky top-0 z-10 border-b border-border bg-background/95 px-4 py-3 backdrop-blur">
          <div className="mx-auto flex max-w-7xl items-center justify-between gap-4">
            <div>
              <div className="text-sm font-semibold">Customer Banking Workspace</div>
              <div className="text-xs text-muted-foreground">Secure financial operations and AI guidance</div>
            </div>
            <BankSelector />
          </div>
        </header>
        <main className="mx-auto max-w-7xl px-4 py-6">{children}</main>
      </div>
    </div>
  );
}
