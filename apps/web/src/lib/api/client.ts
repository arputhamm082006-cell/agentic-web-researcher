import type {
  ResearchCreateRequest,
  ResearchUpdateRequest,
  ResearchResponse,
  ResearchListResponse,
  ErrorResponse,
  FindingCreateRequest,
  FindingUpdateRequest,
  FindingResponse,
  FindingListResponse,
  FindingAnalysisResponse,
  SourceCreateRequest,
  SourceUpdateRequest,
  SourceResponse,
  SourceListResponse,
  SourceAnalysisResponse,
  ClaimCreateRequest,
  ClaimUpdateRequest,
  ClaimResponse,
  ClaimListResponse,
  ClaimAnalysisResponse,
  ReportCreateRequest,
  ReportUpdateRequest,
  ReportResponse,
  ReportListResponse,
  ReportContentResponse,
  ReportAnalysisResponse,
  HealthResponse,
  ReadinessResponse,
  PaginatedResponse,
} from "@/types/api";

const API_BASE_URL = 
  process.env.NEXT_PUBLIC_API_BASE_URL ||
  process.env.NEXT_PUBLIC_API_BASE_URL_LOCAL ||
  "http://localhost:8000";

// Helper to construct full URLs
function buildUrl(path: string): string {
  return `${API_BASE_URL}/api/v1${path}`;
}

// Helper to handle fetch errors consistently
async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let errorBody: ErrorResponse | null = null;
    try {
      errorBody = (await response.json()) as ErrorResponse;
    } catch {
      // ignore
    }
    const body = errorBody as (ErrorResponse & { detail?: string }) | null;
    throw new ApiError(
      response.status,
      body?.detail ?? body?.error ?? `Request failed with status ${response.status}`,
      body?.code ?? "UNKNOWN_ERROR",
      body?.details ?? null,
      response.headers.get("x-request-id") ?? null,
    );
  }
  return (await response.json()) as T;
}

// Custom error class for API errors
export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
    public readonly code: string,
    public readonly details: unknown[] | null,
    public readonly requestId: string | null,
  ) {
    super(message);
    this.name = "ApiError";
  }
}


// Generic fetcher with response parsing
async function fetchJson<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const url = buildUrl(path);
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  const response = await fetch(url, { ...options, headers });
  return handleResponse<T>(response);
}

// Query parameter builder
function buildQuery(
  params: Record<string, string | number | boolean | null | undefined>,
): string {
  const qs: string[] = [];
  for (const [key, value] of Object.entries(params)) {
    if (value != null && value !== "") {
      qs.push(`${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`);
    }
  }
  return qs.length > 0 ? `?${qs.join("&")}` : "";
}

// ---------------------------------------------------------------------------
// Health endpoints
// ---------------------------------------------------------------------------

export async function getHealth(): Promise<HealthResponse> {
  return fetchJson<HealthResponse>("/health");
}

export async function getReadiness(): Promise<ReadinessResponse> {
  return fetchJson<ReadinessResponse>("/health/ready");
}

export async function getLiveness(): Promise<{ alive: boolean; request_id: string }> {
  return fetchJson("/health/live");
}

// ---------------------------------------------------------------------------
// Chat endpoints (any OpenAI-compatible or Anthropic API)
// ---------------------------------------------------------------------------

export interface ChatMessagePayload {
  role: "system" | "user" | "assistant";
  content: string;
}

export interface ProviderSettings {
  provider: "openai" | "anthropic";
  api_base?: string;
  api_key?: string;
  model?: string;
  headers?: Record<string, string>;
}

export interface ChatResponse {
  reply: string;
  provider: string;
  model: string;
}

export async function sendChat(
  messages: ChatMessagePayload[],
  provider?: ProviderSettings,
): Promise<ChatResponse> {
  return fetchJson<ChatResponse>("/chat", {
    method: "POST",
    body: JSON.stringify({ messages, provider }),
  });
}

// ---------------------------------------------------------------------------
// Research endpoints
// ---------------------------------------------------------------------------

export async function createResearch(
  data: ResearchCreateRequest,
): Promise<ResearchResponse> {
  return fetchJson<ResearchResponse>("/research/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function listResearch(
  params: {
    page?: number;
    page_size?: number;
    status?: string;
    search?: string;
  } = {},
): Promise<ResearchListResponse> {
  const qs = buildQuery({
    page: params.page ?? 1,
    page_size: params.page_size ?? 20,
    status: params.status ?? null,
    search: params.search ?? null,
  });
  return fetchJson<ResearchListResponse>(`/research/${qs}`);
}

export async function getResearch(id: string): Promise<ResearchResponse> {
  return fetchJson<ResearchResponse>(`/research/${encodeURIComponent(id)}`);
}

export async function updateResearch(
  id: string,
  data: ResearchUpdateRequest,
): Promise<ResearchResponse> {
  return fetchJson<ResearchResponse>(`/research/${encodeURIComponent(id)}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function deleteResearch(id: string): Promise<void> {
  const response = await fetch(buildUrl(`/research/${encodeURIComponent(id)}`), {
    method: "DELETE",
  });
  handleResponse<void>(response);
}

// ---------------------------------------------------------------------------
// Findings endpoints
// ---------------------------------------------------------------------------

export async function createFinding(
  data: FindingCreateRequest,
): Promise<FindingResponse> {
  return fetchJson<FindingResponse>("/findings", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function listFindings(
  params: {
    research_id?: string;
    status?: string;
    search?: string;
    tags?: string;
    min_relevance?: number;
    page?: number;
    page_size?: number;
  } = {},
): Promise<FindingListResponse> {
  const qs = buildQuery({
    research_id: params.research_id ?? null,
    status: params.status ?? null,
    search: params.search ?? null,
    tags: params.tags ?? null,
    min_relevance: params.min_relevance ?? null,
    page: params.page ?? 1,
    page_size: params.page_size ?? 20,
  });
  return fetchJson<FindingListResponse>(`/findings${qs}`);
}

export async function getFindingAnalysis(
  researchId: string,
): Promise<FindingAnalysisResponse> {
  return fetchJson<FindingAnalysisResponse>(`/findings/analysis/${encodeURIComponent(researchId)}`);
}

export async function getFinding(id: string): Promise<FindingResponse> {
  return fetchJson<FindingResponse>(`/findings/${encodeURIComponent(id)}`);
}

export async function updateFinding(
  id: string,
  data: FindingUpdateRequest,
): Promise<FindingResponse> {
  return fetchJson<FindingResponse>(`/findings/${encodeURIComponent(id)}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function deleteFinding(id: string): Promise<void> {
  const response = await fetch(buildUrl(`/findings/${encodeURIComponent(id)}`), {
    method: "DELETE",
  });
  handleResponse<void>(response);
}

// ---------------------------------------------------------------------------
// Source endpoints
// ---------------------------------------------------------------------------

export async function createSource(
  data: SourceCreateRequest,
): Promise<SourceResponse> {
  return fetchJson<SourceResponse>("/sources", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function listSources(
  params: {
    research_id?: string;
    status?: string;
    content_type?: string;
    min_relevance?: number;
    search?: string;
    page?: number;
    page_size?: number;
  } = {},
): Promise<SourceListResponse> {
  const qs = buildQuery({
    research_id: params.research_id ?? null,
    status: params.status ?? null,
    content_type: params.content_type ?? null,
    min_relevance: params.min_relevance ?? null,
    search: params.search ?? null,
    page: params.page ?? 1,
    page_size: params.page_size ?? 20,
  });
  return fetchJson<SourceListResponse>(`/sources${qs}`);
}

export async function getSourceAnalysis(
  researchId: string,
): Promise<SourceAnalysisResponse> {
  return fetchJson<SourceAnalysisResponse>(`/sources/analysis/${encodeURIComponent(researchId)}`);
}

export async function getSource(id: string): Promise<SourceResponse> {
  return fetchJson<SourceResponse>(`/sources/${encodeURIComponent(id)}`);
}

export async function updateSource(
  id: string,
  data: SourceUpdateRequest,
): Promise<SourceResponse> {
  return fetchJson<SourceResponse>(`/sources/${encodeURIComponent(id)}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function deleteSource(id: string): Promise<void> {
  const response = await fetch(buildUrl(`/sources/${encodeURIComponent(id)}`), {
    method: "DELETE",
  });
  handleResponse<void>(response);
}

// ---------------------------------------------------------------------------
// Claims endpoints
// ---------------------------------------------------------------------------

export async function createClaim(
  data: ClaimCreateRequest,
): Promise<ClaimResponse> {
  return fetchJson<ClaimResponse>("/claims", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function listClaims(
  params: {
    research_id?: string;
    status?: string;
    claim_type?: string;
    search?: string;
    min_confidence?: number;
    page?: number;
    page_size?: number;
  } = {},
): Promise<ClaimListResponse> {
  const qs = buildQuery({
    research_id: params.research_id ?? null,
    status: params.status ?? null,
    claim_type: params.claim_type ?? null,
    search: params.search ?? null,
    min_confidence: params.min_confidence ?? null,
    page: params.page ?? 1,
    page_size: params.page_size ?? 20,
  });
  return fetchJson<ClaimListResponse>(`/claims${qs}`);
}

export async function getClaimAnalysis(
  researchId: string,
): Promise<ClaimAnalysisResponse> {
  return fetchJson<ClaimAnalysisResponse>(`/claims/analysis/${encodeURIComponent(researchId)}`);
}

export async function getClaim(id: string): Promise<ClaimResponse> {
  return fetchJson<ClaimResponse>(`/claims/${encodeURIComponent(id)}`);
}

export async function updateClaim(
  id: string,
  data: ClaimUpdateRequest,
): Promise<ClaimResponse> {
  return fetchJson<ClaimResponse>(`/claims/${encodeURIComponent(id)}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function deleteClaim(id: string): Promise<void> {
  const response = await fetch(buildUrl(`/claims/${encodeURIComponent(id)}`), {
    method: "DELETE",
  });
  handleResponse<void>(response);
}

// ---------------------------------------------------------------------------
// Report endpoints
// ---------------------------------------------------------------------------

export async function createReport(
  data: ReportCreateRequest,
): Promise<ReportResponse> {
  return fetchJson<ReportResponse>("/reports", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function listReports(
  params: {
    research_id?: string;
    status?: string;
    format?: string;
    search?: string;
    page?: number;
    page_size?: number;
  } = {},
): Promise<ReportListResponse> {
  const qs = buildQuery({
    research_id: params.research_id ?? null,
    status: params.status ?? null,
    format: params.format ?? null,
    search: params.search ?? null,
    page: params.page ?? 1,
    page_size: params.page_size ?? 20,
  });
  return fetchJson<ReportListResponse>(`/reports${qs}`);
}

export async function getReportAnalysis(
  researchId: string,
): Promise<ReportAnalysisResponse> {
  return fetchJson<ReportAnalysisResponse>(`/reports/analysis/${encodeURIComponent(researchId)}`);
}

export async function getReport(id: string): Promise<ReportResponse> {
  return fetchJson<ReportResponse>(`/reports/${encodeURIComponent(id)}`);
}

export async function getReportContent(id: string): Promise<ReportContentResponse> {
  return fetchJson<ReportContentResponse>(`/reports/${encodeURIComponent(id)}/content`);
}

export async function downloadReport(
  id: string,
  format?: "markdown" | "html" | "pdf",
): Promise<Blob> {
  const qs = format ? `?format=${encodeURIComponent(format)}` : "";
  const response = await fetch(buildUrl(`/reports/${encodeURIComponent(id)}/download${qs}`));
  if (!response.ok) {
    throw new ApiError(
      response.status,
      `Failed to download report: ${response.statusText}`,
      "REPORT_DOWNLOAD_FAILED",
      null,
      response.headers.get("x-request-id") ?? null,
    );
  }
  return response.blob();
}

export async function updateReport(
  id: string,
  data: ReportUpdateRequest,
): Promise<ReportResponse> {
  return fetchJson<ReportResponse>(`/reports/${encodeURIComponent(id)}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function deleteReport(id: string): Promise<void> {
  const response = await fetch(buildUrl(`/reports/${encodeURIComponent(id)}`), {
    method: "DELETE",
  });
  handleResponse<void>(response);
}

// ---------------------------------------------------------------------------
// Export helpers for React Query / SWR etc.
// ---------------------------------------------------------------------------

export function researchKeys(
  researchId?: string,
): (["research"] | ["research", string])[] {
  if (researchId) {
    return [["research", researchId]];
  }
  return [["research"]];
}

export function findingsKeys(
  researchId?: string,
): (["findings"] | ["findings", string])[] {
  if (researchId) {
    return [["findings", researchId]];
  }
  return [["findings"]];
}

export function sourcesKeys(
  researchId?: string,
): (["sources"] | ["sources", string])[] {
  if (researchId) {
    return [["sources", researchId]];
  }
  return [["sources"]];
}

export function claimsKeys(
  researchId?: string,
): (["claims"] | ["claims", string])[] {
  if (researchId) {
    return [["claims", researchId]];
  }
  return [["claims"]];
}

export function reportsKeys(
  researchId?: string,
): (["reports"] | ["reports", string])[] {
  if (researchId) {
    return [["reports", researchId]];
  }
  return [["reports"]];
}
