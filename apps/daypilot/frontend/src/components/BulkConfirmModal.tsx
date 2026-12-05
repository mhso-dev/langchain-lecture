import { useState } from 'react';
import type { ConfirmationRead } from '../types/api';

interface BulkConfirmModalProps {
  confirmation: ConfirmationRead | null;
  onResolve: (confirmationId: string, decision: 'approve' | 'reject') => Promise<void>;
  onDismiss: () => void;
}

export function BulkConfirmModal({
  confirmation,
  onResolve,
  onDismiss,
}: BulkConfirmModalProps) {
  const [submitting, setSubmitting] = useState(false);

  if (!confirmation) return null;

  async function handleDecision(decision: 'approve' | 'reject') {
    if (!confirmation) return;
    setSubmitting(true);
    try {
      await onResolve(confirmation.id, decision);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
      <div className="w-full max-w-md rounded-2xl border border-rose-200 bg-white p-6 shadow-xl">
        <div className="mb-3 flex items-center justify-between">
          <span className="rounded-full bg-rose-100 px-2.5 py-1 text-xs font-bold text-rose-700">
            파괴적 작업 재확인 ({confirmation.status})
          </span>
          <span className="font-mono text-[11px] text-slate-400">
            ID: {confirmation.id.slice(0, 8)}
          </span>
        </div>

        <h3 className="mb-2 text-base font-bold text-slate-900">
          원자적 일괄 정리 2단계 확인
        </h3>
        <p className="mb-3 text-sm text-slate-600">{confirmation.reason}</p>

        <div className="mb-5 rounded-xl bg-slate-50 p-3 text-xs text-slate-700">
          <p>대상 작업 수: 총 {confirmation.target_count}건</p>
          <p>요청 사용자: {confirmation.user_id}</p>
          <p className="mt-1 text-[11px] text-slate-500">
            승인 시 단일 트랜잭션 내에서 원자적으로 삭제되며, 중복·동시 요청은 409 Conflict로 차단됩니다.
          </p>
        </div>

        <div className="flex justify-end gap-2">
          <button
            type="button"
            disabled={submitting}
            onClick={onDismiss}
            className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-100"
          >
            나중에
          </button>
          <button
            type="button"
            disabled={submitting}
            onClick={() => void handleDecision('reject')}
            className="rounded-lg border border-slate-300 bg-white px-3.5 py-1.5 text-xs font-semibold text-slate-800 hover:bg-slate-100"
          >
            거절 (할일 보존)
          </button>
          <button
            type="button"
            disabled={submitting}
            onClick={() => void handleDecision('approve')}
            className="rounded-lg bg-rose-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-rose-700 disabled:opacity-50"
          >
            승인 및 즉시 삭제
          </button>
        </div>
      </div>
    </div>
  );
}
