import type {
  ResearchResponse,
  ResearchListResponse,
  ResearchCreateRequest,
  ResearchUpdateRequest,
  FindingResponse,
  FindingListResponse,
  FindingCreateRequest,
  FindingUpdateRequest,
  SourceResponse,
  SourceListResponse,
  SourceCreateRequest,
  SourceUpdateRequest,
  ClaimResponse,
  ClaimListResponse,
  ClaimCreateRequest,
  ClaimUpdateRequest,
  ReportResponse,
  ReportListResponse,
  ReportCreateRequest,
  ReportUpdateRequest,
  ReportContentResponse,
  ErrorResponse,
} from "@/types/api";
import { getReport } from "./client";
import { ApiError } from "./errors";

// ---------------------------------------------------------------------------
// Report operations
// ---------------------------------------------------------------------------

export async function getReportContent(id: string) {
  return getReport(id);
}
