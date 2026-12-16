import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Home, FileQuestion, ArrowLeft } from "lucide-react";

export default function NotFound() {
  return (
    <div className="flex min-h-[calc(100vh-64px)] flex-col items-center justify-center gap-6 px-4 py-16 text-center">
      <div className="flex h-20 w-20 items-center justify-center rounded-full bg-muted/50">
        <FileQuestion className="h-10 w-10 text-muted-foreground" />
      </div>

      <div className="max-w-md">
        <h1 className="text-4xl font-bold tracking-tight">Page not found</h1>
        <p className="mt-2 text-lg text-muted-foreground">
          The page you're looking for doesn't exist or has been moved.
        </p>
        <p className="mt-1 text-sm text-muted-foreground">
          Error code: <span className="font-mono text-foreground">404</span>
        </p>
      </div>

      <div className="flex flex-wrap gap-3">
        <Button asChild>
          <Link href="/" className="flex items-center gap-2">
            <Home className="h-4 w-4" />
            Go Home
          </Link>
        </Button>

        <Button
          asChild
          variant="outline"
          className="flex items-center gap-2"
        >
          <Link
            href="/research"
            className="flex items-center gap-2"
          >
            <FileQuestion className="h-4 w-4" />
            New Research
          </Link>
        </Button>
      </div>
    </div>
  );
}
