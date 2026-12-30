import type { Metadata, Viewport } from "next";
import { Geist, Geist_Mono, Lora } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

const lora = Lora({
  variable: "--font-lora",
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
});

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
  themeColor: "#fafafa",
};

export const metadata: Metadata = {
  title: {
    default: "Lewis · Evans · Zerauschek · Cerpa — The Lewis Line",
    template: "%s — The Lewis Line",
  },
  description:
    "Generations of one family, from South Wales and London to Chile — through Qajar Persia, Habsburg Dalmatia, and Baltic Tallinn. Parish registers, military citations, diplomatic letters, and family portraits.",
  metadataBase: new URL("https://family-tree-lewis.vercel.app"),
  robots: { index: false, follow: false },
  openGraph: {
    type: "website",
    siteName: "The Lewis Line",
    locale: "en_GB",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      data-scroll-behavior="smooth"
      className={`${geistSans.variable} ${geistMono.variable} ${lora.variable} h-full antialiased`}
    >
      <body className="min-h-dvh flex flex-col bg-white text-zinc-900">
        <a href="#main-content" className="skip-link">
          Skip to main content
        </a>
        {children}
      </body>
    </html>
  );
}
