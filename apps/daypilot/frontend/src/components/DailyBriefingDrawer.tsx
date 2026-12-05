import { useEffect, useRef, useState } from 'react';
import { daypilotClient } from '../api/client';
import type { BriefingSummaryPayload } from '../types/api';

interface DailyBriefingDrawerProps {
  open: boolean;
  userId: string;
  onClose: () => void;
  onError: (msg: string) => void;
}

export function DailyBriefingDrawer({
  open,
  userId,
  onClose,
  onError,
}: DailyBriefingDrawerProps) {
  const [focusDate, setFocusDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [streamingText, setStreamingText] = useState('');
  const [summary, setSummary] = useState<BriefingSummaryPayload | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);
  const [ownerUserId, setOwnerUserId] = useState(userId);

  const abortControllerRef = useRef<AbortController | null>(null);
  const streamSeqRef = useRef(0);
  const activeUserRef = useRef(userId);
  activeUserRef.current = userId;

  useEffect(() => {
    abortControllerRef.current?.abort();
    abortControllerRef.current = null;
    streamSeqRef.current += 1;
    setOwnerUserId(userId);
    setStreamingText('');
    setSummary(null);
    setError(null);
    setIsStreaming(false);

    return () => {
      abortControllerRef.current?.abort();
      abortControllerRef.current = null;
    };
  }, [userId]);

  if (!open) return null;

  async function handleStartBriefing() {
    abortControllerRef.current?.abort();
    const controller = new AbortController();
    abortControllerRef.current = controller;
    const seq = ++streamSeqRef.current;
    const requestUser = userId;

    setOwnerUserId(requestUser);
    setStreamingText('');
    setSummary(null);
    setError(null);
    setIsStreaming(true);

    try {
      await daypilotClient.streamDailyBriefing(
        requestUser,
        { focus_date: focusDate },
        {
          onToken: (chunk) => {
            if (
              controller.signal.aborted ||
              seq !== streamSeqRef.current ||
              activeUserRef.current !== requestUser
            ) {
              return;
            }
            setStreamingText((prev) => prev + chunk);
          },
          onSummary: (data) => {
            if (
              controller.signal.aborted ||
              seq !== streamSeqRef.current ||
              activeUserRef.current !== requestUser
            ) {
              return;
            }
            setSummary(data);
          },
          onDone: () => {
            if (seq === streamSeqRef.current && activeUserRef.current === requestUser) {
              setIsStreaming(false);
            }
          },
          signal: controller.signal,
        },
        controller.signal,
      );
    } catch (err) {
      if (
        controller.signal.aborted ||
        (err instanceof Error && err.name === 'AbortError') ||
        seq !== streamSeqRef.current ||
        activeUserRef.current !== requestUser
      ) {
        return;
      }
      const msg = err instanceof Error ? err.message : '브리핑 스트리밍 오류';
      setIsStreaming(false);
      setError(msg);
      onError(msg);
    }
  }

  function handleClose() {
    abortControllerRef.current?.abort();
    abortControllerRef.current = null;
    setIsStreaming(false);
    onClose();
  }

  const visibleSummary = ownerUserId === userId ? summary : null;
  const visibleText = ownerUserId === userId ? streamingText : '';
  const visibleError = ownerUserId === userId ? error : null;

  return (
    <div className="fixed inset-0 z-40 flex justify-end bg-slate-900/40 backdrop-blur-xs">
      <aside className="flex h-full w-full max-w-md flex-col bg-white p-6 shadow-2xl">
        <div className="mb-4 flex items-center justify-between border-b border-slate-200 pb-3">
          <div>
            <h2 className="text-base font-bold text-slate-900">실시간 SSE 데일리 브리핑</h2>
            <p className="text-xs text-slate-500">테넌트: {userId}</p>
          </div>
          <button
            type="button"
            onClick={handleClose}
            className="rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-medium text-slate-600 hover:bg-slate-100"
          >
            닫기
          </button>
        </div>

        <div className="mb-4 flex gap-2">
          <input
            type="date"
            value={focusDate}
            onChange={(e) => setFocusDate(e.target.value)}
            className="flex-1 rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
          />
          <button
            type="button"
            disabled={isStreaming}
            onClick={() => void handleStartBriefing()}
            className="rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            {isStreaming ? '스트리밍 중...' : '브리핑 생성'}
          </button>
        </div>

        {visibleError && (
          <div className="mb-3 rounded-lg border border-rose-300 bg-rose-50 px-3 py-2 text-xs text-rose-800">
            {visibleError}
          </div>
        )}

        {visibleSummary && (
          <div className="mb-4 grid grid-cols-3 gap-2 rounded-xl bg-slate-50 p-3 text-center text-xs">
            <div>
              <p className="text-slate-500">미완료 할일</p>
              <p className="text-sm font-bold text-slate-900">
                {visibleSummary.todo_count + visibleSummary.in_progress_count}건
              </p>
            </div>
            <div>
              <p className="text-slate-500">타임블록</p>
              <p className="text-sm font-bold text-slate-900">{visibleSummary.block_count}개</p>
            </div>
            <div>
              <p className="text-slate-500">시간 충돌</p>
              <p className="text-sm font-bold text-rose-600">{visibleSummary.conflict_count}건</p>
            </div>
          </div>
        )}

        <div className="flex-1 overflow-y-auto rounded-xl border border-slate-200 bg-slate-950 p-4 font-mono text-xs leading-relaxed whitespace-pre-wrap text-slate-100">
          {visibleText || '브리핑 생성 버튼을 누르면 SSE 토큰 스트림이 실시간 출력됩니다.'}
        </div>
      </aside>
    </div>
  );
}
