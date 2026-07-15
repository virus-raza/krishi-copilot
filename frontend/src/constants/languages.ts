export const supportedLanguages = [
  { code: "en", label: "English" },
  { code: "hi", label: "Hindi" },
  { code: "bn", label: "Bengali" },
] as const;

export type SupportedLanguage = (typeof supportedLanguages)[number]["code"];
