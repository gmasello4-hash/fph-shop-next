// Monthly "Hello [Month]" series. Only /ready-monthly reads these as content.
// Add a month here only after Gina approves it. Never add monthly items to /ready or /ready-to-reel.
// Store the full approved copy verbatim. No prices.

export const MONTHS = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
] as const;

export type Month = (typeof MONTHS)[number];

export type ReadyMonthly = {
  month: Month; // "January"
  volume: number; // 1 through 12
  slug: `hello-${Lowercase<Month>}`; // "hello-january" -> /b/hello-january
  storyImage: string; // public path, 1080x1920
  feedImage: string; // public path, 1080x1350
  pinImage: string; // public path, 1000x1500
  caption: string;
  pinterestTitle: string;
  pinterestDescription: string;
  status: "ready" | "scheduled" | "posted";
};

export const readyMonthly: ReadyMonthly[] = [];

// Keep the entire monthly series off the other Ready pages, including before its first approved entry.
export const monthlySlugs: string[] = Array.from(new Set<string>([
  ...MONTHS.map(m => `hello-${m.toLowerCase()}`),
  ...readyMonthly.map(m => m.slug),
]));
