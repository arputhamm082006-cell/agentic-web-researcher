import type { ErrorResponse } from "@/types/api";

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

  get isValidationError(): boolean {
    return this.code === "VALIDATION_ERROR";
  }

  get isNotFoundError(): boolean {
    return this.code === "NOT_FOUND" || this.status === 404;
  }

  get isAuthorizationError(): boolean {
    return this.code === "AUTHORIZATION_ERROR" || this.status === 403;
  }

  get isRateLimitError(): boolean {
    return this.code === "RATE_LIMIT_EXCEEDED" || this.status === 429;
  }

  get isServerError(): boolean {
    return this.status >= 500;
  }

  get retryable(): boolean {
    return (
      this.isRateLimitError ||
      this.isServerError ||
      this.code === "SERVICE_UNAVAILABLE" ||
      this.code === "TIMEOUT"
    );
  }
}

export function formatApiError(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.details && error.details.length > 0) {
      const messages = error.details.map((d) => {
        if (typeof d === "object" && d !== null && "message" in d) {
          return (d as { message: string }).message;
        }
        return String(d);
      });
      return messages.join("\n");
    }
    return error.message;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return String(error);
}

export function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "An unknown error occurred";
}

export function getErrorCode(error: unknown): string {
  if (error instanceof ApiError) {
    return error.code;
  }
  return "UNKNOWN_ERROR";
}

export function getErrorStatus(error: unknown): number {
  if (error instanceof ApiError) {
    return error.status;
  }
  if (error instanceof Error) {
    return 500;
  }
  return 500;
}

export function isApiError(error: unknown): error is ApiError {
  return error instanceof ApiError;
}

export function createMockError(
  status: number = 400,
  code: string = "VALIDATION_ERROR",
  message: string = "Mock error",
  details?: unknown[],
): ApiError {
  return new ApiError(status, message, code, details ?? null, null);
}

export function createNotFoundError(
  resource: string,
  id: string | number,
  requestId?: string,
): ApiError {
  return new ApiError(
    404,
    `${resource} not found: ${id}`,
    "NOT_FOUND",
    [{ field: "id", message: `${resource} with id '${id}' not found`, code: "NOT_FOUND" }],
    requestId ?? null,
  );
}

export function createAuthorizationError(
  message: string = "Access denied",
  requestId?: string,
): ApiError {
  return new ApiError(
    403,
    message,
    "AUTHORIZATION_ERROR",
    [{ message, code: "FORBIDDEN" }],
    requestId ?? null,
  );
}

export function createValidationError(
  field: string,
  message: string,
  value?: unknown,
  expected?: unknown,
  requestId?: string,
): ApiError {
  return new ApiError(
    422,
    `Validation error: ${message}`,
    "VALIDATION_ERROR",
    [{
      field,
      message,
      code: "VALIDATION_ERROR",
      value,
      expected,
    }],
    requestId ?? null,
  );
}
