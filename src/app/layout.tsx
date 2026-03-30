import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { CartProvider } from "@/context/CartContext";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Serenity Research Labs - 99%+ Research-Grade Peptides",
  description:
    "Purity Above All. Premium research-grade peptides for laboratory use. Third-party tested, 99%+ purity, USA shipping.",
  keywords:
    "peptides, research, BPC-157, TB-500, laboratory, research chemicals",
  robots: "index, follow",
  openGraph: {
    title: "Serenity Research Labs",
    description: "Purity Above All — 99%+ Research-Grade Peptides",
    url: "https://serenityresearchlabs.com",
    siteName: "Serenity Research Labs",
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
      className={`${inter.variable} h-full antialiased scroll-smooth`}
    >
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="min-h-screen flex flex-col bg-white text-gray-900 font-inter">
        <CartProvider>
          <Header />
          <main className="flex-grow">{children}</main>
          <Footer />
        </CartProvider>
      </body>
    </html>
  );
}
