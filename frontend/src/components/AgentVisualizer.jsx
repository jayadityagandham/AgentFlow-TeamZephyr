'use client';

import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { CheckCircle2, Circle, Loader2, XCircle } from "lucide-react";

export default function AgentVisualizer({ agentLogs = [], activeAgent = null, currentMessage = '' }) {
  const pipeline = [
    { id: 'PlannerAgent', name: 'Planner Agent', desc: 'Analyzes target and creates execution roadmap.' },
    { id: 'TriggerMonitor', name: 'Trigger Monitor', desc: 'Monitors web/news for market triggers.' },
    { id: 'ICPMatcher', name: 'ICP Matcher', desc: 'Screens companies against qualification criteria.' },
    { id: 'CompanyEnrichment', name: 'Company Enrichment', desc: 'Gathers firmographics, tech stack, and growth details.' },
    { id: 'ContactDiscovery', name: 'Contact Discovery', desc: 'Finds decision-makers & enriches contact info.' },
    { id: 'Summarizer', name: 'Summarizer Agent', desc: 'Synthesizes recommendations & designs action plan.' },
  ];

  // Helper to resolve the status of an agent in the pipeline
  const getAgentStatus = (agentId) => {
    // Find the latest log for this agent
    const logsForAgent = agentLogs.filter((l) => l.agent === agentId);
    if (logsForAgent.length === 0) {
      if (activeAgent === agentId) return 'running';
      return 'waiting';
    }
    const latestLog = logsForAgent[logsForAgent.length - 1];
    return latestLog.status; // 'running', 'completed', 'error'
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle2 className="w-5 h-5 text-emerald-500" />;
      case 'running':
        return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />;
      case 'error':
        return <XCircle className="w-5 h-5 text-destructive" />;
      default:
        return <Circle className="w-5 h-5 text-muted-foreground/50" />;
    }
  };

  const getBadgeVariant = (status) => {
    switch (status) {
      case 'completed':
        return 'default';
      case 'running':
        return 'secondary';
      case 'error':
        return 'destructive';
      default:
        return 'outline';
    }
  };

  return (
    <div className="flex flex-col gap-2">
      <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
        <span className="text-xl">🤖</span> Agent Execution Pipeline
      </h3>

      <div className="flex flex-col">
        {pipeline.map((step, idx) => {
          const status = getAgentStatus(step.id);
          const isLast = idx === pipeline.length - 1;
          const isActive = status === 'running';

          // Get the latest log message for this step
          const stepLogs = agentLogs.filter((l) => l.agent === step.id);
          const lastMsg = isActive && currentMessage ? currentMessage : (stepLogs[stepLogs.length - 1]?.message || '');

          return (
            <div key={step.id} className="relative">
              <Card className={`p-4 transition-all duration-300 ${isActive ? 'bg-primary/5 border-primary shadow-[0_0_15px_rgba(var(--primary),0.2)]' : 'bg-card'}`}>
                <div className="flex justify-between items-center">
                  <div className="flex flex-col">
                    <h4 className="flex items-center gap-3 text-base font-semibold">
                      {getStatusIcon(status)}
                      <span className={status === 'waiting' ? 'text-muted-foreground' : 'text-foreground'}>
                        {step.name}
                      </span>
                    </h4>
                    <p className="text-xs text-muted-foreground mt-1 ml-8">{step.desc}</p>
                  </div>
                  <Badge variant={getBadgeVariant(status)} className={`uppercase text-[10px] ${status === 'completed' ? 'bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 border-emerald-500/20' : ''}`}>
                    {status}
                  </Badge>
                </div>

                {lastMsg && (
                  <div className={`mt-3 ml-8 p-3 rounded-md text-xs font-mono border-l-2 whitespace-pre-wrap ${status === 'error' ? 'bg-destructive/10 text-destructive border-destructive' : 'bg-primary/10 text-primary border-primary'}`}>
                    {lastMsg}
                  </div>
                )}
              </Card>

              {!isLast && (
                <div className="w-full flex justify-start pl-[26px] py-1">
                  <div className={`w-[2px] h-6 ${status === 'completed' ? 'bg-emerald-500/50' : 'bg-border'}`} />
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
