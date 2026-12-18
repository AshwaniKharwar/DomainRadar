import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { DomainDetailView } from "@/features/domain/DomainDetailView";
import { fetchAppMeta, fetchDomainDetail } from "@/lib/api/server";
import { PUBLIC_BRAND_NAME } from "@/lib/config";

interface DomainDetailPageProps {
  params: Promise<{ domainName: string }>;
}

export async function generateMetadata({
  params,
}: DomainDetailPageProps): Promise<Metadata> {
  const { domainName } = await params;
  const decoded = decodeURIComponent(domainName).toLowerCase();
  return {
    title: `${decoded} — Price & Score | ${PUBLIC_BRAND_NAME}`,
    description: `Availability status, algorithmic score breakdown, and registrar price comparison for ${decoded}.`,
    // Ephemeral availability: domain detail pages are noindex by default (Section 6.5).
    robots: { index: false, follow: true },
  };
}

export default async function DomainDetailPage({
  params,
}: DomainDetailPageProps) {
  const { domainName } = await params;
  const decoded = decodeURIComponent(domainName).toLowerCase();
  const [meta, detail] = await Promise.all([
    fetchAppMeta(),
    fetchDomainDetail(decoded),
  ]);

  if (!detail) {
    notFound();
  }

  return <DomainDetailView detail={detail} appMode={meta.app_mode} />;
}
