import { Inter, Outfit } from 'next/font/google';
import './globals.css';
import Navbar from '@/components/Navbar';
import Sidebar from '@/components/Sidebar';
import { Toaster } from "@/components/ui/toaster";

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
});

const outfit = Outfit({
  subsets: ['latin'],
  variable: '--font-outfit',
  display: 'swap',
});

export const metadata = {
  title: 'AgentFlow AI — Intelligent Prospect Discovery',
  description: 'AI-powered B2B customer discovery platform with multi-agent orchestration, real-time pipeline visualization, and human-in-the-loop approval workflows.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className={`dark ${inter.variable} ${outfit.variable}`}>
      <body className="min-h-screen bg-background text-foreground overflow-x-hidden">
        {/* Subtle background texture */}
        <div className="fixed inset-0 pointer-events-none z-0 bg-[radial-gradient(ellipse_at_20%_50%,rgba(79,143,255,0.04)_0%,transparent_50%),radial-gradient(ellipse_at_80%_20%,rgba(139,92,246,0.04)_0%,transparent_50%),radial-gradient(ellipse_at_50%_80%,rgba(16,185,129,0.02)_0%,transparent_50%)]" />
        
        <div className="relative z-10 flex flex-col min-h-screen">
          <Navbar />
          <div className="flex flex-1 pt-[70px]">
            <Sidebar />
            <main className="flex-1 min-w-0 ml-[280px] p-8 pb-16 min-h-[calc(100vh-70px)]">
              {children}
            </main>
          </div>
        </div>
        <Toaster />
      </body>
    </html>
  );
}
