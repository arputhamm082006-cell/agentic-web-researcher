import { cn } from "@/lib/utils/cn";
import { AlertTriangle, CheckCircle, FileText } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";

interface ContradictionPanelProps {
  contradictions: Array<{
    id: string;
    topic: string;
    description: string;
    side_a: {
      claim: string;
      sources: string[];
    };
    side_b: {
      claim: string;
      sources: string[];
    };
    status: "disputed" | "resolved";
    resolution?: string;
  }>;
  className?: string;
}

export function ContradictionPanel({ contradictions, className }: ContradictionPanelProps) {
  if (contradictions.length === 0) {
    return (
      <Card className={cn("border-dashed", className)}>
        <CardHeader>
          <CardTitle className="text-base flex items-center gap-2">
            <CheckCircle className="h-5 w-5 text-emerald-500" />
            No Contradictions
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            All claims are consistent with each other.
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className={cn("border-red-200", className)}>
      <CardHeader>
        <CardTitle className="text-base flex items-center gap-2">
          <AlertTriangle className="h-5 w-5 text-red-500" />
          Contradictions
          <Badge variant="outline" className="ml-2 border-red-300 text-red-700">
            {contradictions.length}
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {contradictions.map((contradiction) => (
          <div
            key={contradiction.id}
            className="rounded-lg border bg-card p-4"
            style={{
              borderColor: contradiction.status === "resolved" ? "#f59e0b" : "#ef4444",
              borderWidth: "1px",
            }}
          >
            <div className="flex items-start justify-between gap-3 mb-3">
              <div>
                <h4 className="text-sm font-medium">{contradiction.topic}</h4>
                <p className="text-xs text-muted-foreground mt-0.5">
                  {contradiction.description}
                </p>
              </div>
              <Badge
                variant="outline"
                className={cn(
                  "text-xs",
                  contradiction.status === "resolved"
                    ? "border-amber-300 text-amber-700 bg-amber-50"
                    : "border-red-300 text-red-700 bg-red-50"
                )}
              >
                {contradiction.status === "resolved" ? "Resolved" : "Disputed"}
              </Badge>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-xs text-muted-foreground">
                  <FileText className="h-3.5 w-3.5" />
                  <span>Position A</span>
                </div>
                <p className="text-sm">{contradiction.side_a.claim}</p>
                <div className="flex flex-wrap gap-1 mt-1">
                  {contradiction.side_a.sources.map((source) => (
                    <Badge key={source} variant="secondary" className="text-xs">
                      {source}
                    </Badge>
                  ))}
                </div>
              </div>
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-xs text-muted-foreground">
                  <FileText className="h-3.5 w-3.5" />
                  <span>Position B</span>
                </div>
                <p className="text-sm">{contradiction.side_b.claim}</p>
                <div className="flex flex-wrap gap-1 mt-1">
                  {contradiction.side_b.sources.map((source) => (
                    <Badge key={source} variant="secondary" className="text-xs">
                      {source}
                    </Badge>
                  ))}
                </div>
              </div>
            </div>

            {contradiction.status === "resolved" && contradiction.resolution && (
              <div className="mt-3 pt-3 border-t border-border">
                <div className="flex items-center gap-2 text-xs text-muted-foreground">
                  <CheckCircle className="h-3.5 w-3.5 text-amber-500" />
                  <span>Resolution:</span>
                </div>
                <p className="text-sm mt-1">{contradiction.resolution}</p>
              </div>
            )}
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
