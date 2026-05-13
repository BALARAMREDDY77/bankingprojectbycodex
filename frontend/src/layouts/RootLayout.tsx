import { Outlet } from "react-router-dom";

export function RootLayout() {
  return (
    <main className="min-h-screen bg-background text-foreground">
      <div className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-6">
        <header className="border-b border-border pb-4">
          <h1 className="text-lg font-semibold">Enterprise AI Banking Platform</h1>
        </header>
        <section className="flex flex-1 items-center py-8">
          <Outlet />
        </section>
      </div>
    </main>
  );
}
