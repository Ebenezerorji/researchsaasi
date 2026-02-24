import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ResearchSaaS — AI-Powered Manuscript Generator",
  description:
    "Search academic papers, rank them by semantic relevance, select the best, and generate a fully-cited IMRAD manuscript using RAG + Google Gemini.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
