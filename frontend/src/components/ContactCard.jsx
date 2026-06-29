'use client';
import { useState } from 'react';
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Copy, Check, Mail, Phone, ExternalLink } from "lucide-react";

export default function ContactCard({ contact }) {
  const { name, title, company, email, phone, linkedin_url, persona_role } = contact;
  const [copied, setCopied] = useState(false);

  const getInitials = (name) => {
    if (!name) return '??';
    return name
      .split(' ')
      .map((n) => n[0])
      .join('')
      .substring(0, 2)
      .toUpperCase();
  };

  const handleCopyEmail = () => {
    if (!email) return;
    navigator.clipboard.writeText(email);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const getRoleBadgeVariant = (role) => {
    switch (role?.toLowerCase()) {
      case 'decision maker':
        return 'destructive'; // orange/red
      case 'champion':
        return 'default'; // emerald/green
      default:
        return 'secondary'; // blue/default
    }
  };

  const getRoleBadgeClass = (role) => {
    switch (role?.toLowerCase()) {
      case 'decision maker':
        return 'bg-amber-500/10 text-amber-600 border-amber-200 hover:bg-amber-500/20';
      case 'champion':
        return 'bg-emerald-500/10 text-emerald-600 border-emerald-200 hover:bg-emerald-500/20';
      default:
        return 'bg-blue-500/10 text-blue-600 border-blue-200 hover:bg-blue-500/20';
    }
  };

  return (
    <Card className="flex flex-row items-start p-4 gap-4 shadow-sm hover:shadow-md transition-shadow duration-300 animate-in slide-in-from-bottom-4">
      <div className="w-10 h-10 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center font-bold text-sm text-white shrink-0 shadow-sm">
        {getInitials(name)}
      </div>

      <div className="flex-1 flex flex-col min-w-0">
        <div className="flex justify-between items-start flex-wrap gap-2 mb-1">
          <div className="flex flex-col">
            <h4 className="text-sm font-semibold truncate" title={name}>{name}</h4>
            <div className="text-xs text-muted-foreground truncate">
              {title} {company && `at ${company}`}
            </div>
          </div>
          {persona_role && (
            <Badge variant="outline" className={`text-[10px] px-1.5 py-0 h-4 uppercase ${getRoleBadgeClass(persona_role)}`}>
              {persona_role}
            </Badge>
          )}
        </div>

        <div className="flex flex-col gap-1.5 mt-2">
          {email && (
            <div className="flex items-center justify-between gap-2 group">
              <div className="flex items-center gap-2 truncate">
                <Mail className="w-3.5 h-3.5 text-muted-foreground shrink-0" />
                <span className="text-xs text-muted-foreground truncate font-medium">{email}</span>
              </div>
              <Button 
                variant="ghost" 
                size="icon" 
                className={`w-6 h-6 shrink-0 rounded-md ${copied ? 'text-emerald-500' : 'text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity'}`}
                onClick={handleCopyEmail}
                title="Copy email"
              >
                {copied ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
              </Button>
            </div>
          )}

          {phone && (
            <div className="flex items-center gap-2 truncate">
              <Phone className="w-3.5 h-3.5 text-muted-foreground shrink-0" />
              <span className="text-xs text-muted-foreground font-medium">{phone}</span>
            </div>
          )}

          {linkedin_url && (
            <div className="flex items-center gap-2 mt-0.5 truncate">
              <ExternalLink className="w-3.5 h-3.5 text-muted-foreground shrink-0" />
              <a
                href={linkedin_url.startsWith('http') ? linkedin_url : `https://${linkedin_url}`}
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs font-medium text-primary hover:underline truncate"
              >
                LinkedIn Profile
              </a>
            </div>
          )}
        </div>
      </div>
    </Card>
  );
}
