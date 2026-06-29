'use client';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { getWorkflows } from '@/lib/api';
import WorkflowStats from '@/components/WorkflowStats';
import { Button } from "@/components/ui/button";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { AlertCircle, Rocket, ArrowRight, Bot, Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

export default function Dashboard() {
  const [workflows, setWorkflows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchWorkflows() {
      try {
        const data = await getWorkflows();
        setWorkflows(data);
      } catch (err) {
        console.error('Error fetching workflows:', err);
        setError('Could not connect to the backend server.');
      } finally {
        setLoading(false);
      }
    }
    fetchWorkflows();
    
    // Poll every 5 seconds for updates
    const interval = setInterval(fetchWorkflows, 5000);
    return () => clearInterval(interval);
  }, []);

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

  const formatDate = (isoStr) => {
    try {
      const d = new Date(isoStr);
      return d.toLocaleDateString() + ' ' + d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch (e) {
      return isoStr;
    }
  };

  return (
    <div className="max-w-6xl mx-auto animate-in fade-in duration-500">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight mb-2">
            Prospect Discovery <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-purple-600">Dashboard</span>
          </h1>
          <p className="text-muted-foreground text-sm">
            Monitor and configure intelligent customer discovery agents in real-time.
          </p>
        </div>
        <Link href="/workflow/new">
          <Button className="bg-indigo-600 hover:bg-indigo-700 text-white gap-2">
            Configure Workflow <Rocket className="w-4 h-4" />
          </Button>
        </Link>
      </div>

      {error && (
        <Alert variant="destructive" className="mb-6 bg-destructive/10">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Connection Error</AlertTitle>
          <AlertDescription>
            {error} — Make sure the FastAPI backend is running on port 8000.
          </AlertDescription>
        </Alert>
      )}

      <WorkflowStats workflows={workflows} />

      <Card className="mt-8 border-border/50 shadow-sm">
        <CardHeader className="flex flex-row items-center justify-between border-b border-border/50 pb-4">
          <CardTitle className="text-lg">Recent Research Cycles</CardTitle>
          <span className="text-xs text-muted-foreground bg-secondary px-2 py-1 rounded-full">{workflows.length} total cycles</span>
        </CardHeader>
        <CardContent className="p-0">
          {loading && workflows.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-16 text-muted-foreground">
              <Loader2 className="h-8 w-8 animate-spin mb-4 text-primary" />
              <div className="text-sm">Loading workflows...</div>
            </div>
          ) : workflows.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-16 px-6 text-center">
              <div className="w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center mb-4">
                <Bot className="w-8 h-8 text-primary" />
              </div>
              <h3 className="text-lg font-semibold mb-2">No workflows created yet</h3>
              <p className="text-sm text-muted-foreground max-w-sm mb-6">
                Create your first customer discovery workflow to start scanning the market for qualified prospects.
              </p>
              <Link href="/workflow/new">
                <Button variant="outline" className="gap-2 border-indigo-500 text-indigo-500 hover:bg-indigo-500/10">
                  Launch First Workflow <Rocket className="w-4 h-4" />
                </Button>
              </Link>
            </div>
          ) : (
            <Table>
              <TableHeader className="bg-secondary/30">
                <TableRow className="hover:bg-transparent">
                  <TableHead className="w-[50%]">Objective</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Created At</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {workflows.map((wf) => (
                  <TableRow key={wf.id} className="group hover:bg-secondary/20">
                    <TableCell className="font-medium max-w-[300px] truncate" title={wf.objective}>
                      {wf.objective}
                    </TableCell>
                    <TableCell>
                      {getStatusBadge(wf.status)}
                    </TableCell>
                    <TableCell className="text-muted-foreground text-xs">
                      {formatDate(wf.created_at)}
                    </TableCell>
                    <TableCell className="text-right">
                      <Link href={`/workflow/${wf.id}`}>
                        <Button variant="ghost" size="sm" className="text-indigo-500 hover:text-indigo-600 hover:bg-indigo-500/10 h-8">
                          View Pipeline <ArrowRight className="w-4 h-4 ml-2" />
                        </Button>
                      </Link>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
