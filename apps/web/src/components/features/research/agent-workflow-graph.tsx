import { cn } from "@/lib/utils/cn";
import { CheckCircle, Loader2, AlertCircle, XCircle } from "lucide-react";

type StageStatus = "idle" | "running" | "completed" | "failed" | "cancelled";

interface WorkflowNode {
  id: string;
  label: string;
  status: StageStatus;
}

interface AgentWorkflowGraphProps {
  nodes: WorkflowNode[];
  className?: string;
}

export function AgentWorkflowGraph({ nodes, className }: AgentWorkflowGraphProps) {
  return (
    <div className={cn("flex flex-col gap-3", className)}>
      {nodes.map((node, index) => (
        <div key={node.id} className="flex items-center gap-3">
          <div
            className={cn(
              "flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 transition-colors",
              node.status === "completed"
                ? "border-emerald-500 bg-emerald-50 text-emerald-600"
                : node.status === "running"
                ? "border-primary bg-primary/10 text-primary"
                : node.status === "failed"
                ? "border-red-500 bg-red-50 text-red-600"
                : node.status === "cancelled"
                ? "border-gray-400 bg-gray-100 text-gray-500"
                : "border-border bg-muted text-muted-foreground"
            )}
          >
            {node.status === "completed" ? (
              <CheckCircle className="h-4 w-4" />
            ) : node.status === "running" ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : node.status === "failed" ? (
              <AlertCircle className="h-4 w-4" />
            ) : node.status === "cancelled" ? (
              <XCircle className="h-4 w-4" />
            ) : (
              <span className="text-xs font-medium">{index + 1}</span>
            )}
          </div>
          <span
            className={cn(
              "text-sm font-medium",
              node.status === "completed"
                ? "text-emerald-700"
                : node.status === "running"
                ? "text-primary"
                : node.status === "failed"
                ? "text-red-600"
                : node.status === "cancelled"
                ? "text-gray-500"
                : "text-muted-foreground"
            )}
          >
            {node.label}
          </span>
          {index < nodes.length - 1 && (
            <div
              className={cn(
                "flex-1 h-0.5 rounded-full bg-border mt-2.5",
                node.status === "completed" ? "bg-emerald-400" : ""
              )}
            />
          )}
        </div>
      ))}
    </div>
  );
}

export function getWorkflowStatus(stage: string): StageStatus {
  if (["planning", "searching", "extracting", "analyzing", "verifying", "reporting"].includes(stage)) {
    return "running";
  }
  if (stage === "completed") {
    return "completed";
  }
  if (stage === "failed") {
    return "failed";
  }
  if (stage === "cancelled") {
    return "cancelled";
  }
  return "idle";
}
