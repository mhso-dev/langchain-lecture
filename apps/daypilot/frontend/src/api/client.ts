import type {
  BriefingRequest,
  BriefingSummaryPayload,
  BulkClearRequest,
  BulkClearResponse,
  ConfirmationRead,
  ConfirmationResolveRequest,
  GoalDecomposeRequest,
  GoalDecomposeResponse,
  TaskCreate,
  TaskRead,
  TaskStatusUpdate,
  TimeBlockCheckResponse,
  TimeBlockCreate,
  TimeBlockRead,
} from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000';

export type SignalOption = AbortSignal | { signal?: AbortSignal };

function resolveSignal(option?: SignalOption): AbortSignal | undefined {
  if (!option) return undefined;
  return option instanceof AbortSignal ? option : option.signal;
}

export class ApiHttpError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = 'ApiHttpError';
    this.status = status;
  }
}

async function requestJson<T>(
  userId: string,
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set('X-User-Id', userId);
  if (init.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
  });

  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try {
      const errBody = (await response.json()) as { detail?: string };
      if (errBody.detail) {
        detail = errBody.detail;
      }
    } catch {
      // JSON 본문이 없는 경우 기본 상태 문자열 유지
    }
    throw new ApiHttpError(response.status, detail);
  }

  return (await response.json()) as T;
}

export const daypilotClient = {
  decomposeGoal(
    userId: string,
    payload: GoalDecomposeRequest,
    signalOption?: SignalOption,
  ): Promise<GoalDecomposeResponse> {
    return requestJson<GoalDecomposeResponse>(userId, '/api/goals/decompose', {
      method: 'POST',
      body: JSON.stringify(payload),
      signal: resolveSignal(signalOption),
    });
  },

  listTasks(userId: string, signalOption?: SignalOption): Promise<TaskRead[]> {
    return requestJson<TaskRead[]>(userId, '/api/tasks', {
      signal: resolveSignal(signalOption),
    });
  },

  createTask(
    userId: string,
    payload: TaskCreate,
    signalOption?: SignalOption,
  ): Promise<TaskRead> {
    return requestJson<TaskRead>(userId, '/api/tasks', {
      method: 'POST',
      body: JSON.stringify(payload),
      signal: resolveSignal(signalOption),
    });
  },

  updateTaskStatus(
    userId: string,
    taskId: string,
    payload: TaskStatusUpdate,
    signalOption?: SignalOption,
  ): Promise<TaskRead> {
    return requestJson<TaskRead>(userId, `/api/tasks/${taskId}/status`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
      signal: resolveSignal(signalOption),
    });
  },

  bulkClearTasks(
    userId: string,
    payload: BulkClearRequest,
    signalOption?: SignalOption,
  ): Promise<BulkClearResponse> {
    return requestJson<BulkClearResponse>(userId, '/api/tasks/bulk-clear', {
      method: 'POST',
      body: JSON.stringify(payload),
      signal: resolveSignal(signalOption),
    });
  },

  resolveConfirmation(
    userId: string,
    confirmationId: string,
    payload: ConfirmationResolveRequest,
    signalOption?: SignalOption,
  ): Promise<ConfirmationRead> {
    return requestJson<ConfirmationRead>(userId, `/api/confirmations/${confirmationId}/resolve`, {
      method: 'POST',
      body: JSON.stringify(payload),
      signal: resolveSignal(signalOption),
    });
  },

  listTimeBlocks(userId: string, signalOption?: SignalOption): Promise<TimeBlockRead[]> {
    return requestJson<TimeBlockRead[]>(userId, '/api/time-blocks', {
      signal: resolveSignal(signalOption),
    });
  },

  createTimeBlock(
    userId: string,
    payload: TimeBlockCreate,
    signalOption?: SignalOption,
  ): Promise<TimeBlockCheckResponse> {
    return requestJson<TimeBlockCheckResponse>(userId, '/api/time-blocks', {
      method: 'POST',
      body: JSON.stringify(payload),
      signal: resolveSignal(signalOption),
    });
  },

  async streamDailyBriefing(
    userId: string,
    payload: BriefingRequest,
    handlers: {
      onToken: (chunk: string) => void;
      onSummary: (summary: BriefingSummaryPayload) => void;
      onDone: () => void;
      signal?: AbortSignal;
    },
    signalOption?: SignalOption,
  ): Promise<void> {
    const signal = resolveSignal(signalOption) ?? handlers.signal;
    const response = await fetch(`${API_BASE_URL}/api/agent/briefing/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-User-Id': userId,
      },
      body: JSON.stringify(payload),
      signal,
    });

    if (!response.ok || !response.body) {
      throw new ApiHttpError(response.status, `브리핑 스트림 연결 실패 (${response.status})`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';

    try {
      while (true) {
        if (signal?.aborted) {
          await reader.cancel().catch(() => undefined);
          return;
        }
        const { value, done } = await reader.read();
        if (done || signal?.aborted) break;
        buffer += decoder.decode(value, { stream: true });

        const frames = buffer.split('\n\n');
        buffer = frames.pop() ?? '';

        for (const frame of frames) {
          if (signal?.aborted) return;
          let eventName = 'message';
          let dataLine = '';
          for (const line of frame.split('\n')) {
            if (line.startsWith('event:')) {
              eventName = line.slice(6).trim();
            } else if (line.startsWith('data:')) {
              dataLine = line.slice(5).trim();
            }
          }
          if (!dataLine) continue;
          const parsed = JSON.parse(dataLine) as Record<string, unknown>;
          if (eventName === 'token' && typeof parsed.text === 'string') {
            handlers.onToken(parsed.text);
          } else if (eventName === 'summary') {
            handlers.onSummary(parsed as unknown as BriefingSummaryPayload);
          } else if (eventName === 'done') {
            handlers.onDone();
          }
        }
      }
    } finally {
      if (signal?.aborted) {
        await reader.cancel().catch(() => undefined);
      }
    }
  },
};
