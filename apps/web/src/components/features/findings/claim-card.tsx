import { cn } from "@/lib/utils/cn";
import { CheckCircle, AlertCircle, Clock, FileText } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

type ClaimStatus =
  | "verified"
  | "partially_supported"
  | "contradicted"
  | "unsupported"
  | "not_addressed";

interface ClaimCardProps {
  claim: {
    id: string;
    text: string;
    status: ClaimStatus;
    confidence: number;
    sources: string[];
    evidence?: string;
  };
  expanded?: boolean;
  onToggle?: () => void;
  className?: string;
}

const statusConfig: Record<ClaimStatus, { label: string; icon: React.ComponentType<{ className?: string }>; color: string }> = {
  verified: {
    label: "Verified",
    icon: CheckCircle,
    color: "text-emerald-600 bg-emerald-50 border-emerald-200",
  },
  partially_supported: {
    label: "Partially Supported",
    icon: AlertCircle,
    color: "text-amber-600 bg-amber-50 border-amber-200",
  },
  contradicted: {
    label: "Contradicted",
    icon: AlertCircle,
    color: "text-red-600 bg-red-50 border-red-200",
  },
  unsupported: {
    label: "Unsupported",
    icon: Clock,
    color: "text-gray-600 bg-gray-100 border-gray-200",
  },
  not_addressed: {
    label: "Not Addressed",
    icon: FileText,
    color: "text-gray-600 bg-gray-100 border-gray-200",
  },
};

export function ClaimCard({ claim, expanded = false, onToggle, className }: ClaimCardProps) {
  const config = statusConfig[claim.status] || statusConfig.unsupported;
  const Icon = config.icon;

  return (
    <div className={cn("rounded-lg border bg-card p-4", className)}>
      <div className="flex items-start gap-3">
        <Icon className={cn("h-5 w-5 mt-0.5 flex-shrink-0", config.color.split(" ")[0])} />
        <div className="min-w-0 flex-1">
          <p className="text-sm font-medium leading-relaxed">{claim.text}</p>

          <div className="flex items-center gap-2 mt-2 flex-wrap">
            <Badge
              variant="outline"
              className={cn("text-xs", config.color)}
            >
              {config.label}
            </Badge>

            <span className="text-xs text-muted-foreground">
              Confidence: {Math.round(claim.confidence * 100)}%
            </span>

            {claim.sources.length > 0 && (
              <span className="text-xs text-muted-foreground">
                {claim.sources.length} source{claim.sources.length !== 1 ? "s" : ""}
              </span>
            )}
          </div>

          {claim.evidence && expanded && (
            <div className="mt-3 pt-3 border-t border-border">
              <p className="text-xs font-medium text-muted-foreground mb-1">Evidence:</p>
              <p className="text-sm text-muted-foreground">{claim.evidence}</p>
            </div>
          )}

          {claim.sources.length > 0 && expanded && (
            <div className="mt-2 flex flex-wrap gap-1">
              {claim.sources.map((source) => (
                <Badge key={source} variant="secondary" className="text-xs">
                  {source}
                </Badge>
              ))}
            </div>
          )}
        </div>

        <Button
          variant="ghost"
          size="icon"
          className="h-8 w-8 flex-shrink-0"
          onClick={onToggle}
        >
          {expanded ? (
            <div className="h-4 w-4">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                className="h-full w-full"
              >
                <path d="m18 15-6-6-6 6" />
              </svg>
            </div>
          ) : (
            <FileText className="h-4 w-4" />
          )}
        </Button>
      </div>
    </div>
  );
}
