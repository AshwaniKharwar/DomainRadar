import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { IndustryDetailView } from "@/features/industries/IndustryDetailView";
import { fetchIndustryDetail } from "@/lib/api/server";
import { PUBLIC_BRAND_NAME } from "@/lib/config";

interface IndustryPageProps {
  params: Promise<{ slug: string }>;
}

export async function generateMetadata({
  params,
}: IndustryPageProps): Promise<Metadata> {
  const { slug } = await params;
  const detail = await fetchIndustryDetail(slug);
  if (!detail) {
    return {
      title: `Industry Not Found | ${PUBLIC_BRAND_NAME}`,
      robots: { index: false, follow: false },
    };
  }
  const shouldIndex =
    detail.industry.verified_domain_count >= detail.industry.min_index_domains;
  return {
    title: `${detail.industry.name} Domains | ${PUBLIC_BRAND_NAME}`,
    description: detail.industry.description,
    robots: { index: shouldIndex, follow: true },
  };
}

export default async function IndustrySlugPage({ params }: IndustryPageProps) {
  const { slug } = await params;
  const detail = await fetchIndustryDetail(slug);
  if (!detail) {
    notFound();
  }
  return <IndustryDetailView detail={detail} />;
}
