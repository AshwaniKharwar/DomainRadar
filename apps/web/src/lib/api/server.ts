import createClient from "openapi-fetch";
import { cookies } from "next/headers";
import type { components, paths } from "./schema";
import { PUBLIC_BRAND_NAME } from "../config";

export type AppMeta = components["schemas"]["MetaResponse"];

const DEFAULT_API_INTERNAL_URL = "http://localhost:8000";

export async function createServerApiClient() {
  const cookieStore = await cookies();
  const cookieHeader = cookieStore.toString();
  const baseUrl =
    process.env.API_INTERNAL_URL?.trim() || DEFAULT_API_INTERNAL_URL;

  return createClient<paths>({
    baseUrl,
    headers: cookieHeader ? { cookie: cookieHeader } : undefined,
  });
}

export async function fetchAppMeta(): Promise<AppMeta> {
  const fallback: AppMeta = {
    app_name: PUBLIC_BRAND_NAME,
    app_tagline:
      "Discover available domain names across trending industries and compare prices from leading registrars.",
    app_mode: "demo",
    has_trending: false,
    has_auctions: false,
    active_providers: [],
  };

  try {
    const client = await createServerApiClient();
    const { data, error } = await client.GET("/api/v1/meta", {
      next: { revalidate: 30 },
    });
    if (error || !data) {
      return fallback;
    }
    return data;
  } catch {
    return fallback;
  }
}
