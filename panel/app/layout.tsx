import type { Metadata } from "next";
import { Manrope } from "next/font/google";
import "./globals.css";

const manrope = Manrope({
  subsets: ["latin"],
  variable: "--font-manrope",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Scout",
  description: "Scout web para descobrir fit de vagas e melhorar candidaturas com mais clareza",
  icons: {
    icon: "/brand/scout-icon.png",
    apple: "/brand/scout-icon.png",
  },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="pt-BR" className={manrope.variable}><body>{children}</body></html>;
}
