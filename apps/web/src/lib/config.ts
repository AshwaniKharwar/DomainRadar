export const PUBLIC_BRAND_NAME =
  process.env.NEXT_PUBLIC_APP_NAME?.trim() || "DomainRadar";

export const POPULAR_EXTENSIONS = [
  "All",
  ".com",
  ".ai",
  ".io",
  ".in",
  ".co",
  ".dev",
  ".app",
  ".xyz",
  ".tech",
] as const;
