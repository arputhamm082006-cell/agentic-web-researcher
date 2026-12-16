import {
  CheckCircle,
  Clock,
  AlertCircle,
  XCircle,
  Loader2,
} from "lucide-react";
import { cn } from "@/lib/utils/cn";

type RunStatus =
  | "queued"
  | "planning"
  | "searching"
  | "extracting"
  | "analyzing"
  | "verifying"
  | "reporting"
  | "completed"
  | "failed"
  | "cancelled";

const statusConfig: Record<RunStatus, { icon: React.ComponentType<{ className?: string }>; color: string; label: string }> = {
  queued: { icon: Clock, color: "bg-muted text-muted-foreground", label: "Queued" },
  planning: { icon: Loader2, color: "bg-blue-500/10 text-blue-600", label: "Planning" },
  searching: { icon: Loader2, color: "bg-blue-500/10 text-blue-600", label: "Searching" },
  extracting: { icon: Loader2, color: "bg-amber-500/10 text-amber-600", label: "Extracting" },
  analyzing: { icon: Loader2, color: "bg-purple-500/10 text-purple-600", label: "Analyzing" },
  verifying: { icon: Loader2, color: "bg-emerald-500/10 text-emerald-600", label: "Verifying" },
  reporting: { icon: Loader2, color: "bg-cyan-500/10 text-cyan-600", label: "Reporting" },
  completed: { icon: CheckCircle, color: "bg-emerald-500/10 text-emerald-600", label: "Completed" },
  failed: { icon: AlertCircle, color: "bg-red-500/10 text-red-600", label: "Failed" },
  cancelled: { icon: XCircle, color: "bg-gray-500/10 text-gray-600", label: "Cancelled" },
};

export function RunStatusBadge({ status }: { status: RunStatus }) {
  const config = statusConfig[status];
  const Icon = config.icon;

  return (
    <div className={cn("flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium", config.color)}>
      <Icon className="h-3.5 w-3.5" />
      {config.label}
    </div>
  );
}

export function getStatusColor(status: RunStatus): string {
  return statusConfig[status].color;
}
