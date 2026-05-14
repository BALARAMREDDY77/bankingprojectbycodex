import { Building2 } from "lucide-react";
import { Link } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { useAppStore } from "@/store/app-store";

export function AuthPage({ mode }: { mode: "login" | "register" }) {
  const signIn = useAppStore((state) => state.signIn);

  return (
    <main className="grid min-h-screen bg-muted/30 lg:grid-cols-[1fr_480px]">
      <section className="hidden border-r border-border bg-background px-12 py-10 lg:flex lg:flex-col lg:justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-md bg-primary text-primary-foreground">
            <Building2 className="h-5 w-5" />
          </div>
          <div>
            <div className="font-semibold">Enterprise AI Banking</div>
            <div className="text-sm text-muted-foreground">Customer financial workspace</div>
          </div>
        </div>
        <div className="max-w-xl">
          <h1 className="text-3xl font-semibold tracking-normal">Secure banking insights, documents, and AI guidance in one place.</h1>
          <p className="mt-4 text-sm leading-6 text-muted-foreground">
            Designed for loan readiness, transaction visibility, document processing, and customer support workflows.
          </p>
        </div>
      </section>
      <section className="flex items-center justify-center px-6">
        <div className="w-full max-w-sm rounded-md border border-border bg-background p-6">
          <h2 className="text-xl font-semibold">{mode === "login" ? "Sign in" : "Create account"}</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            {mode === "login" ? "Access your customer workspace." : "Start your secure banking workspace."}
          </p>
          <form className="mt-6 space-y-4" onSubmit={(event) => { event.preventDefault(); signIn(); }}>
            <label className="block text-sm">
              Email
              <input className="mt-1 h-10 w-full rounded-md border border-border px-3" type="email" required />
            </label>
            <label className="block text-sm">
              Password
              <input className="mt-1 h-10 w-full rounded-md border border-border px-3" type="password" required />
            </label>
            <Button className="w-full" type="submit">{mode === "login" ? "Sign in" : "Register"}</Button>
          </form>
          <div className="mt-4 text-sm text-muted-foreground">
            {mode === "login" ? (
              <Link className="text-primary" to="/register">Create a new account</Link>
            ) : (
              <Link className="text-primary" to="/login">Already have an account</Link>
            )}
          </div>
        </div>
      </section>
    </main>
  );
}
