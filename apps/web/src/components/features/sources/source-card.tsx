import { cn } from "@/lib/utils/cn";
import { ExternalLink, Clock, CheckCircle, XCircle, Circle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

type SourceStatus = "pending" | "verified" | "rejected";

interface SourceCardProps {
  source: {
    id: string;
    title: string | null;
    url: string;
    source_type: string;
    status: SourceStatus;
    relevance_score: number | null;
    published_date: string | null;
    author: string | null;
  };
  className?: string;
}

export function SourceCard({ source, className }: SourceCardProps) {
  return (
    <div className={cn("rounded-lg border bg-card p-4", className)}>
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 mb-1">
            <SourceStatusBadge status={source.status} />
            <Badge variant="secondary" className="text-xs">
              {source.source_type}
            </Badge>
          </div>
          <a
            href={source.url}
            target="_blank"
            rel="noopener noreferrer"
            className="font-medium text-primary hover:underline truncate"
            onClick={(e) => e.stopPropagation()}
          >
            {source.title ?? "Untitled Source"}
          </a>
          {source.relevance_score != null && (
            <div className="flex items-center gap-2 mt-1 text-sm text-muted-foreground">
              <span>Relevance:</span>
              <div className="flex-1 max-w-[120px] h-1.5 rounded-full bg-muted">
                <div
                  className="h-1.5 rounded-full bg-primary"
                  style={{ width: `${source.relevance_score * 100}%` }}
                />
              </div>
              <span className="font-mono text-xs">
                {Math.round(source.relevance_score * 100)}%
              </span>
            </div>
          )}
        </div>
        <div className="flex items-center gap-1 opacity-60">
          <ExternalLink className="h-4 w-4" />
          <span className="text-xs text-muted-foreground">open</span>
        </div>
      </div>
      <div className="mt-3 flex items-center gap-4 text-xs text-muted-foreground">
        {source.published_date && (
          <div className="flex items-center gap-1">
            <Clock className="h-3.5 w-3.5" />
            <span>{new Date(source.published_date).toLocaleDateString()}</span>
          </div>
        )}
        {source.author && (
          <div className="flex items-center gap-1">
            <span>By:</span>
            <span>{source.author}</span>
          </div>
        )}
      </div>
    </div>
  );
}

export function SourceStatusBadge({ status }: { status: SourceStatus }) {
  return (
    <Badge
      variant="outline"
      className={cn(
        "text-xs font-medium",
        status === "verified"
          ? "border-emerald-500 text-emerald-700 bg-emerald-50"
          : status === "rejected"
          ? "border-red-500 text-red-700 bg-red-50"
          : "border-gray-500 text-gray-600 bg-gray-100"
      )}
    >
      {status === "verified" && (
        <CheckCircle className="h-3 w-3 mr-1" />
      )}
      {status === "rejected" && (
        <XCircle className="h-3 w-3 mr-1" />
      )}
      {status === "pending" && (
        <Circle className="h-3 w-3 mr-1" />
      )}
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </Badge>
  );
}
