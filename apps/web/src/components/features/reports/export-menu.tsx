import { cn } from "@/lib/utils/cn";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Download, FileText, File, FileCode, Printer } from "lucide-react";

interface ExportMenuProps {
  reportId: string;
  reportTitle: string;
  className?: string;
}

export function ExportMenu({ reportId, reportTitle, className }: ExportMenuProps) {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="outline" size="sm" className={cn("gap-1.5", className)}>
          <Download className="h-4 w-4" />
          Export
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-56">
        <DropdownMenuItem
          className="gap-2"
          onClick={() => downloadReport(reportId, "markdown")}
        >
          <FileText className="h-4 w-4" />
          Export as Markdown
        </DropdownMenuItem>
        <DropdownMenuItem
          className="gap-2"
          onClick={() => downloadReport(reportId, "html")}
        >
          <File className="h-4 w-4" />
          Export as HTML
        </DropdownMenuItem>
        <DropdownMenuItem
          className="gap-2"
          onClick={() => downloadReport(reportId, "pdf")}
        >
          <FileCode className="h-4 w-4" />
          Export as PDF
        </DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem className="gap-2 text-muted-foreground">
          <Printer className="h-4 w-4" />
          Print
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

async function downloadReport(reportId: string, format: "markdown" | "html" | "pdf") {
  const response = await fetch(`/api/v1/research/${reportId}/export?format=${format}`);
  if (!response.ok) {
    console.error(`Failed to download ${format} report: ${response.statusText}`);
    return;
  }
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${reportId}-report.${format === "markdown" ? "md" : format === "html" ? "html" : "pdf"}`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}
