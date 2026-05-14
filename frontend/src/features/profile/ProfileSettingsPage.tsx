import { useTranslation } from "react-i18next";

import { useAppStore } from "@/store/app-store";

export function ProfileSettingsPage() {
  const { i18n } = useTranslation();
  const signOut = useAppStore((state) => state.signOut);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Profile and settings</h1>
        <p className="mt-1 text-sm text-muted-foreground">Manage preferences, language, and security settings.</p>
      </div>
      <section className="grid gap-4 md:grid-cols-2">
        <div className="rounded-md border border-border bg-background p-5">
          <label className="block text-sm font-medium">
            Language
            <select
              className="mt-2 h-10 w-full rounded-md border border-border px-3"
              value={i18n.language}
              onChange={(event) => i18n.changeLanguage(event.target.value)}
            >
              <option value="en">English</option>
              <option value="hi">हिन्दी</option>
            </select>
          </label>
        </div>
        <div className="rounded-md border border-border bg-background p-5">
          <div className="text-sm font-medium">Session</div>
          <button className="mt-3 rounded-md border border-border px-3 py-2 text-sm" onClick={signOut}>
            Sign out
          </button>
        </div>
      </section>
    </div>
  );
}
