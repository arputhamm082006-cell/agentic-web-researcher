"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Search, Loader2, AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { useResearchHistory } from "@/lib/hooks/use-research-history";

const researchSchema = z.object({
  query: z.string().min(10, "Query must be at least 10 characters").max(1000, "Too long"),
  title: z.string().min(1).max(200).optional(),
  description: z.string().max(2000).optional(),
  scope: z.enum(["general", "technical", "academic", "news"]).default("general"),
  maxSources: z.coerce.number().min(5).max(100).default(30),
});

type ResearchFormData = z.infer<typeof researchSchema>;

export function ResearchQueryComposer() {
  const router = useRouter();
  const history = useResearchHistory();

  const [isSubmitting, setIsSubmitting] = React.useState(false);
  const [submitError, setSubmitError] = React.useState<string | null>(null);

  const form = useForm<ResearchFormData>({
    resolver: zodResolver(researchSchema),
    defaultValues: {
      query: "",
      title: "",
      description: "",
      scope: "general",
      maxSources: 30,
    },
    mode: "onChange",
  });

  const onSubmit = async (data: ResearchFormData) => {
    setIsSubmitting(true);
    setSubmitError(null);

    try {
      // TODO: integrate with real API
      router.push(`/research/mock-${Date.now()}`);
    } catch (error) {
      setSubmitError(error instanceof Error ? error.message : "Failed to start research");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <Card className="w-full border bg-card shadow-sm">
      <CardHeader className="pb-4">
        <CardTitle className="text-lg flex items-center gap-2">
          <Search className="h-5 w-5 text-primary" />
          Start New Research
        </CardTitle>
        <CardDescription>
          Ask a question and let our AI agents search, analyze, and generate a comprehensive report.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {submitError && (
          <div className="flex items-start gap-2 rounded-lg border border-destructive/30 bg-destructive/10 p-3 text-sm text-destructive">
            <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0" />
            <span className="flex-1">{submitError}</span>
          </div>
        )}

        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-5">

          <div className="space-y-2">
            <Label htmlFor="query" className="text-sm font-medium">
              Research question <span className="text-destructive">*</span>
            </Label>
            <Textarea
              id="query"
              placeholder="What are the main impacts of climate change on coastal cities, and what are the most effective adaptation strategies?"
              className="min-h-[120px] resize-y font-normal"
              {...form.register("query")}
            />
            {form.formState.errors.query && (
              <p className="text-sm text-destructive">{form.formState.errors.query.message}</p>
            )}
          </div>

          <div className="grid gap-5 md:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="title" className="text-sm font-medium">
                Title <span className="text-muted">(optional)</span>
              </Label>
              <Input
                id="title"
                placeholder="Climate change and coastal cities"
                className="font-normal"
                {...form.register("title")}
              />
              {form.formState.errors.title && (
                <p className="text-sm text-destructive">{form.formState.errors.title.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="description" className="text-sm font-medium">
                Description <span className="text-muted">(optional)</span>
              </Label>
              <Input
                id="description"
                placeholder="Focus on economic and infrastructure impacts"
                className="font-normal"
                {...form.register("description")}
              />
              {form.formState.errors.description && (
                <p className="text-sm text-destructive">{form.formState.errors.description.message}</p>
              )}
            </div>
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
              <option value="general">General</option>
              <option value="technical">Technical</option>
              <option value="academic">Academic</option>
              <option value="news">News</option>
            </select>
          </div>

          <div className="space-y-2">
            <Label htmlFor="maxSources" className="text-sm font-medium">
              Maximum sources
            </Label>
            <Input
              id="maxSources"
              type="number"
              min={5}
              max={100}
              className="w-24 font-normal"
              {...form.register("maxSources", { valueAsNumber: true })}
            />
            {form.formState.errors.maxSources && (
              <p className="text-sm text-destructive">{form.formState.errors.maxSources.message}</p>
            )}
          </div>

          <div className="flex flex-col gap-3 sm:flex-row sm:justify-between">
            <div className="text-sm text-muted-foreground">By submitting, you agree to our Terms of Service and Privacy Policy.</div>
            <div className="flex flex-col gap-3 sm:flex-row sm:justify-end">
              <Button type="button" variant="outline" onClick={() => form.reset()} className="w-full sm:w-auto">
                Reset
              </Button>
              <Button type="submit" disabled={isSubmitting || form.formState.isSubmitting} className="w-full sm:w-auto gap-2">
                {isSubmitting || form.formState.isSubmitting ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Starting research…
                  </>
                ) : (
                  <>
                    <Search className="h-4 w-4" />
                    Start Research
                  </>
                )}
              </Button>
            </div>
          </div>
        </form>

        <Separator className="my-4" />

        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <Search className="h-4 w-4" />
          <span>
            Recent research: {history.data?.total ?? 0} studies completed
          </span>
        </div>
      </CardContent>
    </Card>
  );
}
