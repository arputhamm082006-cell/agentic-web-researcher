import { useState, useEffect } from "react";
import { listResearch, createResearch } from "@/lib/api/client";
import { ApiError } from "@/lib/api/errors";
import type { ResearchListResponse, ResearchResponse, ResearchCreateRequest } from "@/types/api";

export function useResearchHistory(params?: {
  page?: number;
  pageSize?: number;
  status?: string;
  search?: string;
}) {
  const [data, setData] = useState<ResearchListResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  useEffect(() => {
    setIsLoading(true);
    setError(null);

    listResearch(params ?? {})
      .then((result: ResearchListResponse) => setData(result))
      .catch((err: unknown) => setError(err as ApiError))
      .finally(() => setIsLoading(false));
  }, [params]);

  return { data, isLoading, error };
}

export function useCreateResearch() {
  const [isPending, setIsPending] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  const create = async (request: ResearchCreateRequest): Promise<ResearchResponse> => {
    setIsPending(true);
    setError(null);
    try {
      const response = await createResearch(request);
      return response;
    } catch (err) {
      setError(err instanceof ApiError ? err : new ApiError(500, "Failed to create research", "UNKNOWN_ERROR", null, null));
      throw err;
    } finally {
      setIsPending(false);
    }
  };

  return { create, isPending, error };
}
