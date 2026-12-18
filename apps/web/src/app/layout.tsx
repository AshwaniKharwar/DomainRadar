import type { Metadata } from "next";
import { GeistMono } from "geist/font/mono";
import { GeistSans } from "geist/font/sans";
import "./globals.css";
import { SiteFooter } from "@/components/layout/SiteFooter";
import { SiteHeader } from "@/components/layout/SiteHeader";
import { fetchAppMeta } from "@/lib/api/server";
import { PUBLIC_BRAND_NAME } from "@/lib/config";

export const metadata: Metadata = {
  title: `${PUBLIC_BRAND_NAME} — Find a domain worth building on`,
  description:
    "Discover available domain names across trending industries and compare prices from leading registrars.",
};

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const meta = await fetchAppMeta();

  return (
    <html lang="en" className={`${GeistSans.variable} ${GeistMono.variable}`}>
      <body className="flex min-h-dvh flex-col bg-[var(--bg-primary)] text-[var(--text-primary)]">
        <SiteHeader
          appName={meta.app_name}
          appMode={meta.app_mode}
          hasTrending={meta.has_trending}
          hasAuctions={meta.has_auctions}
        />
        <main
          id="main-content"
          tabIndex={-1}
          className="mx-auto w-full max-w-[var(--max-content-width)] flex-1 px-4 py-8 outline-none sm:px-6"
        >
          {children}
        </main>
        <SiteFooter appName={meta.app_name} />
      </body>
    </html>
  );
}
