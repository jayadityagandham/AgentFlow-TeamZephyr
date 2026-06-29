'use client';
import { useState, useEffect, useRef } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { getWorkflow, approveWorkflow, rejectWorkflow, streamWorkflow } from '@/lib/api';
import AgentVisualizer from '@/components/AgentVisualizer';
import HitlInbox from '@/components/HitlInbox';
import CompanyCard from '@/components/CompanyCard';
import ContactCard from '@/components/ContactCard';
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { ArrowLeft, Building2, Users, ScrollText, Loader2, AlertCircle, Mail } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

export default function WorkflowDetail() {
  const { id } = useParams();
  const router = useRouter();

  // State
  const [workflow, setWorkflow] = useState(null);
  const [agentLogs, setAgentLogs] = useState([]);
  const [activeAgent, setActiveAgent] = useState(null);
  const [currentMessage, setCurrentMessage] = useState('');
  const [activeTab, setActiveTab] = useState('companies'); // 'companies' | 'contacts' | 'logs'
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const eventSourceRef = useRef(null);

  // Load details
  async function loadWorkflowDetails(silent = false) {
    try {
      if (!silent) setLoading(true);
      const data = await getWorkflow(id);
      setWorkflow(data);
      if (data.agent_logs) {
        setAgentLogs(data.agent_logs);
      }
    } catch (err) {
      console.error('Error fetching workflow:', err);
      setError('Could not fetch details for this workflow.');
    } finally {
      if (!silent) setLoading(false);
    }
  }

  useEffect(() => {
    // 1. Initial Load
    loadWorkflowDetails();

    // 2. Establish Real-Time SSE Stream
    try {
      eventSourceRef.current = streamWorkflow(id, (event) => {
        // Event format: { agent: str, status: str, message: str, timestamp: str, data: dict }
        console.log('SSE Event:', event);
        
        if (event.agent === 'System') {
          // System updates workflow status
          loadWorkflowDetails(true);
        } else {
          // Add to agent logs
          setAgentLogs((prev) => {
            // Avoid duplicate log entries by checking timestamp + agent
            const exists = prev.some((l) => l.timestamp === event.timestamp && l.agent === event.agent);
            if (exists) return prev;
            return [...prev, event];
          });
          
          if (event.status === 'running') {
            setActiveAgent(event.agent);
            setCurrentMessage(event.message);
          } else {
            setActiveAgent(null);
            setCurrentMessage('');
            // Trigger silent reload to update companies/contacts/summary
            loadWorkflowDetails(true);
          }
        }
      });
    } catch (err) {
      console.error('Failed to establish SSE stream:', err);
    }

    // 3. Periodic polling fallback for state (every 4 seconds)
    const interval = setInterval(() => {
      loadWorkflowDetails(true);
    }, 4000);

    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
      clearInterval(interval);
    };
  }, [id]);

  const handleApprove = async () => {
    try {
      await approveWorkflow(id);
      await loadWorkflowDetails();
    } catch (err) {
      alert('Failed to approve workflow: ' + err.message);
    }
  };

  const handleReject = async (feedback) => {
    try {
      await rejectWorkflow(id, feedback);
      await loadWorkflowDetails();
    } catch (err) {
      alert('Failed to reject workflow: ' + err.message);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-24 text-muted-foreground max-w-4xl mx-auto">
        <Loader2 className="h-10 w-10 animate-spin mb-4 text-indigo-500" />
        <div className="text-lg">Loading workflow pipeline details...</div>
      </div>
    );
  }

  if (error || !workflow) {
    return (
      <div className="max-w-2xl mx-auto py-16 text-center flex flex-col items-center animate-in fade-in">
        <AlertCircle className="w-16 h-16 text-destructive mb-6" />
        <h2 className="text-2xl font-bold mb-4">Error Loading Workflow</h2>
        <p className="text-muted-foreground mb-8">
          {error || 'The requested workflow cycle does not exist or has been removed.'}
        </p>
        <Button onClick={() => router.push('/')} variant="default" className="bg-indigo-600 hover:bg-indigo-700">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Return to Dashboard
        </Button>
      </div>
    );
  }

  const getStatusBadge = (status) => {
    switch (status) {
      case 'completed':
      case 'approved':
        return <Badge className="bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20">{status.replace('_', ' ')}</Badge>;
      case 'running':
        return <Badge variant="secondary" className="bg-blue-500/10 text-blue-500 border-blue-200 hover:bg-blue-500/20 animate-pulse">{status}</Badge>;
      case 'awaiting_approval':
        return <Badge variant="outline" className="bg-amber-500/10 text-amber-500 border-amber-200">{status.replace('_', ' ')}</Badge>;
      case 'rejected':
      case 'error':
        return <Badge variant="destructive">{status}</Badge>;
      default:
        return <Badge variant="secondary" className="text-muted-foreground">{status.replace('_', ' ')}</Badge>;
    }
  };

  return (
    <div className="max-w-[1400px] mx-auto animate-in fade-in duration-500 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8 pb-6 border-b border-border/50">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-3 flex-wrap mb-2">
            <span className="text-xs font-mono text-muted-foreground bg-secondary/50 px-2 py-1 rounded-md border border-border/50">
              ID: {id}
            </span>
            {getStatusBadge(workflow.status)}
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight truncate" title={workflow.objective}>
            {workflow.objective}
          </h1>
        </div>
        <Button variant="outline" onClick={() => router.push('/')} className="shrink-0 group">
          <ArrowLeft className="w-4 h-4 mr-2 group-hover:-translate-x-1 transition-transform" />
          Return to Dashboard
        </Button>
      </div>

      {/* Main Grid Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-[1fr_1.4fr] gap-8 items-start">
        {/* Left Column - Pipeline visualizer */}
        <div className="flex flex-col gap-6 sticky top-24 min-w-0">
          <AgentVisualizer
            agentLogs={agentLogs}
            activeAgent={activeAgent}
            currentMessage={currentMessage}
          />
        </div>

        {/* Right Column - Results, HITL Approval, Enriched lists */}
        <div className="flex flex-col gap-6 min-w-0">
          {/* 1. HITL Inbox */}
          <HitlInbox
            status={workflow.status}
            summary={workflow.summary}
            onApprove={handleApprove}
            onReject={handleReject}
          />

          {/* 2. Results Tabs & Lists */}
          <Card className="flex flex-col min-h-[500px] overflow-hidden border-border/50 shadow-md bg-card/50 backdrop-blur-sm">
            <div className="flex flex-wrap border-b border-border/50 bg-secondary/30">
              <button
                onClick={() => setActiveTab('companies')}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-4 text-sm font-semibold transition-colors ${activeTab === 'companies' ? 'text-indigo-500 border-b-2 border-indigo-500 bg-background/50' : 'text-muted-foreground hover:text-foreground hover:bg-secondary/50'}`}
              >
                <Building2 className="w-4 h-4" />
                Target Companies ({workflow.companies?.length || 0})
              </button>
              <button
                onClick={() => setActiveTab('contacts')}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-4 text-sm font-semibold transition-colors ${activeTab === 'contacts' ? 'text-indigo-500 border-b-2 border-indigo-500 bg-background/50' : 'text-muted-foreground hover:text-foreground hover:bg-secondary/50'}`}
              >
                <Users className="w-4 h-4" />
                Decision Makers ({workflow.contacts?.length || 0})
              </button>
              <button
                onClick={() => setActiveTab('logs')}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-4 text-sm font-semibold transition-colors ${activeTab === 'logs' ? 'text-indigo-500 border-b-2 border-indigo-500 bg-background/50' : 'text-muted-foreground hover:text-foreground hover:bg-secondary/50'}`}
              >
                <ScrollText className="w-4 h-4" />
                Technical Logs
              </button>
              {(workflow.generated_emails && workflow.generated_emails.length > 0) && (
                <button
                  onClick={() => setActiveTab('campaign')}
                  className={`flex-1 flex items-center justify-center gap-2 px-4 py-4 text-sm font-semibold transition-colors ${activeTab === 'campaign' ? 'text-indigo-500 border-b-2 border-indigo-500 bg-background/50' : 'text-muted-foreground hover:text-foreground hover:bg-secondary/50'}`}
                >
                  <Mail className="w-4 h-4" />
                  Outreach ({workflow.generated_emails.length})
                </button>
              )}
            </div>

            <div className="flex-1 p-6 overflow-y-auto max-h-[700px]">
              {activeTab === 'companies' && (
                <div className="flex flex-col gap-4">
                  {(!workflow.companies || workflow.companies.length === 0) ? (
                    <div className="text-center text-muted-foreground py-16 flex flex-col items-center">
                      <Building2 className="w-12 h-12 text-muted-foreground/30 mb-4" />
                      <p>No companies identified yet.</p>
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {workflow.companies.map((company, idx) => (
                        <CompanyCard key={idx} company={company} />
                      ))}
                    </div>
                  )}
                </div>
              )}

              {activeTab === 'contacts' && (
                <div className="flex flex-col gap-4">
                  {(!workflow.contacts || workflow.contacts.length === 0) ? (
                    <div className="text-center text-muted-foreground py-16 flex flex-col items-center">
                      <Users className="w-12 h-12 text-muted-foreground/30 mb-4" />
                      <p>No decision-makers identified yet.</p>
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
                      {workflow.contacts.map((contact, idx) => (
                        <ContactCard key={idx} contact={contact} />
                      ))}
                    </div>
                  )}
                </div>
              )}

              {activeTab === 'logs' && (
                <div className="flex flex-col gap-2 font-mono text-xs bg-[#09090b] text-[#e4e4e7] p-4 rounded-md border border-border/50 max-h-[600px] overflow-y-auto">
                  {agentLogs.length === 0 ? (
                    <div className="text-muted-foreground">Pipeline waiting to start...</div>
                  ) : (
                    agentLogs.map((log, idx) => (
                      <div key={idx} className="break-all border-b border-white/5 pb-2 mb-2 last:border-0 last:pb-0 last:mb-0">
                        <span className="text-muted-foreground/60">[{new Date(log.timestamp).toLocaleTimeString()}]</span>{' '}
                        <span className="text-indigo-400 font-semibold">[{log.agent}]</span>:{' '}
                        <span className={log.status === 'error' ? 'text-destructive' : 'text-zinc-300'}>
                          {log.message}
                        </span>
                      </div>
                    ))
                  )}
                </div>
              )}

              {activeTab === 'campaign' && workflow.generated_emails && (
                <div className="flex flex-col gap-6">
                  {workflow.generated_emails.map((email, idx) => (
                    <div key={idx} className="bg-secondary/30 border border-border/50 rounded-lg p-5">
                      <div className="mb-4 pb-4 border-b border-border/50 text-sm">
                        <div className="flex justify-between items-center mb-2">
                          <span className="font-semibold text-foreground">To:</span>
                          <Badge variant="outline" className="bg-background/50">{email.recipient_name} ({email.company})</Badge>
                        </div>
                        <div className="flex justify-between items-center mb-2">
                          <span className="font-semibold text-foreground">Email:</span>
                          <span className="text-muted-foreground">{email.recipient_email}</span>
                        </div>
                        <div className="flex justify-between items-center">
                          <span className="font-semibold text-foreground">Subject:</span>
                          <span className="font-medium text-foreground/90">{email.subject}</span>
                        </div>
                      </div>
                      <div className="text-sm text-foreground/90 whitespace-pre-wrap leading-relaxed font-sans">
                        {email.body}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
