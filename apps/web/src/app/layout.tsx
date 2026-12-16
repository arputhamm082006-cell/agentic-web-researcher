import type { Metadata, Viewport } from "next";
import { ThemeProvider } from "@/components/theme-provider";
import { AppShell } from "@/components/app-shell";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "Agentic Web Researcher Platform",
    template: "%s | Agentic Web Researcher Platform",
  },
  description: "Transform research questions into comprehensive, evidence-backed reports with AI-powered multi-agent workflows.",
  keywords: [
    "AI research",
    "research assistant",
    "web search",
    "fact verification",
    "AI agents",
    "LangGraph",
    "Tavily",
    "OpenAI",
    "evidence-backed reports",
  ],
  authors: [{ name: "Agentic Web Researcher", url: "https://example.com" }],
  creator: "Agentic Web Researcher Platform",
  openGraph: {
    type: "website",
    locale: "en_US",
    siteName: "Agentic Web Researcher Platform",
    title: "Agentic Web Researcher Platform",
    description:
      "Transform research questions into comprehensive, evidence-backed reports with AI-powered multi-agent workflows.",
    url: "https://example.com",
    images: [
      {
        url: "/og-image.png",
        width: 1200,
        height: 630,
        alt: "Agentic Web Researcher Platform",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "Agentic Web Researcher Platform",
    description:
      "Transform research questions into comprehensive, evidence-backed reports with AI-powered multi-agent workflows.",
    images: ["/og-image.png"],
  },
  icons: {
    icon: [
      { url: "/favicon.svg", type: "image/svg+xml" },
      { url: "/icons/icon-192.png", sizes: "192x192", type: "image/png" },
    ],
    shortcut: [{ url: "/favicon.svg", type: "image/svg+xml" }],
    apple: [{ url: "/apple-touch-icon.png", sizes: "180x180", type: "image/png" }],
  },
  manifest: "/manifest.json",
  metadataBase: new URL(
    process.env.NEXT_PUBLIC_SITE_URL ?? "https://agentic-web-researcher.example.com"
  ),
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
    },
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#212121",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="antialiased min-h-screen bg-background text-foreground">
        <ThemeProvider>
          <AppShell>{children}</AppShell>
        </ThemeProvider>
      </body>
    </html>
  );
}
