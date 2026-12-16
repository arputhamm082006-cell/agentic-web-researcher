import { useState, useEffect } from "react";
import { getReport } from "@/lib/api/client";
import { ApiError } from "@/lib/api/errors";
import type { ReportResponse } from "@/types/api";

export function useReport(researchId: string) {
  const [report, setReport] = useState<ReportResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  useEffect(() => {
    setIsLoading(true);
    setError(null);

    getReport(researchId)
      .then((result: ReportResponse) => setReport(result))
      .catch((err: unknown) => setError(err as ApiError))
      .finally(() => setIsLoading(false));
  }, [researchId]);

  return { report, isLoading, error };
}
