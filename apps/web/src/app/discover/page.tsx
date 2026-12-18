import { DiscoveryView } from "@/features/discovery/DiscoveryView";
import {
  type DomainsQueryParams,
  fetchAppMeta,
  fetchDomainsFeed,
  fetchIndustries,
  fetchRegistrars,
} from "@/lib/api/server";

interface DiscoverPageProps {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}

function strParam(
  params: Record<string, string | string[] | undefined>,
  key: string,
): string | undefined {
  const val = params[key];
  return typeof val === "string" && val.trim() !== "" ? val.trim() : undefined;
}

function numParam(
  params: Record<string, string | string[] | undefined>,
  key: string,
): number | undefined {
  const s = strParam(params, key);
  if (!s) return undefined;
  const n = Number(s);
  return Number.isFinite(n) ? n : undefined;
}

export default async function DiscoverPage({
  searchParams,
}: DiscoverPageProps) {
  const raw = await searchParams;
  const tab = (strParam(raw, "tab") ??
    "todays_picks") as NonNullable<DomainsQueryParams>["tab"];
  const rawLimit = numParam(raw, "limit");
  const limit: 25 | 50 | 100 =
    rawLimit === 50 ? 50 : rawLimit === 100 ? 100 : 25;

  const query: DomainsQueryParams = {
    tab,
    q: strParam(raw, "q"),
    industry: strParam(raw, "industry"),
    tld: strParam(raw, "tld"),
    reg_min: numParam(raw, "reg_min"),
    reg_max: numParam(raw, "reg_max"),
    renew_min: numParam(raw, "renew_min"),
    renew_max: numParam(raw, "renew_max"),
    length_min: numParam(raw, "length_min"),
    length_max: numParam(raw, "length_max"),
    min_score: numParam(raw, "min_score"),
    word_count: (strParam(raw, "word_count") ??
      "any") as NonNullable<DomainsQueryParams>["word_count"],
    exclude_numbers: strParam(raw, "exclude_numbers") === "true",
    exclude_hyphens: strParam(raw, "exclude_hyphens") === "true",
    pricing_tier: (strParam(raw, "pricing_tier") ??
      "standard") as NonNullable<DomainsQueryParams>["pricing_tier"],
    registrar: strParam(raw, "registrar"),
    sort: (strParam(raw, "sort") ??
      "score_desc") as NonNullable<DomainsQueryParams>["sort"],
    limit,
    cursor: strParam(raw, "cursor"),
  };

  const [meta, page, industries, registrars] = await Promise.all([
    fetchAppMeta(),
    fetchDomainsFeed(query),
    fetchIndustries(),
    fetchRegistrars(),
  ]);

  return (
    <DiscoveryView
      activeTab={tab ?? "todays_picks"}
      page={page}
      industries={industries}
      registrars={registrars}
      appMode={meta.app_mode}
    />
  );
}
