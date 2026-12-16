"use client";

import { formatRelativeTime } from "@/lib/utils/formatting";
import { RunStatusBadge } from "./run-status-badge";
import { FileText, Clock, Trash2, ExternalLink } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import * as React from "react";
import { useResearchHistory } from "@/lib/hooks/use-research-history";

interface RunItem {
  id: string;
  title: string | null;
  status: string;
  created_at: string;
  updated_at: string;
  query: string | null;
}

export function ResearchHistoryList() {
  const { data, isLoading } = useResearchHistory();
  const runs: RunItem[] = data?.items ?? [];

  const handleDelete = async (id: string) => {
    if (!confirm("Delete this research? This cannot be undone.")) return;
    await fetch(`/api/v1/${id}`, { method: "DELETE" });
    window.location.reload();
  };

  if (isLoading) {
    return (
      <div className="space-y-4">
        {Array.from({ length: 3 }).map((_, i) => (
          <div key={i} className="animate-pulse rounded-lg bg-muted/50 h-20" />
        ))}
      </div>
    );
  }

  if (runs.length === 0) {
    return (
      <div className="rounded-lg border bg-card p-8 text-center">
        <FileText className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
        <h3 className="text-lg font-medium">No research yet</h3>
        <p className="text-sm text-muted-foreground">
          Start your first research to see results here.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {runs.map((run) => (
        <Card key={run.id} className="overflow-hidden">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 pt-0">
            <div className="flex items-center gap-2 min-w-0">
              <FileText className="h-4 w-4 text-muted-foreground flex-shrink-0" />
              <div className="min-w-0">
                <p className="truncate font-medium">{run.title ?? "Untitled Research"}</p>
                <p className="text-xs text-muted-foreground line-clamp-1">{run.query ?? "No query"}</p>
              </div>
            </div>
            <div className="flex items-center gap-2 flex-shrink-0">
              <RunStatusBadge status={run.status as any} />
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8"
                onClick={() => handleDelete(run.id)}
                title="Delete"
              >
                <Trash2 className="h-4 w-4" />
              </Button>
            </div>
          </CardHeader>
          <CardContent className="flex items-center gap-4 pt-0">
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Clock className="h-3.5 w-3.5" />
              <span>{formatRelativeTime(run.created_at)}</span>
            </div>
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <ExternalLink className="h-3.5 w-3.5" />
              <a
                href={`/research/${run.id}`}
                className="hover:text-primary truncate font-mono"
                onClick={(e) => e.stopPropagation()}
              >
                {run.id.slice(0, 8)}...
              </a>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
