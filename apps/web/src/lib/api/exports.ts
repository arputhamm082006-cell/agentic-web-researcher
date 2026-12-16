import type { ReportContentResponse } from "@/types/api";
import { ApiError } from "./errors";

function buildUrl(path: string): string {
  const base = process.env.NEXT_PUBLIC_API_BASE_URL || process.env.NEXT_PUBLIC_API_BASE_URL_LOCAL || "http://localhost:8000";
  return `${base}/api/v1${path}`;
}

async function fetchJson<T>(path: string, options?: RequestInit): Promise<T> {
  const url = buildUrl(path);
  const headers = new Headers(options?.headers);
  headers.set("Content-Type", "application/json");
  const response = await fetch(url, { ...options, headers });
  if (!response.ok) {
    let errorBody: { error?: string; code?: string; details?: unknown[]; request_id?: string; } | null = null;
    try {
      errorBody = (await response.json()) as { error?: string; code?: string; details?: unknown[]; request_id?: string; };
    } catch {
      // ignore
    }
    throw new ApiError(
      response.status,
      errorBody?.error ?? `Request failed with status ${response.status}`,
      errorBody?.code ?? "UNKNOWN_ERROR",
      errorBody?.details ?? null,
      errorBody?.request_id ?? null,
    );
  }
  return (await response.json()) as T;
}

export async function downloadMarkdownReport(id: string): Promise<Blob> {
  const url = `${buildUrl(`/reports/${encodeURIComponent(id)}/download`)}?format=markdown`;
  const response = await fetch(url);
  if (!response.ok) {
    throw new ApiError(
      response.status,
      `Failed to download markdown report: ${response.statusText}`,
      "REPORT_DOWNLOAD_FAILED",
      null,
      response.headers.get("x-request-id") ?? null,
    );
  }
  return response.blob();
}

export async function downloadHtmlReport(id: string): Promise<Blob> {
  const url = `${buildUrl(`/reports/${encodeURIComponent(id)}/download`)}?format=html`;
  const response = await fetch(url);
  if (!response.ok) {
    throw new ApiError(
      response.status,
      `Failed to download HTML report: ${response.statusText}`,
      "REPORT_DOWNLOAD_FAILED",
      null,
      response.headers.get("x-request-id") ?? null,
    );
  }
  return response.blob();
}

export async function downloadPdfReport(id: string): Promise<Blob> {
  const url = `${buildUrl(`/reports/${encodeURIComponent(id)}/download`)}?format=pdf`;
  const response = await fetch(url);
  if (!response.ok) {
    throw new ApiError(
      response.status,
      `Failed to download PDF report: ${response.statusText}`,
      "REPORT_DOWNLOAD_FAILED",
      null,
      response.headers.get("x-request-id") ?? null,
    );
  }
  return response.blob();
}

export async function getReportContent(id: string): Promise<ReportContentResponse> {
  return fetchJson<ReportContentResponse>(`/reports/${encodeURIComponent(id)}/content`);
}

export async function getReportContentText(
  id: string,
  format: "markdown" | "html" | "text" = "markdown",
): Promise<{ content: string; content_type: string }> {
  const response = await getReportContent(id);
  if (format === "markdown" && response.content_type === "text/markdown") {
    return { content: response.content, content_type: "text/markdown" };
  }
  if (format === "html" && response.content_type === "text/html") {
    return { content: response.content, content_type: "text/html" };
  }
  if (format === "text") {
    return { content: response.content ?? "", content_type: "text/plain" };
  }
  throw new Error(`Unsupported format: ${format}`);
}

export async function getReportFormatted(
  id: string,
  format: "markdown" | "html" | "pdf" = "markdown",
): Promise<Blob> {
  if (format === "pdf") {
    return downloadPdfReport(id);
  }
  if (format === "html") {
    return downloadHtmlReport(id);
  }
  return downloadMarkdownReport(id);
}
