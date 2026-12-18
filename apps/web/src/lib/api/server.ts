import createClient from "openapi-fetch";
import { cookies } from "next/headers";
import type { components, paths } from "./schema";
import type {
  CatalogStats,
  DomainDetail,
  FeedPage,
  IndustryDetail,
  IndustrySummary,
  PriceComparison,
  RegistrarSummary,
  SearchResult,
} from "./types";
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

export async function fetchCatalogStats(): Promise<CatalogStats | null> {
  try {
    const client = await createServerApiClient();
    const { data, error } = await client.GET("/api/v1/stats", {
      cache: "no-store",
    });
    if (error || !data) {
      return null;
    }
    return data;
  } catch {
    return null;
  }
}

export type DomainsQueryParams =
  paths["/api/v1/domains"]["get"]["parameters"]["query"];

export async function fetchDomainsFeed(
  query: DomainsQueryParams,
): Promise<FeedPage | null> {
  try {
    const cleanQuery = query
      ? (Object.fromEntries(
          Object.entries(query).filter(([, v]) => v !== undefined),
        ) as DomainsQueryParams)
      : undefined;
    const client = await createServerApiClient();
    const { data, error } = await client.GET("/api/v1/domains", {
      params: { query: cleanQuery },
      cache: "no-store",
    });
    if (error || !data) {
      return null;
    }
    return data;
  } catch {
    return null;
  }
}

export async function fetchDomainDetail(
  name: string,
): Promise<DomainDetail | null> {
  try {
    const client = await createServerApiClient();
    const { data, error } = await client.GET("/api/v1/domains/{name}", {
      params: { path: { name } },
      cache: "no-store",
    });
    if (error || !data) {
      return null;
    }
    return data;
  } catch {
    return null;
  }
}

export async function fetchIndustries(): Promise<IndustrySummary[]> {
  try {
    const client = await createServerApiClient();
    const { data, error } = await client.GET("/api/v1/industries", {
      cache: "no-store",
    });
    if (error || !data) {
      return [];
    }
    return data;
  } catch {
    return [];
  }
}

export async function fetchIndustryDetail(
  slug: string,
): Promise<IndustryDetail | null> {
  try {
    const client = await createServerApiClient();
    const { data, error } = await client.GET("/api/v1/industries/{slug}", {
      params: { path: { slug } },
      cache: "no-store",
    });
    if (error || !data) {
      return null;
    }
    return data;
  } catch {
    return null;
  }
}

export async function fetchRegistrars(): Promise<RegistrarSummary[]> {
  try {
    const client = await createServerApiClient();
    const { data, error } = await client.GET("/api/v1/registrars", {
      cache: "no-store",
    });
    if (error || !data) {
      return [];
    }
    return data;
  } catch {
    return [];
  }
}

export async function fetchExtensionPrices(
  tld?: string,
): Promise<PriceComparison[]> {
  try {
    const client = await createServerApiClient();
    const { data, error } = await client.GET("/api/v1/prices/extensions", {
      params: { query: tld ? { tld } : undefined },
      cache: "no-store",
    });
    if (error || !data) {
      return [];
    }
    return data;
  } catch {
    return [];
  }
}

export async function searchDomainsServer(
  q: string,
  tld?: string,
): Promise<SearchResult | null> {
  try {
    const client = await createServerApiClient();
    const { data, error } = await client.GET("/api/v1/search", {
      params: { query: { q, tld } },
      cache: "no-store",
    });
    if (error || !data) {
      return null;
    }
    return data;
  } catch {
    return null;
  }
}
