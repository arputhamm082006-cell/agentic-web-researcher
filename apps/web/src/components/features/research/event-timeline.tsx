import { formatRelativeTime } from "@/lib/utils/formatting";
import { cn } from "@/lib/utils/cn";
import {
  Search,
  FileText,
  Archive,
  CheckCircle,
  AlertCircle,
  Loader2,
  Clock,
} from "lucide-react";

type EventKind =
  | "search"
  | "extract"
  | "analysis"
  | "verification"
  | "complete"
  | "error"
  | "progress";

interface TimelineEvent {
  id: string;
  kind: EventKind;
  message: string;
  time: string;
  meta?: Record<string, unknown>;
}

const iconMap: Record<EventKind, React.ComponentType<{ className?: string }>> = {
  search: Search,
  extract: Archive,
  analysis: FileText,
  verification: CheckCircle,
  complete: CheckCircle,
  error: AlertCircle,
  progress: Loader2,
};

const colorMap: Record<EventKind, string> = {
  search: "text-blue-600 bg-blue-50",
  extract: "text-amber-600 bg-amber-50",
  analysis: "text-purple-600 bg-purple-50",
  verification: "text-emerald-600 bg-emerald-50",
  complete: "text-emerald-600 bg-emerald-50",
  error: "text-red-600 bg-red-50",
  progress: "text-gray-500 bg-gray-100",
};

export function EventTimeline({ events }: { events: TimelineEvent[] }) {
  if (events.length === 0) {
    return (
      <div className="py-8 text-center text-sm text-muted-foreground">
        No events yet
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {events.map((event, index) => {
        const Icon = iconMap[event.kind] ?? Clock;
        const colors = colorMap[event.kind] ?? "text-gray-500 bg-gray-100";

        return (
          <div
            key={event.id}
            className={cn(
              "flex gap-3",
              index < events.length - 1 && "pb-3 border-b border-border/50"
            )}
          >
            <div className={cn("flex h-8 w-8 shrink-0 items-center justify-center rounded-full", colors)}>
              <Icon className="h-4 w-4" />
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium">{event.message}</p>
              <p className="text-xs text-muted-foreground mt-0.5">
                <Clock className="h-3 w-3 inline mr-1" />
                {formatRelativeTime(event.time)}
              </p>
            </div>
          </div>
        );
      })}
    </div>
  );
}
