import { supportedLanguages } from "@/constants/languages";
import { PageHeader } from "@/components/layout/PageHeader";

export function ProfilePage() {
  return (
    <div className="space-y-5">
      <PageHeader title="Profile" description="Language, location, and crop preferences will be managed here." />
      <section className="rounded-lg border bg-card p-4 shadow-sm">
        <h2 className="text-base font-semibold">Supported languages</h2>
        <div className="mt-3 grid gap-2">
          {supportedLanguages.map((language) => (
            <div
              key={language.code}
              className="flex items-center justify-between rounded-md bg-muted px-3 py-2 text-sm"
            >
              <span>{language.label}</span>
              <span className="font-mono text-xs text-muted-foreground">{language.code}</span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
