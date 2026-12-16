import { cn } from "@/lib/utils/cn";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { formatRelativeTime, formatStatus } from "@/lib/utils/formatting";
import { Clock, CheckCircle, AlertCircle, Loader2 } from "lucide-react";

interface RunProgressProps {
  run: {
    id: string;
    status: string;
    progress: number;
    current_stage: string;
    started_at: string;
    completed_at: string | null;
    error?: string | null;
  } | null;
  className?: string;
}

export function RunProgress({ run, className }: RunProgressProps) {
  if (!run) {
    return (
      <div className={cn("space-y-4", className)}>
        <div className="h-2 w-full animate-pulse rounded-full bg-muted" />
        <div className="h-4 w-3/4 animate-pulse rounded-md bg-muted" />
      </div>
    );
  }

  const isActive = ["planning", "searching", "extracting", "analyzing", "verifying", "reporting"].includes(run.status);
  const isCompleted = run.status === "completed";
  const isFailed = run.status === "failed";
  const isCancelled = run.status === "cancelled";

  return (
    <div className={cn("space-y-4", className)}>
      <div className="flex items-center gap-3">
        {isCompleted ? (
          <CheckCircle className="h-5 w-5 text-emerald-500" />
        ) : isFailed ? (
          <AlertCircle className="h-5 w-5 text-red-500" />
        ) : isCancelled ? (
          <AlertCircle className="h-5 w-5 text-gray-500" />
        ) : (
          <Loader2 className="h-5 w-5 text-primary animate-spin" />
        )}
        <div className="min-w-0">
          <Badge variant={isCompleted ? "default" : "secondary"} className="capitalize">
            {formatStatus(run.status)}
          </Badge>
          <p className="text-sm text-muted-foreground mt-1 truncate">{run.current_stage}</p>
        </div>
      </div>

      <Progress value={run.progress} className="h-2" />

      <div className="flex items-center justify-between text-sm">
        <span className="text-muted-foreground">{Math.round(run.progress)}% complete</span>
        {run.started_at && (
          <span className="text-muted-foreground flex items-center gap-1">
            <Clock className="h-3.5 w-3.5" />
            {formatRelativeTime(run.started_at)}
          </span>
        )}
      </div>

      {run.completed_at && (
        <div className="flex items-center justify-between text-sm text-muted-foreground">
          <span className="flex items-center gap-1">
            <CheckCircle className="h-3.5 w-3.5" />
            Completed
          </span>
          <span>{formatRelativeTime(run.completed_at)}</span>
        </div>
      )}

      {run.error && (
        <div className="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 inline mr-2" />
          {run.error}
        </div>
      )}
    </div>
  );
}
