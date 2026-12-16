import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useCallback, useEffect, useRef, useState } from "react";
import type { ResearchResponse } from "@/types/api";
// TODO: integrate with real API; this hook is a stub until the backend SSE and CRUD endpoints are wired.
export function useResearchRun(runId: string) {
  return {
    run: undefined,
    runLoading: true,
    runError: null,
    create: async () => {},
    update: async () => {},
    remove: async () => {},
    createPending: false,
    updatePending: false,
    removePending: false,
    streamState: { connected: false, status: "idle" as const, lastEvent: null, error: null },
    connectStream: async () => {},
    disconnectStream: () => {},
  };
}
