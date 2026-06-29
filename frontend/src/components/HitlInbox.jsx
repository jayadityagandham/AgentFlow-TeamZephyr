'use client';
import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { User, Check, X, Loader2 } from "lucide-react";

export default function HitlInbox({ status, summary, onApprove, onReject }) {
  const [feedback, setFeedback] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (status !== 'awaiting_approval' && status !== 'approved' && status !== 'rejected') {
    return null;
  }

  const handleApprove = async () => {
    setSubmitting(true);
    await onApprove();
    setSubmitting(false);
  };

  const handleReject = async () => {
    setSubmitting(true);
    await onReject(feedback);
    setSubmitting(false);
  };

  const getStatusBadge = () => {
    if (status === 'awaiting_approval') return <Badge variant="secondary" className="bg-amber-500/10 text-amber-500 hover:bg-amber-500/20">Pending Approval</Badge>;
    if (status === 'approved') return <Badge variant="secondary" className="bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20">Approved</Badge>;
    return <Badge variant="destructive">Rejected</Badge>;
  };

  return (
    <Card className="border-t-4 border-t-indigo-500 shadow-lg animate-in slide-in-from-bottom-4 duration-500">
      <CardHeader className="pb-4">
        <div className="flex justify-between items-center">
          <CardTitle className="text-lg flex items-center gap-2">
            <User className="w-5 h-5 text-indigo-500" />
            Human-in-the-Loop Review
          </CardTitle>
          {getStatusBadge()}
        </div>
        {status === 'awaiting_approval' && (
          <p className="text-sm text-muted-foreground mt-2">
            The agents have completed their research cycle. Please review the findings below. You can approve to finalize the outreach campaign, or reject and provide feedback for re-planning.
          </p>
        )}
      </CardHeader>
      
      <CardContent className="flex flex-col gap-6">
        {summary && (
          <div className="bg-secondary/30 border border-border/50 rounded-lg p-4 flex flex-col gap-4">
            {summary.executive_summary && (
              <div>
                <div className="text-xs text-muted-foreground font-semibold uppercase mb-2 tracking-wider">Executive Summary</div>
                <p className="text-sm text-foreground/90 whitespace-pre-wrap break-words">{summary.executive_summary}</p>
              </div>
            )}

            {summary.recommended_next_actions && summary.recommended_next_actions.length > 0 && (
              <div>
                <div className="text-xs text-muted-foreground font-semibold uppercase mb-2 tracking-wider">Recommended Outreach Strategies</div>
                <ul className="text-sm text-foreground/90 pl-5 list-disc flex flex-col gap-1.5">
                  {summary.recommended_next_actions.map((action, idx) => (
                    <li key={idx} className="break-words">{action}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {status === 'awaiting_approval' ? (
          <div className="flex flex-col gap-4">
            <div className="flex flex-col gap-2">
              <label className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70">
                Rejection Feedback (Optional)
              </label>
              <textarea
                className="flex min-h-[80px] w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm shadow-sm placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50"
                placeholder="e.g., Target companies are too small. Focus on series B+ tech startups only."
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                disabled={submitting}
              />
            </div>

            <div className="flex gap-3 justify-end mt-2">
              <Button
                variant="outline"
                className="border-destructive/50 text-destructive hover:bg-destructive/10 hover:text-destructive"
                onClick={handleReject}
                disabled={submitting}
              >
                {submitting ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <X className="w-4 h-4 mr-2" />}
                Reject & Re-plan
              </Button>
              <Button
                className="bg-emerald-600 hover:bg-emerald-700 text-white"
                onClick={handleApprove}
                disabled={submitting}
              >
                {submitting ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <Check className="w-4 h-4 mr-2" />}
                Approve & Execute
              </Button>
            </div>
          </div>
        ) : (
          <div className={`p-3 border border-dashed rounded-lg text-sm text-center font-medium ${status === 'approved' ? 'bg-emerald-500/10 border-emerald-500/50 text-emerald-600' : 'bg-destructive/10 border-destructive/50 text-destructive'}`}>
            {status === 'approved' ? '✓ This workflow has been approved. The lead generation is finalized.' : '✗ This workflow was rejected.'}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
