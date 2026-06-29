'use client';
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { getDefaults, createWorkflow } from '@/lib/api';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { AlertCircle, Rocket, Loader2, Target, Settings2, X } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

export default function NewWorkflow() {
  const router = useRouter();
  
  // State for form fields
  const [objective, setObjective] = useState('');
  const [industries, setIndustries] = useState('');
  const [minEmployees, setMinEmployees] = useState(50);
  const [maxEmployees, setMaxEmployees] = useState(500);
  const [minRevenue, setMinRevenue] = useState('$5M');
  const [maxRevenue, setMaxRevenue] = useState('$50M');
  const [growthSignals, setGrowthSignals] = useState('');
  const [techSignals, setTechSignals] = useState('');
  const [triggerKeywords, setTriggerKeywords] = useState('');

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  // Load defaults on mount
  useEffect(() => {
    async function loadDefaults() {
      try {
        const defaults = await getDefaults();
        setObjective('Find potential customers for SupportAI - AI-powered customer support software targeting scaling e-commerce companies.');
        
        const icp = defaults.icp_config;
        setIndustries(icp.industries.join(', '));
        setMinEmployees(icp.employee_range[0]);
        setMaxEmployees(icp.employee_range[1]);
        setMinRevenue(icp.revenue_range[0]);
        setMaxRevenue(icp.revenue_range[1]);
        setGrowthSignals(icp.growth_signals.join(', '));
        setTechSignals(icp.tech_signals.join(', '));
        setTriggerKeywords('funding, hiring customer support, Shopify ecommerce, Zendesk expansion');
      } catch (err) {
        console.error('Failed to load default configuration:', err);
        setError('Failed to contact API server to load defaults.');
      } finally {
        setLoading(false);
      }
    }
    loadDefaults();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);

    const payload = {
      objective,
      icp_config: {
        industries: industries.split(',').map((x) => x.trim()).filter(Boolean),
        employee_range: [parseInt(minEmployees) || 0, parseInt(maxEmployees) || 1000],
        revenue_range: [minRevenue.trim(), maxRevenue.trim()],
        growth_signals: growthSignals.split(',').map((x) => x.trim()).filter(Boolean),
        tech_signals: techSignals.split(',').map((x) => x.trim()).filter(Boolean)
      },
      trigger_keywords: triggerKeywords.split(',').map((x) => x.trim()).filter(Boolean)
    };

    try {
      const response = await createWorkflow(payload);
      if (response && response.workflow_id) {
        router.push(`/workflow/${response.workflow_id}`);
      } else {
        throw new Error('No workflow ID returned from server.');
      }
    } catch (err) {
      console.error('Error launching workflow:', err);
      setError(err.message || 'Error occurred while communicating with the backend.');
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-24 text-muted-foreground max-w-4xl mx-auto">
        <Loader2 className="h-10 w-10 animate-spin mb-4 text-indigo-500" />
        <div className="text-lg">Loading configuration defaults...</div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto animate-in fade-in duration-500 pb-12">
      <div className="mb-8 text-center sm:text-left">
        <h1 className="text-3xl font-extrabold tracking-tight mb-2">
          Launch <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-purple-600">New Workflow</span>
        </h1>
        <p className="text-muted-foreground">
          Configure parameters for the Planner Agent to dynamically orchestrate discovery.
        </p>
      </div>

      {error && (
        <Alert variant="destructive" className="mb-6 bg-destructive/10">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Error</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      <form onSubmit={handleSubmit}>
        <Card className="border-border/50 shadow-lg bg-card/50 backdrop-blur-sm">
          <CardHeader className="border-b border-border/50 pb-6">
            <div className="flex items-center gap-2">
              <Target className="w-5 h-5 text-indigo-500" />
              <CardTitle>Research Objective</CardTitle>
            </div>
            <CardDescription>
              Tell the Planner Agent what service/product you represent and who you want to discover.
            </CardDescription>
          </CardHeader>
          <CardContent className="pt-6 flex flex-col gap-8">
            <div className="flex flex-col gap-3">
              <textarea
                className="flex min-h-[100px] w-full rounded-md border border-input bg-background/50 px-3 py-2 text-sm shadow-sm placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50 resize-y"
                required
                placeholder="Define the business discovery goal..."
                value={objective}
                onChange={(e) => setObjective(e.target.value)}
                disabled={submitting}
              />
            </div>

            <div className="space-y-6">
              <div className="flex items-center gap-2 border-b border-border/50 pb-2">
                <Settings2 className="w-5 h-5 text-indigo-500" />
                <h3 className="text-lg font-semibold tracking-tight">ICP Parameter Constraints</h3>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2">
                  <Label>Target Industries</Label>
                  <Input
                    type="text"
                    placeholder="E-commerce, SaaS, Fintech"
                    value={industries}
                    onChange={(e) => setIndustries(e.target.value)}
                    disabled={submitting}
                    className="bg-background/50"
                  />
                  <p className="text-[11px] text-muted-foreground">Comma-separated</p>
                </div>

                <div className="space-y-2">
                  <Label>Trigger Search Keywords</Label>
                  <Input
                    type="text"
                    placeholder="funding, hiring support"
                    value={triggerKeywords}
                    onChange={(e) => setTriggerKeywords(e.target.value)}
                    disabled={submitting}
                    className="bg-background/50"
                  />
                  <p className="text-[11px] text-muted-foreground">Comma-separated</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2">
                  <Label>Min / Max Employees</Label>
                  <div className="flex gap-3">
                    <Input
                      type="number"
                      placeholder="Min"
                      value={minEmployees}
                      onChange={(e) => setMinEmployees(e.target.value)}
                      disabled={submitting}
                      className="bg-background/50"
                    />
                    <Input
                      type="number"
                      placeholder="Max"
                      value={maxEmployees}
                      onChange={(e) => setMaxEmployees(e.target.value)}
                      disabled={submitting}
                      className="bg-background/50"
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label>Min / Max Revenue</Label>
                  <div className="flex gap-3">
                    <Input
                      type="text"
                      placeholder="Min e.g. $5M"
                      value={minRevenue}
                      onChange={(e) => setMinRevenue(e.target.value)}
                      disabled={submitting}
                      className="bg-background/50"
                    />
                    <Input
                      type="text"
                      placeholder="Max e.g. $50M"
                      value={maxRevenue}
                      onChange={(e) => setMaxRevenue(e.target.value)}
                      disabled={submitting}
                      className="bg-background/50"
                    />
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2">
                  <Label>Preferred Growth Signals</Label>
                  <Input
                    type="text"
                    placeholder="funding, hiring support, expanding offices"
                    value={growthSignals}
                    onChange={(e) => setGrowthSignals(e.target.value)}
                    disabled={submitting}
                    className="bg-background/50"
                  />
                  <p className="text-[11px] text-muted-foreground">Comma-separated</p>
                </div>

                <div className="space-y-2">
                  <Label>Tech Stack Signals</Label>
                  <Input
                    type="text"
                    placeholder="Shopify, Zendesk, Salesforce"
                    value={techSignals}
                    onChange={(e) => setTechSignals(e.target.value)}
                    disabled={submitting}
                    className="bg-background/50"
                  />
                  <p className="text-[11px] text-muted-foreground">Comma-separated</p>
                </div>
              </div>
            </div>
          </CardContent>
          
          <CardFooter className="flex justify-end gap-3 border-t border-border/50 pt-6">
            <Button
              type="button"
              variant="outline"
              onClick={() => router.push('/')}
              disabled={submitting}
            >
              <X className="w-4 h-4 mr-2" />
              Cancel
            </Button>
            <Button
              type="submit"
              className="bg-indigo-600 hover:bg-indigo-700 text-white"
              disabled={submitting}
            >
              {submitting ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Initializing Agent Flow...
                </>
              ) : (
                <>
                  Execute Workflow <Rocket className="w-4 h-4 ml-2" />
                </>
              )}
            </Button>
          </CardFooter>
        </Card>
      </form>
    </div>
  );
}
