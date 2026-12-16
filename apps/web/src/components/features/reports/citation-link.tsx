import { cn } from "@/lib/utils/cn";
import { ExternalLink, BookOpen } from "lucide-react";
import Link from "next/link";

interface CitationLinkProps {
  sourceId: string;
  passageId: string;
  claimId?: string;
  label?: string;
  className?: string;
  onClick?: () => void;
}
export function CitationLink({
  sourceId,
  passageId,
  claimId,
  label,
  className,
  onClick,
}: CitationLinkProps) {
  const displayLabel = label ?? `Source ${sourceId.slice(0, 8)}`;

  return (
    <Link
      href={`/research/sources/${sourceId}`}
      className={cn(
        "inline-flex items-center gap-1 rounded-md border border-border bg-muted/50 px-2 py-0.5 text-xs text-muted-foreground hover:text-primary hover:bg-muted transition-colors",
        className
      )}
      onClick={(e: React.MouseEvent<HTMLAnchorElement>) => {
        e.stopPropagation();
        onClick?.();
      }}
    >
      <BookOpen className="h-3 w-3" />
      <span className="font-medium">{displayLabel}</span>
      <ExternalLink className="h-3 w-3 opacity-70" />
    </Link>
  );
}
