'use client';
import { useState, useEffect } from 'react';
import { Button } from "@/components/ui/button";
import { Bell } from "lucide-react";

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 10);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <nav className={`fixed top-0 w-full z-50 flex items-center justify-between px-6 py-4 transition-all duration-300 ${scrolled ? 'bg-background/80 backdrop-blur-md border-b border-border/40' : 'bg-transparent'}`}>
      <div className="flex items-center gap-2">
        <div className="flex items-center font-bold text-xl tracking-tight">
          <span className="text-primary mr-2">◆</span>
          <span>AgentFlow</span>
          <span className="text-muted-foreground ml-1 font-light">AI</span>
        </div>
      </div>
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 text-sm text-muted-foreground bg-secondary/50 px-3 py-1.5 rounded-full border border-border/50">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          <span>System Online</span>
        </div>
        <Button variant="ghost" size="icon" className="relative rounded-full hover:bg-secondary/80">
          <Bell className="w-5 h-5 text-muted-foreground" />
          <span className="absolute top-2 right-2.5 w-2 h-2 bg-destructive rounded-full border-2 border-background" />
        </Button>
      </div>
    </nav>
  );
}
