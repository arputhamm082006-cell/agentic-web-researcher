// TODO: integrate with real SSE stream; this stub exists until the backend /events endpoint is wired.
export class RunStream {
  constructor(
    url: string,
    bearerToken: string,
    callbacks?: Record<string, unknown>,
  ) {}

  connect(): void {}
  disconnect(): void {}
  getLastEventId(): number | null {
    return null;
  }
  getLastActivityMs(): number {
    return Date.now();
  }
  isConnected(): boolean {
    return false;
  }
}
