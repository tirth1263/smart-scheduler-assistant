import type { Metadata } from "next";
import "./globals.css";

const siteUrl = "https://tirth1263.github.io/smart-scheduler-assistant";

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: "Smart Scheduler Assistant",
  description:
    "An Agno multi-agent assistant that reads Gmail, filters important emails, and manages Google Calendar.",
  openGraph: {
    title: "Smart Scheduler Assistant",
    description:
      "AI-powered Gmail triage and Google Calendar scheduling with specialized Agno agents.",
    url: siteUrl,
    images: [`${siteUrl}/scheduler-hero.png`]
  }
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
