"use client";

import * as React from "react";
import {
  AlertTriangle,
  RefreshCw,
  Home,
  FileQuestion,
} from "lucide-react";
import Link from "next/link";
import { Button } from "@/components/ui/button";

function ErrorFallback({
  error,
  resetErrorBoundary,
}: {
  error: Error;
  resetErrorBoundary: () => void;
}) {
  React.useEffect(() => {
    console.error("Error boundary caught:", error);
  }, [error]);

  return (
    <div className="flex min-h-[calc(100vh-64px)] flex-col items-center gap-6 px-4 py-16 text-center">
      <div className="flex h-20 w-20 items-center justify-center rounded-full bg-destructive/10">
        <AlertTriangle className="h-10 w-10 text-destructive" />
      </div>

      <div className="max-w-md">
        <h1 className="text-4xl font-bold tracking-tight">Something went wrong</h1>
        <p className="mt-2 text-lg text-muted-foreground">
          An unexpected error occurred. Please try again later.
        </p>
        <details className="mt-4 text-left">
          <summary className="cursor-pointer text-sm text-muted-foreground">
            View error details (for debugging)
          </summary>
          <pre className="mt-2 overflow-x-auto rounded-lg bg-muted p-4 text-xs">
            {error.message}
          </pre>
        </details>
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
          <Link href="/research">
            <FileQuestion className="h-4 w-4" />
            New Research
          </Link>
        </Button>

        <Button
          variant="outline"
          onClick={() => resetErrorBoundary()}
          className="flex items-center gap-2"
        >
          <RefreshCw className="h-4 w-4" />
          Try Again
        </Button>
      </div>
    </div>
  );
}

export default function Error({
  children,
}: {
  children: React.ReactNode;
}) {
  // Error boundary is a no-op when react-error-boundary is not installed.
  return (
    <div>{children}</div>
  );
}
