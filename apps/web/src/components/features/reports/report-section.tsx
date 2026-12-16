import { cn } from "@/lib/utils/cn";
import Link from "next/link";
const NextLink = Link;

interface ReportSectionProps {
  section: {
    id: string;
    title: string;
    content: string;
    level: 1 | 2 | 3;
    citations?: Array<{
      source_id: string;
      passage_id: string;
      claim_id?: string;
    }>;
  };
  showCitations?: boolean;
  className?: string;
}

export function ReportSection({ section, showCitations, className }: ReportSectionProps) {
  const Tag = section.level === 1 ? "h1" : section.level === 2 ? "h2" : "h3";

  return (
    <section className={cn("mb-6 last:mb-0", className)}>
      <Tag
        className={cn(
          "scroll-m-20 font-semibold",
          section.level === 1 && "text-2xl",
          section.level === 2 && "text-xl",
          section.level === 3 && "text-lg"
        )}
      >
        {section.title}
      </Tag>

      <p className="mt-2 text-base leading-relaxed">
        {section.content}
      </p>

      {showCitations && section.citations && section.citations.length > 0 && (
        <div className="mt-3 flex flex-wrap gap-1">
          {section.citations.map((citation) => (
            <NextLink
              key={citation.source_id}
              href={`/research/sources/${citation.source_id}`}
              className="inline-flex items-center rounded-md border border-border bg-muted/50 px-2 py-1 text-xs text-muted-foreground hover:text-primary hover:bg-muted transition-colors"
            >
              Source {citation.source_id.slice(0, 8)}
            </NextLink>
          ))}
        </div>
      )}
    </section>
  );
}
