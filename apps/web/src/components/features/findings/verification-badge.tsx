import { cn } from "@/lib/utils/cn";
import { CheckCircle, AlertCircle, Clock, XCircle, FileText } from "lucide-react";
import { Badge } from "@/components/ui/badge";

type VerificationStatus =
  | "verified"
  | "partially_verified"
  | "disputed"
  | "unsupported"
  | "pending";

interface VerificationBadgeProps {
  status: VerificationStatus;
  className?: string;
}

const statusConfig: Record<VerificationStatus, { icon: React.ComponentType<{ className?: string }>; label: string; color: string }> = {
  verified: {
    icon: CheckCircle,
    label: "Verified",
    color: "text-emerald-700 bg-emerald-50 border-emerald-200",
  },
  partially_verified: {
    icon: AlertCircle,
    label: "Partially Verified",
    color: "text-amber-700 bg-amber-50 border-amber-200",
  },
  disputed: {
    icon: AlertCircle,
    label: "Disputed",
    color: "text-red-700 bg-red-50 border-red-200",
  },
  unsupported: {
    icon: Clock,
    label: "Unsupported",
    color: "text-gray-700 bg-gray-100 border-gray-200",
  },
  pending: {
    icon: Clock,
    label: "Pending",
    color: "text-gray-500 bg-gray-50 border-gray-200",
  },
};

export function VerificationBadge({ status, className }: VerificationBadgeProps) {
  const config = statusConfig[status] || statusConfig.pending;
  const Icon = config.icon;

  return (
    <Badge
      variant="outline"
      className={cn("text-xs font-medium", config.color, className)}
    >
      <Icon className="h-3 w-3 mr-1" />
      {config.label}
    </Badge>
  );
}

export function getVerificationStatusIcon(status: VerificationStatus): string {
  const config = statusConfig[status];
  if (!config) return "";
  const Icon = config.icon;
  return Icon.name;
}
