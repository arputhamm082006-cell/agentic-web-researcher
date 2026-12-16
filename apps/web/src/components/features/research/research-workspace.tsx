"use client";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Progress } from "@/components/ui/progress";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { formatRelativeTime, formatStatus } from "@/lib/utils/formatting";
import {
  Clock,
  CheckCircle,
  Loader2,
  FileText,
  RefreshCcw,
  MessageSquare,
  Search,
  Archive,
  AlertCircle,
} from "lucide-react";

interface ResearchRun {
  id: string;
  status: string;
  progress: number;
  current_stage: string;
  started_at: string;
  completed_at: string | null;
  query: string;
  error?: string | null;
}

interface ResearchWorkspaceProps {
  run: ResearchRun | null;
}

export function ResearchWorkspace({ run }: ResearchWorkspaceProps) {
  const stages = [
    { id: "planning", label: "Planning", icon: MessageSquare },
    { id: "searching", label: "Searching", icon: Search },
    { id: "extracting", label: "Extracting", icon: Archive },
    { id: "analyzing", label: "Analyzing", icon: FileText },
    { id: "verifying", label: "Verifying", icon: CheckCircle },
    { id: "reporting", label: "Reporting", icon: RefreshCcw },
  ];

  const currentStageIndex = stages.findIndex((s) => s.id === run?.current_stage);
  const progress = run ? run.progress : 0;

  return (
    <Tabs defaultValue="overview" className="w-full">
      <TabsList className="w-full justify-start rounded-none border-b border-border bg-transparent px-4">
        <TabsTrigger value="overview" className="gap-1.5">Overview</TabsTrigger>
        <TabsTrigger value="progress" className="gap-1.5">Progress</TabsTrigger>
        <TabsTrigger value="sources" className="gap-1.5">Sources</TabsTrigger>
        <TabsTrigger value="findings" className="gap-1.5">Findings</TabsTrigger>
        <TabsTrigger value="report" className="gap-1.5">Report</TabsTrigger>
      </TabsList>

      <TabsContent value="overview" className="mt-6 space-y-6">
        {run ? (
          <>
            <div className="flex items-center gap-3">
              {run.status === "completed" ? (
                <CheckCircle className="h-8 w-8 text-emerald-500" />
              ) : run.status === "failed" ? (
                <AlertCircle className="h-8 w-8 text-red-500" />
              ) : (
                <Loader2 className="h-8 w-8 text-primary animate-spin" />
              )}
              <div>
                <h1 className="text-2xl font-bold">
                  {run.status === "completed" ? "Research Complete" : run.status === "failed" ? "Research Failed" : "Research In Progress"}
                </h1>
                <p className="text-muted-foreground mt-1">{run.query}</p>
              </div>
            </div>

            {run.error && (
              <Card className="border-red-200 bg-red-50">
                <CardContent className="py-4">
                  <div className="flex items-start gap-3">
                    <AlertCircle className="h-5 w-5 text-red-500 mt-0.5" />
                    <div>
                      <p className="font-medium text-red-800">Error</p>
                      <p className="text-sm text-red-700 mt-1">{run.error}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}

            <div className="grid gap-6 md:grid-cols-3">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">Status</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex items-center gap-3">
                    <Badge variant={run.status === "completed" ? "default" : "secondary"}>
                      {formatStatus(run.status)}
                    </Badge>
                    <span className="text-sm text-muted-foreground">
                      {run.status === "completed" && run.completed_at
                        ? `Completed ${formatRelativeTime(run.completed_at)}`
                        : run.status === "failed"
                        ? "Failed"
                        : "In progress"}
                    </span>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">Progress</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="text-sm text-muted-foreground">
                      {currentStageIndex >= 0 ? `${stages[currentStageIndex].label} stage` : "Not started"}
                    </div>
                    <Progress value={progress} className="h-2" />
                    <div className="text-sm font-medium">{Math.round(progress)}% complete</div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">Timeline</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-muted-foreground">Started</span>
                    <span>{formatRelativeTime(run.started_at)}</span>
                  </div>
                  {run.completed_at && (
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-muted-foreground">Completed</span>
                      <span>{formatRelativeTime(run.completed_at)}</span>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>

            <Separator />

            <div className="flex justify-end">
              <Button variant="default" className="gap-2">
                <FileText className="h-4 w-4" />
                View Full Report
              </Button>
            </div>
          </>
        ) : (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <Loader2 className="h-12 w-12 text-muted-foreground animate-spin mb-4" />
            <h2 className="text-xl font-semibold">Loading research...</h2>
            <p className="text-muted-foreground mt-1">Please wait while we gather your research data.</p>
          </div>
        )}
      </TabsContent>

      <TabsContent value="progress" className="mt-6 space-y-6">
        {run ? (
          <Card>
            <CardHeader>
              <CardTitle>Research Progress</CardTitle>
              <CardDescription>Track the progress of your research through each stage.</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-6">
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span>Overall Progress</span>
                    <span className="font-medium">{Math.round(progress)}%</span>
                  </div>
                  <Progress value={progress} className="h-3" />
                </div>
                <Separator />
                <div>
                  <h3 className="text-sm font-medium mb-4">Stage Progress</h3>
                  <div className="space-y-3">
                    {stages.map((stage, index) => {
                      const isComplete = index < currentStageIndex;
                      const isCurrent = index === currentStageIndex;
                      const Icon = stage.icon;

                      return (
                        <div
                          key={stage.id}
                          className={`flex items-center gap-4 rounded-lg border bg-card p-4 transition-all ${
                            isComplete ? "border-emerald-200 bg-emerald-50/50" : isCurrent ? "border-primary/50 bg-primary/5" : "border-border"
                          }`}
                        >
                          <div
                            className={`flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-full ${
                              isComplete ? "bg-emerald-500 text-white" : isCurrent ? "bg-primary text-primary-foreground animate-pulse" : "bg-muted text-muted-foreground"
                            }`}
                          >
                            {isComplete ? (
                              <CheckCircle className="h-5 w-5" />
                            ) : isCurrent ? (
                              <Loader2 className="h-5 w-5 animate-spin" />
                            ) : (
                              <Icon className="h-5 w-5" />
                            )}
                          </div>
                          <div className="flex-1">
                            <div className="flex items-center gap-2">
                              <span
                                className={`font-medium ${
                                  isComplete ? "text-emerald-700" : isCurrent ? "text-primary" : "text-muted-foreground"
                                }`}
                              >
                                {stage.label}
                              </span>
                              {isComplete && (
                                <Badge variant="outline" className="border-emerald-300 text-emerald-700 bg-emerald-50/50 text-xs">
                                  Complete
                                </Badge>
                              )}
                              {isCurrent && (
                                <Badge variant="outline" className="border-primary text-primary bg-primary/10 text-xs">
                                  In Progress
                                </Badge>
                              )}
                            </div>
                            <p className="text-sm text-muted-foreground mt-0.5">
                              {isComplete ? "Completed successfully" : isCurrent ? "Currently processing..." : "Waiting to start"}
                            </p>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        ) : (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <Loader2 className="h-12 w-12 text-muted-foreground animate-spin mb-4" />
            <h2 className="text-xl font-semibold">Loading progress...</h2>
          </div>
        )}
      </TabsContent>

      <TabsContent value="sources" className="mt-6 space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Sources</CardTitle>
            <CardDescription>View and manage the sources used in this research.</CardDescription>
          </CardHeader>
          <CardContent>
            {run ? (
              <div className="flex flex-col items-center py-8 text-center">
                <Archive className="h-12 w-12 text-muted-foreground mb-4" />
                <h3 className="text-lg font-medium">No sources collected yet</h3>
                <p className="text-sm text-muted-foreground mt-1 max-w-md">
                  Sources will appear here as they are collected during the research process.
                </p>
              </div>
            ) : (
              <div className="flex flex-col items-center py-8 text-center">
                <Loader2 className="h-12 w-12 text-muted-foreground animate-spin mb-4" />
                <h3 className="text-lg font-medium">Loading sources...</h3>
              </div>
            )}
          </CardContent>
        </Card>
      </TabsContent>

      <TabsContent value="findings" className="mt-6 space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Findings & Claims</CardTitle>
            <CardDescription>Review the findings and claims from this research.</CardDescription>
          </CardHeader>
          <CardContent>
            {run ? (
              <div className="flex flex-col items-center py-8 text-center">
                <FileText className="h-12 w-12 text-muted-foreground mb-4" />
                <h3 className="text-lg font-medium">No findings yet</h3>
                <p className="text-sm text-muted-foreground mt-1 max-w-md">
                  Findings and claims will appear here as they are analyzed during the research process.
                </p>
              </div>
            ) : (
              <div className="flex flex-col items-center py-8 text-center">
                <Loader2 className="h-12 w-12 text-muted-foreground animate-spin mb-4" />
                <h3 className="text-lg font-medium">Loading findings...</h3>
              </div>
            )}
          </CardContent>
        </Card>
      </TabsContent>

      <TabsContent value="report" className="mt-6 space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Research Report</CardTitle>
            <CardDescription>View, download, or export the generated research report.</CardDescription>
          </CardHeader>
          <CardContent>
            {run?.status === "completed" ? (
              <div className="space-y-6">
                <div className="flex items-center gap-3">
                  <CheckCircle className="h-10 w-10 text-emerald-500" />
                  <div>
                    <h3 className="text-lg font-medium">Report Generated</h3>
                    <p className="text-sm text-muted-foreground">Your research report is ready for review.</p>
                  </div>
                </div>
                <div className="grid gap-4 sm:grid-cols-2">
                  <Button variant="default" className="gap-2">
                    <FileText className="h-4 w-4" />
                    View Report
                  </Button>
                  <Button variant="outline" className="gap-2">
                    <RefreshCcw className="h-4 w-4" />
                    Download Markdown
                  </Button>
                </div>
              </div>
            ) : run ? (
              <div className="flex flex-col items-center py-8 text-center">
                <Loader2 className="h-12 w-12 text-muted-foreground animate-spin mb-4" />
                <h3 className="text-lg font-medium">Report in progress...</h3>
                <p className="text-sm text-muted-foreground mt-1">
                  The report will be available once all research stages are complete.
                </p>
              </div>
            ) : (
              <div className="flex flex-col items-center py-8 text-center">
                <Loader2 className="h-12 w-12 text-muted-foreground animate-spin mb-4" />
                <h3 className="text-lg font-medium">Loading report...</h3>
              </div>
            )}
          </CardContent>
        </Card>
      </TabsContent>
    </Tabs>
  );
}
