import { CompareExtensionsView } from "@/features/pricing/CompareExtensionsView";
import {
  fetchAppMeta,
  fetchExtensionPrices,
  fetchRegistrars,
} from "@/lib/api/server";

interface ComparePageProps {
  searchParams: Promise<{ tld?: string }>;
}

export default async function ComparePage({ searchParams }: ComparePageProps) {
  const { tld } = await searchParams;
  const [meta, comparisons, registrars] = await Promise.all([
    fetchAppMeta(),
    fetchExtensionPrices(),
    fetchRegistrars(),
  ]);

  return (
    <CompareExtensionsView
      comparisons={comparisons}
      registrars={registrars}
      selectedTld={tld?.trim() || undefined}
      appMode={meta.app_mode}
    />
  );
}
