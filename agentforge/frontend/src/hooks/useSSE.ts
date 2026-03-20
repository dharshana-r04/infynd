import { useEffect, useCallback } from 'react';

export interface SSEEvent {
  type: string;
  data: any;
  timestamp?: number;
}

export function useSSE(
  url: string | null,
  onEvent: (event: SSEEvent) => void,
  onError?: (error: Error) => void
) {
  useEffect(() => {
    if (!url) return;

    let eventSource: EventSource | null = null;
    let buffer = '';

    const handleFetch = async () => {
      try {
        const response = await fetch(url);
        if (!response.body) {
          throw new Error('No response body');
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          const chunk = decoder.decode(value, { stream: true });
          buffer += chunk;

          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const jsonStr = line.slice(6);
              try {
                const data = JSON.parse(jsonStr);
                onEvent({
                  type: data.type || 'message',
                  data,
                  timestamp: Date.now(),
                });
              } catch (e) {
                console.error('Failed to parse SSE event:', jsonStr);
              }
            }
          }
        }
      } catch (err) {
        const error = err instanceof Error ? err : new Error(String(err));
        console.error('SSE error:', error);
        onError?.(error);
      }
    };

    handleFetch();

    return () => {
      // Cleanup handled by fetch abort if needed
      return;
    };
  }, [url, onEvent, onError]);
}
