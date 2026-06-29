'use client';
import { Card } from "@/components/ui/card";
import { Activity, CheckCircle2, TrendingUp, FolderGit2 } from "lucide-react";

export default function WorkflowStats({ workflows = [] }) {
  const totalRun = workflows.length;
  const activeCount = workflows.filter((w) => ['running', 'created'].includes(w.status)).length;
  const approvedCount = workflows.filter((w) => w.status === 'approved').length;
  const rejectedCount = workflows.filter((w) => w.status === 'rejected').length;
  
  const approvalRate = totalRun > 0 ? Math.round((approvedCount / (approvedCount + rejectedCount || 1)) * 100) : 100;

  const stats = [
    { name: 'Total Workflows', value: totalRun, icon: <FolderGit2 className="w-5 h-5 text-indigo-500" />, borderColor: 'border-t-indigo-500' },
    { name: 'Active Cycles', value: activeCount, icon: <Activity className="w-5 h-5 text-purple-500" />, borderColor: 'border-t-purple-500' },
    { name: 'Approved Runs', value: approvedCount, icon: <CheckCircle2 className="w-5 h-5 text-emerald-500" />, borderColor: 'border-t-emerald-500' },
    { name: 'Approval Rate', value: `${approvalRate}%`, icon: <TrendingUp className="w-5 h-5 text-amber-500" />, borderColor: 'border-t-amber-500' },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 w-full mb-8">
      {stats.map((stat, idx) => (
        <Card 
          key={idx} 
          className={`p-6 border-t-[3px] ${stat.borderColor} shadow-sm hover:shadow-md transition-shadow flex items-center justify-between bg-card/50 backdrop-blur-sm animate-in fade-in slide-in-from-bottom-4`}
          style={{ animationDelay: `${idx * 100}ms`, animationFillMode: 'both' }}
        >
          <div className="flex flex-col gap-1">
            <div className="text-sm text-muted-foreground font-medium">{stat.name}</div>
            <div className="text-3xl font-extrabold tracking-tight">{stat.value}</div>
          </div>
          <div className="w-12 h-12 rounded-xl bg-secondary/50 border border-border/50 flex items-center justify-center">
            {stat.icon}
          </div>
        </Card>
      ))}
    </div>
  );
}
