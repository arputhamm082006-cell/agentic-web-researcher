"use client";

import { useState } from "react";
import { Button, Input, Label, Textarea, Card, CardHeader, CardTitle, CardDescription, CardContent, Separator, Progress } from "@/components/ui";
import { formatRelativeTime } from "@/lib/utils/formatting";
import { useRouter } from "next/navigation";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { Loader2, Search, FileText } from "lucide-react";

const researchSchema = z.object({
  query: z
    .string()
    .min(10, "Please enter at least 10 characters")
    .max(1000, "Query is too long"),
  scope: z.enum(["general", "deep", "quick"]).default("general"),
});

type ResearchFormData = z.infer<typeof researchSchema>;

export function RunActions() {
  const router = useRouter();

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const form = useForm<ResearchFormData>({
    resolver: zodResolver(researchSchema),
    defaultValues: {
      query: "",
      scope: "general",
    },
  });

  const onSubmit = async (data: ResearchFormData) => {
    setIsSubmitting(true);
    setError(null);

    try {
      // TODO: integrate with real API
      await new Promise((resolve) => setTimeout(resolve, 500));
      router.push(`/research/mock-${Date.now()}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start research");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-2">
          <Search className="h-5 w-5 text-primary" />
          Start New Research
        </CardTitle>
        <CardDescription>
          Ask a question and let our AI agents search, analyze, and generate a comprehensive report.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="query" className="text-sm font-medium">
              Research question
            </Label>
            <Textarea
              id="query"
              placeholder="What are the main impacts of climate change on coastal cities?"
              className="min-h-[100px] resize-y"
              {...form.register("query")}
            />
            {form.formState.errors.query && (
              <p className="text-sm text-red-500">{form.formState.errors.query.message}</p>
            )}
          </div>

          <div className="space-y-2">
            <Label htmlFor="scope" className="text-sm font-medium">
              Research scope
            </Label>
            <select
              id="scope"
              className="flex h-10 w-full rounded-md border border-input bg-popover px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2"
              {...form.register("scope")}
            >
              <option value="general">General overview</option>
              <option value="deep">Deep research (more sources)</option>
              <option value="quick">Quick search (fewer sources)</option>
            </select>
          </div>

          <div className="flex items-center gap-3">
            <Button
              type="submit"
              disabled={isSubmitting || form.formState.isSubmitting}
              className="gap-2"
            >
              {isSubmitting || form.formState.isSubmitting ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Starting research...
                </>
              ) : (
                <>
                  <Search className="h-4 w-4" />
                  Start Research
                </>
              )}
            </Button>

            {error && (
              <span className="text-sm text-red-500">{error}</span>
            )}
          </div>
        </form>

        <Separator className="my-4" />

        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <Search className="h-4 w-4" />
          <span>
            Recent research: 0 studies completed
          </span>
        </div>

        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span>Overall Progress</span>
            <span className="font-medium">0%</span>
          </div>
          <Progress value={0} className="h-2" />
        </div>
      </CardContent>
    </Card>
  );
}

