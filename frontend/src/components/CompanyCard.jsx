'use client';

import { Card, CardContent, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { ExternalLink, Zap, Settings, Building2 } from "lucide-react";

export default function CompanyCard({ company }) {
  const {
    name,
    industry,
    employee_count,
    estimated_revenue,
    website,
    description,
    growth_signals = [],
    tech_stack = [],
    score = 0
  } = company;

  // Circle progress math
  const radius = 18;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (score / 100) * circumference;

  const scoreColorClass = score >= 80 ? 'text-emerald-500' : score >= 60 ? 'text-blue-500' : 'text-amber-500';
  const strokeColorClass = score >= 80 ? 'stroke-emerald-500' : score >= 60 ? 'stroke-blue-500' : 'stroke-amber-500';

  return (
    <Card className="flex flex-col h-full shadow-md hover:shadow-lg transition-all duration-300 animate-in slide-in-from-bottom-4">
      <CardHeader className="pb-3 flex flex-row items-start justify-between space-y-0">
        <div className="flex flex-col gap-1">
          <CardTitle className="text-xl font-bold">{name}</CardTitle>
          {industry && (
            <Badge variant="secondary" className="w-fit bg-blue-500/10 text-blue-600 hover:bg-blue-500/20">
              <Building2 className="w-3 h-3 mr-1" />
              {industry}
            </Badge>
          )}
        </div>
        <div className="relative w-11 h-11 flex items-center justify-center shrink-0">
          <svg className="w-full h-full -rotate-90">
            <circle
              cx="22" cy="22" r={radius}
              className="fill-none stroke-muted stroke-[3]"
            />
            <circle
              cx="22" cy="22" r={radius}
              className={`fill-none stroke-[3] ${strokeColorClass}`}
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              strokeLinecap="round"
            />
          </svg>
          <span className={`absolute text-xs font-bold ${scoreColorClass}`}>{Math.round(score)}</span>
        </div>
      </CardHeader>

      <CardContent className="flex flex-col gap-4 pb-4 flex-grow">
        {description && (
          <p className="text-sm text-muted-foreground line-clamp-3 leading-relaxed">
            {description}
          </p>
        )}

        <div className="flex justify-between items-center text-sm py-2 px-1">
          <div className="flex flex-col">
            <span className="text-xs text-muted-foreground uppercase tracking-wider">Employees</span>
            <span className="font-semibold">{employee_count || 'N/A'}</span>
          </div>
          <Separator orientation="vertical" className="h-8" />
          <div className="flex flex-col text-right">
            <span className="text-xs text-muted-foreground uppercase tracking-wider">Revenue</span>
            <span className="font-semibold">{estimated_revenue || 'N/A'}</span>
          </div>
        </div>

        {growth_signals && growth_signals.length > 0 && (
          <div className="flex flex-col gap-2">
            <span className="text-[10px] text-muted-foreground font-bold uppercase tracking-wider">Growth Signals</span>
            <div className="flex flex-wrap gap-1.5">
              {growth_signals.map((sig, idx) => (
                <Badge key={idx} variant="outline" className="text-[10px] bg-amber-500/5 text-amber-600 border-amber-200">
                  <Zap className="w-3 h-3 mr-1 text-amber-500" />
                  {sig}
                </Badge>
              ))}
            </div>
          </div>
        )}

        {tech_stack && tech_stack.length > 0 && (
          <div className="flex flex-col gap-2">
            <span className="text-[10px] text-muted-foreground font-bold uppercase tracking-wider">Tech Stack</span>
            <div className="flex flex-wrap gap-1.5">
              {tech_stack.map((tech, idx) => (
                <Badge key={idx} variant="outline" className="text-[10px] bg-indigo-500/5 text-indigo-600 border-indigo-200">
                  <Settings className="w-3 h-3 mr-1 text-indigo-500" />
                  {tech}
                </Badge>
              ))}
            </div>
          </div>
        )}
      </CardContent>

      {website && (
        <CardFooter className="pt-0 pb-4 mt-auto">
          <a
            href={website.startsWith('http') ? website : `https://${website}`}
            target="_blank"
            rel="noopener noreferrer"
            className="text-sm text-primary hover:text-primary/80 hover:underline flex items-center gap-1 font-medium"
          >
            Visit Website <ExternalLink className="w-3 h-3" />
          </a>
        </CardFooter>
      )}
    </Card>
  );
}
