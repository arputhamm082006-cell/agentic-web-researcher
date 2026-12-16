"use client";

import { useState } from "react";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useSources } from "@/lib/hooks/use-sources";
import { SourceStatusBadge } from "./source-card";
import { Search, Filter, RefreshCcw, X } from "lucide-react";
import { cn } from "@/lib/utils/cn";

interface SourcePanelProps {
  researchId: string;
}

export function SourcePanel({ researchId }: SourcePanelProps) {
  const { data: sources, isLoading, error } = useSources(researchId);

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<string | null>(null);
  const [typeFilter, setTypeFilter] = useState<string | null>(null);

  const filteredSources = sources?.filter((source) => {
    const matchesSearch =
      !search ||
      source.title?.toLowerCase().includes(search.toLowerCase()) ||
      source.url?.toLowerCase().includes(search.toLowerCase());
    const matchesStatus = !statusFilter || source.status === statusFilter;
    const matchesType = !typeFilter || (source as any).source_type === typeFilter;
    return matchesSearch && matchesStatus && matchesType;
  });

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 pt-0">
        <div className="space-y-1">
          <CardTitle className="text-base font-medium">Sources</CardTitle>
          <CardDescription className="text-xs">
            {sources?.length ?? 0} sources collected
          </CardDescription>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="icon" className="h-8 w-8">
            <RefreshCcw className="h-4 w-4" />
          </Button>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex flex-wrap gap-2">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search sources..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9"
            />
          </div>
          <div className="flex gap-2">
            <select
              value={statusFilter ?? ""}
              onChange={(e) => setStatusFilter(e.target.value || null)}
              className="flex h-9 w-[130px] rounded-md border border-input bg-background px-2 text-sm ring-offset-background focus:outline-none focus:ring-2 focus:ring-ring"
            >
              <option value="">All statuses</option>
              <option value="pending">Pending</option>
              <option value="verified">Verified</option>
              <option value="rejected">Rejected</option>
            </select>
            <select
              value={typeFilter ?? ""}
              onChange={(e) => setTypeFilter(e.target.value || null)}
              className="flex h-9 w-[130px] rounded-md border border-input bg-background px-2 text-sm ring-offset-background focus:outline-none focus:ring-2 focus:ring-ring"
            >
              <option value="">All types</option>
              <option value="article">Article</option>
              <option value="research_paper">Research paper</option>
              <option value="news">News</option>
              <option value="video">Video</option>
            </select>
          </div>
        </div>

        {isLoading && (
          <div className="space-y-2">
            {Array.from({ length: 3 }).map((_, i) => (
              <div key={i} className="h-16 animate-pulse rounded-lg bg-muted/50" />
            ))}
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            Failed to load sources: {error.message}
          </div>
        )}

        {!isLoading && (!filteredSources || filteredSources.length === 0) && (
          <div className="py-8 text-center text-sm text-muted-foreground">
            No sources found
          </div>
        )}

        {filteredSources?.length ? (
          <div className="space-y-2">
            {filteredSources.map((source) => (
              <div
                key={source.id}
                className="flex items-start gap-3 rounded-lg border bg-card p-3"
              >
                <SourceStatusBadge status={source.status as any} />
                <div className="min-w-0 flex-1">
                  <a
                    href={source.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="font-medium hover:text-primary truncate underline underline-offset-2"
                    onClick={(e) => e.stopPropagation()}
                  >
                    {source.title ?? "Untitled"}
                  </a>
                  <p className="text-sm text-muted-foreground truncate">
                    {source.url}
                  </p>
                  <div className="flex items-center gap-2 mt-1">
                    <Badge variant="secondary" className="text-xs">
                      {(source as any).source_type ?? ""}
                    </Badge>
                    {(source as any).relevance_score != null && (
                      <span className="text-xs text-muted-foreground">
                        Relevance: {Math.round((source as any).relevance_score * 100)}%
                      </span>
                    )}
                  </div>
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-8 w-8"
                  onClick={() => {/* TODO: open source detail */}}
                >
                  <Filter className="h-4 w-4" />
                </Button>
              </div>
            ))}
          </div>
        ) : (
          <div className="py-8 text-center text-sm text-muted-foreground">
            No sources found
          </div>
        )}
      </CardContent>
    </Card>
  );
}
