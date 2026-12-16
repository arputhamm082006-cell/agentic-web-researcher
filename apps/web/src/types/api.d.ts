// API type definitions - exported from OpenAPI schema
// These types are generated from the backend OpenAPI spec and should be kept in sync

export interface HealthStatus {
  status: 'healthy' | 'degraded' | 'unhealthy';
  version: string;
  timestamp: string;
}

export interface ComponentHealth {
  name: string;
  status: 'healthy' | 'degraded' | 'unhealthy';
  latency_ms: number | null;
  message: string | null;
}

export interface HealthResponse {
  status: 'healthy' | 'degraded' | 'unhealthy';
  version: string;
  timestamp: string;
  components: ComponentHealth[];
}

export interface HealthComponent {
  name: string;
  healthy: boolean;
  latency_ms: number | null;
  error: string | null;
}

export interface ReadinessResponse {
  ready: boolean;
  components: HealthComponent[];
  message: string | null;
}

export interface ResearchCreateRequest {
  title: string;
  description?: string | null;
  query: string;
  parameters?: Record<string, unknown> | null;
}

export interface ResearchUpdateRequest {
  title?: string | null;
  description?: string | null;
  status?: string | null;
  parameters?: Record<string, unknown> | null;
}

export interface ResearchResponse {
  id: string;
  title: string;
  description: string | null;
  query: string;
  status: string;
  parameters: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
  created_by: string;
}

export interface ResearchListResponse {
  items: ResearchResponse[];
  total: number;
  page: number;
  page_size: number;
  has_more: boolean;
}

export interface ErrorDetail {
  field: string | null;
  message: string;
  code: string | null;
  value: unknown | null;
  expected: unknown | null;
}

export interface ErrorResponse {
  error: string;
  code: string;
  details: ErrorDetail[] | null;
  request_id: string | null;
  timestamp: string;
  documentation_url: string | null;
}

export interface FindingCreateRequest {
  research_id: string;
  title: string;
  description: string;
  source_url?: string | null;
  source_title?: string | null;
  relevance_score: number;
  confidence_score: number;
  tags?: string[] | null;
  metadata?: Record<string, unknown> | null;
}

export interface FindingUpdateRequest {
  title?: string | null;
  description?: string | null;
  relevance_score?: number | null;
  confidence_score?: number | null;
  status?: string | null;
  tags?: string[] | null;
  metadata?: Record<string, unknown> | null;
}

export interface FindingResponse {
  id: string;
  research_id: string;
  title: string;
  description: string;
  source_url: string | null;
  source_title: string | null;
  relevance_score: number;
  confidence_score: number;
  status: string;
  tags: string[];
  metadata: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
  created_by: string;
}

export interface FindingListResponse {
  items: FindingResponse[];
  total: number;
  page: number;
  page_size: number;
  has_more: boolean;
}

export interface FindingAnalysisResponse {
  research_id: string;
  total_findings: number;
  verified_findings: number;
  disputed_findings: number;
  pending_findings: number;
  average_relevance: number;
  average_confidence: number;
  top_tags: string[];
  findings_by_status: Record<string, number>;
}

export interface SourceCreateRequest {
  research_id: string;
  title: string;
  url: string;
  description?: string | null;
  author?: string | null;
  published_date?: string | null;
  content_type?: string | null;
  relevance_score: number;
  content?: string | null;
  metadata?: Record<string, unknown> | null;
}

export interface SourceUpdateRequest {
  title?: string | null;
  description?: string | null;
  author?: string | null;
  published_date?: string | null;
  content_type?: string | null;
  relevance_score?: number | null;
  content?: string | null;
  status?: string | null;
  metadata?: Record<string, unknown> | null;
}

export interface SourceResponse {
  id: string;
  research_id: string;
  title: string | null;
  url: string;
  description: string | null;
  author: string | null;
  published_date: string | null;
  content_type: string | null;
  source_type?: string | null;
  relevance_score: number | null;
  content: string | null;
  status: string;
  metadata: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
  created_by: string;
}

export interface SourceListResponse {
  items: SourceResponse[];
  total: number;
  page: number;
  page_size: number;
  has_more: boolean;
}

export interface SourceAnalysisResponse {
  research_id: string;
  total_sources: number;
  verified_sources: number;
  pending_sources: number;
  rejected_sources: number;
  average_relevance: number;
  content_types: Record<string, number>;
  sources_by_status: Record<string, number>;
}

export interface ClaimCreateRequest {
  research_id: string;
  content: string;
  source_id?: string | null;
  claim_type: string;
  confidence_score: number;
  supporting_evidence?: string[] | null;
  contradicting_evidence?: string[] | null;
  notes?: string | null;
  metadata?: Record<string, unknown> | null;
}

export interface ClaimUpdateRequest {
  content?: string | null;
  source_id?: string | null;
  claim_type?: string | null;
  confidence_score?: number | null;
  status?: string | null;
  supporting_evidence?: string[] | null;
  contradicting_evidence?: string[] | null;
  notes?: string | null;
  metadata?: Record<string, unknown> | null;
}

export interface ClaimResponse {
  id: string;
  research_id: string;
  content: string;
  source_id: string | null;
  claim_type: string;
  confidence_score: number;
  status: string;
  supporting_evidence: string[];
  contradicting_evidence: string[];
  notes: string | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
  created_by: string;
}

export interface ClaimListResponse {
  items: ClaimResponse[];
  total: number;
  page: number;
  page_size: number;
  has_more: boolean;
}

export interface ClaimAnalysisResponse {
  research_id: string;
  total_claims: number;
  verified_claims: number;
  disputed_claims: number;
  pending_claims: number;
  rejected_claims: number;
  average_confidence: number;
  claim_types: Record<string, number>;
  claims_by_status: Record<string, number>;
}

export interface ReportCreateRequest {
  research_id: string;
  format: string;
  title?: string | null;
  include_sources?: boolean;
  include_timeline?: boolean;
  include_findings?: boolean;
  include_analysis?: boolean;
  options?: Record<string, unknown> | null;
}

export interface ReportUpdateRequest {
  title?: string | null;
  status?: string | null;
  content?: string | null;
  options?: Record<string, unknown> | null;
}

export interface ReportResponse {
  id: string;
  research_id: string;
  title: string;
  format: string;
  status: string;
  content: string | null;
  content_length: number | null;
  word_count: number | null;
  source_count: number | null;
  finding_count: number | null;
  created_at: string;
  updated_at: string;
  generated_at: string | null;
  created_by: string;
  metadata: Record<string, unknown> | null;
}

export interface ReportListResponse {
  items: ReportResponse[];
  total: number;
  page: number;
  page_size: number;
  has_more: boolean;
}

export interface ReportContentResponse {
  id: string;
  title: string;
  format: string;
  content: string;
  content_type: string;
  download_url: string | null;
  generated_at: string;
  metadata: Record<string, unknown> | null;
}

export interface ReportAnalysisResponse {
  research_id: string;
  total_reports: number;
  completed_reports: number;
  draft_reports: number;
  average_word_count: number;
  average_sources: number;
  report_formats: Record<string, number>;
  reports_by_status: Record<string, number>;
}

export interface ResearchEvent {
  event_type: string;
  research_id: string;
  timestamp: string;
  data: Record<string, unknown>;
  sequence: number;
}

export interface EventStreamResponse {
  event: string | null;
  id: number | null;
  retry: number | null;
  data: string;
}

export interface ProgressUpdate {
  status: string;
  progress_percentage: number;
  current_step: string;
  message: string;
  details: Record<string, unknown> | null;
}

export interface StatusChange {
  research_id: string;
  old_status: string;
  new_status: string;
  message: string | null;
  timestamp: string;
}

export interface ErrorEvent {
  error_type: string;
  error_message: string;
  error_details: Record<string, unknown> | null;
  recoverable: boolean;
  timestamp: string;
}

export interface HeartbeatEvent {
  type: 'heartbeat';
  timestamp: string;
  research_id: string | null;
}

export type PaginatedResponse<T> = {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  has_more: boolean;
};

export type Status = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';

export type VerificationStatus = 'pending' | 'verified' | 'contradicted' | 'unsupported' | 'partially_verified';

export type SourceStatus = 'pending' | 'verified' | 'rejected';

export type ClaimStatus = 'pending' | 'verified' | 'disputed' | 'rejected';

export type ReportStatus = 'draft' | 'review' | 'final' | 'completed';
