import { useState, useEffect } from "react";
import { listSources } from "@/lib/api/client";
import { ApiError } from "@/lib/api/errors";
import type { SourceResponse, SourceListResponse } from "@/types/api";

export function useSources(researchId: string) {
  const [data, setData] = useState<SourceResponse[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  useEffect(() => {
    setIsLoading(true);
    setError(null);

    listSources({ research_id: researchId })
      .then((result: SourceListResponse) => setData(result.items))
      .catch((err: unknown) => setError(err as ApiError))
      .finally(() => setIsLoading(false));
  }, [researchId]);

  return { data, isLoading, error };
}
