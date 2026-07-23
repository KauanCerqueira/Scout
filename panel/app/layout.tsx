import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Scout",
  description: "Scout web para descobrir fit de vagas e melhorar candidaturas com mais clareza",
  icons: {
    icon: "/brand/scout-icon.png",
    apple: "/brand/scout-icon.png",
  },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="pt-BR"><body>{children}</body></html>;
}
