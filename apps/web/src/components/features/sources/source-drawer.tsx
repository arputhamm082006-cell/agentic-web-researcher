import { cn } from "@/lib/utils/cn";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogClose,
} from "@/components/ui/dialog";
import { SourceCard, SourceStatusBadge } from "./source-card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import { ExternalLink, Clock, User, FileText, Filter, MessageSquare } from "lucide-react";

interface SourceDrawerProps {
  source: {
    id: string;
    title: string | null;
    url: string;
    source_type: string;
    status: "pending" | "verified" | "rejected";
    relevance_score: number | null;
    published_date: string | null;
    author: string | null;
    excerpt: string | null;
    content: string | null;
    passages: Array<{
      id: string;
      text: string;
      offset: number | null;
      length: number | null;
    }>;
  } | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function SourceDrawer({ source, open, onOpenChange }: SourceDrawerProps) {
  if (!source) {
    return null;
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl max-h-[80vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <ExternalLink className="h-5 w-5 text-muted-foreground" />
            {source.title ?? "Untitled Source"}
          </DialogTitle>
          <DialogClose className="absolute right-4 top-4">
            <span className="sr-only">Close</span>
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="20"
              height="20"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="text-muted-foreground"
            >
              <path d="M18 6 6 18" />
              <path d="6 6l12 12" />
            </svg>
          </DialogClose>
        </DialogHeader>

        <div className="space-y-4">
          <div className="flex items-center gap-2">
            <SourceStatusBadge status={source.status} />
            <Badge variant="secondary">{source.source_type}</Badge>
          </div>

          <a
            href={source.url}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-2 text-sm text-primary hover:underline font-medium"
            onClick={(e) => e.stopPropagation()}
          >
            <ExternalLink className="h-4 w-4" />
            {source.url}
          </a>

          <Separator />

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Clock className="h-4 w-4" />
                <span>
                  {source.published_date
                    ? new Date(source.published_date).toLocaleDateString()
                    : "Date not available"}
                </span>
              </div>
              {source.author && (
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <User className="h-4 w-4" />
                  <span>{source.author}</span>
                </div>
              )}
            </div>
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <FileText className="h-4 w-4" />
                <span>Relevance score:</span>
                {source.relevance_score != null && (
                  <span className="font-mono font-medium">
                    {Math.round(source.relevance_score * 100)}%
                  </span>
                )}
              </div>
            </div>
          </div>

          <Separator />

          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <Filter className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm font-medium">Excerpt</span>
            </div>
            <ScrollArea className="h-24 w-full rounded-md border bg-card p-3">
              <p className="text-sm text-muted-foreground whitespace-pre-wrap">
                {source.excerpt ?? "No excerpt available"}
              </p>
            </ScrollArea>
          </div>

          {source.content && (
            <>
              <Separator />
              <div className="space-y-3">
                <div className="flex items-center gap-2">
                  <MessageSquare className="h-4 w-4 text-muted-foreground" />
                  <span className="text-sm font-medium">Extracted Passages</span>
                </div>
                <ScrollArea className="h-40 w-full rounded-md border bg-card p-3">
                  <p className="text-sm text-muted-foreground whitespace-pre-wrap">
                    {source.content}
                  </p>
                </ScrollArea>
              </div>
            </>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}
