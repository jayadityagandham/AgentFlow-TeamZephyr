'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, PlusCircle } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function Sidebar() {
  const pathname = usePathname();

  const menuItems = [
    { name: 'Dashboard', path: '/', icon: <LayoutDashboard className="w-5 h-5 mr-3" /> },
    { name: 'New Workflow', path: '/workflow/new', icon: <PlusCircle className="w-5 h-5 mr-3" /> },
  ];

  return (
    <aside className="w-[280px] bg-secondary/20 border-r border-border/40 fixed left-0 top-[70px] h-[calc(100vh-70px)] flex flex-col pt-8 pb-6 px-4">
      <ul className="flex flex-col gap-2 flex-grow">
        {menuItems.map((item) => {
          const isActive = pathname === item.path;
          return (
            <li key={item.path}>
              <Link href={item.path} className="block w-full">
                <Button 
                  variant={isActive ? "secondary" : "ghost"} 
                  className={`w-full justify-start ${isActive ? 'font-medium bg-primary/10 text-primary hover:bg-primary/20' : 'text-muted-foreground hover:text-foreground'}`}
                >
                  {item.icon}
                  {item.name}
                </Button>
              </Link>
            </li>
          );
        })}
      </ul>
      <div className="text-xs text-muted-foreground/60 text-center font-mono">
        v1.0.0
      </div>
    </aside>
  );
}
