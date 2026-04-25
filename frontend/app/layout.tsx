import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PHARMAFLOW AI",
  description: "Pharmacy analytics for inventory, expiry, reorder, and demand forecasting"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
