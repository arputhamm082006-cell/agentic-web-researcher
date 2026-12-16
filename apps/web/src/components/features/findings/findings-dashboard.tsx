"use client";

import * as React from "react";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { formatStatus } from "@/lib/utils/formatting";
import { CheckCircle, AlertCircle, Clock, Search, RefreshCcw } from "lucide-react";
import { cn } from "@/lib/utils/cn";

interface FindingsDashboardProps {
  researchId: string;
}

export function FindingsDashboard({ researchId }: FindingsDashboardProps) {
  const [expandedClaim, setExpandedClaim] = React.useState<string | null>(null);
  const [claims, setClaims] = React.useState<Claim[]>([]);
  const [loading, setLoading] = React.useState(true);

  // TODO: integrate with real API
  React.useEffect(() => {
    setLoading(true);
    setClaims([]);
    setLoading(false);
  }, []);

  const statusConfig: Record<string, { icon: React.ComponentType<{ className?: string }>; color: string; bg: string }> = {
    verified: { icon: CheckCircle, color: "text-emerald-700", bg: "bg-emerald-50 border-emerald-200" },
    partially_supported: { icon: AlertCircle, color: "text-amber-700", bg: "bg-amber-50 border-amber-200" },
    supported: { icon: CheckCircle, color: "text-blue-700", bg: "bg-blue-50 border-blue-200" },
    contradicted: { icon: AlertCircle, color: "text-red-700", bg: "bg-red-50 border-red-200" },
    unsupported: { icon: Clock, color: "text-gray-700", bg: "bg-gray-50 border-gray-200" },
  };

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 pt-0">
        <div className="space-y-1">
          <CardTitle className="text-base font-medium">Findings & Claims</CardTitle>
          <CardDescription className="text-xs">
            {claims.length} claims identified
          </CardDescription>
        </div>
        <Button variant="outline" size="sm" className="gap-2">
          <RefreshCcw className="h-4 w-4" />
          Refresh
        </Button>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Summary stats */}
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { label: "Verified", count: claims.filter((c) => c.status === "verified").length, icon: CheckCircle, color: "text-emerald-600" },
            { label: "Partially Supported", count: claims.filter((c) => c.status === "partially_supported").length, icon: AlertCircle, color: "text-amber-600" },
            { label: "Contradicted", count: claims.filter((c) => c.status === "contradicted").length, icon: AlertCircle, color: "text-red-600" },
            { label: "Unsupported", count: claims.filter((c) => c.status === "unsupported").length, icon: Clock, color: "text-gray-600" },
          ].map((stat) => (
            <div key={stat.label} className="flex items-center gap-3 rounded-lg border bg-card p-3">
              <stat.icon className={`h-5 w-5 ${stat.color}`} />
              <div>
                <div className="text-2xl font-bold">{stat.count}</div>
                <div className="text-xs text-muted-foreground">{stat.label}</div>
              </div>
            </div>
          ))}
        </div>

        {/* Overall confidence */}
        <div className="space-y-2">
          <div className="flex items-center justify-between text-sm">
            <span className="text-muted-foreground">Overall confidence</span>
            <span className="font-medium">
              {claims.length > 0
                ? Math.round(
                    (claims.reduce((sum, c) => sum + c.confidence, 0) / claims.length) * 100
                  ) || 0
                : 0}%
            </span>
          </div>
          <Progress
            value={claims.length > 0
              ? (claims.reduce((sum, c) => sum + c.confidence, 0) / claims.length) * 100
              : 0}
            className="h-2"
          />
        </div>

        {/* Claims list */}
        <div className="space-y-3">
          <h4 className="text-sm font-medium">Claims</h4>
          {loading ? (
            <div className="space-y-3">
              {Array.from({ length: 3 }).map((_, i) => (
                <Skeleton key={i} className="h-16 w-full rounded-lg" />
              ))}
            </div>
          ) : claims.length === 0 ? (
            <div className="py-6 text-center text-sm text-muted-foreground">
              No claims identified yet
            </div>
          ) : (
            claims.map((claim) => {
              const config = statusConfig[claim.status] || statusConfig.unsupported;
              const Icon = config.icon;
              const isExpanded = expandedClaim === claim.id;

              return (
                <div
                  key={claim.id}
                  className="rounded-lg border bg-card p-3"
                  style={{
                    borderColor: claim.status === "verified" ? "#10b981" :
                                 claim.status === "partially_supported" ? "#f59e0b" :
                                 claim.status === "contradicted" ? "#ef4444" :
                                 claim.status === "unsupported" ? "#6b7280" : undefined,
                    borderWidth: "1px",
                  }}
                >
                  <div
                    className="flex items-start gap-3 cursor-pointer"
                    onClick={() => setExpandedClaim(isExpanded ? null : claim.id)}
                  >
                    <Icon className={cn("h-5 w-5 mt-0.5 flex-shrink-0", config.color)} />
                    <div className="min-w-0 flex-1">
                      <p className="text-sm font-medium">{claim.text}</p>
                      <div className="flex items-center gap-2 mt-1">
                        <Badge variant="outline" className="text-xs">
                          {formatStatus(claim.status)}
                        </Badge>
                        <span className="text-xs text-muted-foreground">
                          Confidence: {Math.round(claim.confidence * 100)}%
                        </span>
                      </div>
                    </div>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8 flex-shrink-0"
                      onClick={(e) => {
                        e.stopPropagation();
                        setExpandedClaim(isExpanded ? null : claim.id);
                      }}
                    >
                      <Search className="h-4 w-4" />
                    </Button>
                  </div>

                  {isExpanded && (
                    <div className="mt-3 space-y-3 pl-8 border-t pt-3">
                      <div className="space-y-1">
                        <p className="text-xs font-medium text-muted-foreground">Evidence:</p>
                        <p className="text-sm">{claim.evidence}</p>
                      </div>
                      <div className="space-y-1">
                        <p className="text-xs font-medium text-muted-foreground">Sources:</p>
                        <div className="flex flex-wrap gap-1">
                          {claim.sources.map((source) => (
                            <Badge key={source} variant="secondary" className="text-xs">
                              {source}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>
      </CardContent>
    </Card>
  );
}

interface Claim {
  id: string;
  text: string;
  status: "verified" | "partially_supported" | "supported" | "contradicted" | "unsupported";
  confidence: number;
  sources: string[];
  evidence: string;
}

