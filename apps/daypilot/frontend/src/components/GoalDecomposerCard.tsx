import { useState, type FormEvent } from 'react';
import type { GoalDecomposeRequest, GoalDecomposeResponse } from '../types/api';

interface GoalDecomposerCardProps {
  onDecompose: (payload: GoalDecomposeRequest) => Promise<GoalDecomposeResponse>;
}

export function GoalDecomposerCard({ onDecompose }: GoalDecomposerCardProps) {
  const defaultTarget = new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10);
  const [goalTitle, setGoalTitle] = useState('');
  const [targetDate, setTargetDate] = useState(defaultTarget);
  const [focusHours, setFocusHours] = useState(4);
  const [loading, setLoading] = useState(false);
  const [lastResult, setLastResult] = useState<GoalDecomposeResponse | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!goalTitle.trim()) return;
    setLoading(true);
    try {
      const res = await onDecompose({
        goal_title: goalTitle.trim(),
        target_date: targetDate,
        daily_focus_hours: focusHours,
      });
      setLastResult(res);
      setGoalTitle('');
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-3 flex items-center justify-between">
        <div>
          <h2 className="text-base font-semibold text-slate-900">AI 목표 자동 분해 플래너</h2>
          <p className="text-xs text-slate-500">
            상위 목표(Goal)를 마감일 이내의 실행 가능한 세부 할일(Task)로 분해합니다.
          </p>
        </div>
        {lastResult && (
          <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-medium text-indigo-700">
            모드: {lastResult.agent_mode} · {lastResult.tasks.length}건 생성됨
          </span>
        )}
      </div>

      <form onSubmit={handleSubmit} className="grid gap-3 md:grid-cols-12">
        <div className="md:col-span-6">
          <label className="mb-1 block text-xs font-medium text-slate-700">목표 제목</label>
          <input
            type="text"
            required
            minLength={2}
            placeholder="예: 사내 RAG 챗봇 MVP 아키텍처 검증 및 발표"
            value={goalTitle}
            onChange={(e) => setGoalTitle(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
          />
        </div>
        <div className="md:col-span-3">
          <label className="mb-1 block text-xs font-medium text-slate-700">목표 마감일</label>
          <input
            type="date"
            required
            value={targetDate}
            onChange={(e) => setTargetDate(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
          />
        </div>
        <div className="md:col-span-3 flex items-end gap-2">
          <div className="w-24">
            <label className="mb-1 block text-xs font-medium text-slate-700">집중(시간/일)</label>
            <input
              type="number"
              min={0.5}
              max={16}
              step={0.5}
              value={focusHours}
              onChange={(e) => setFocusHours(Number(e.target.value))}
              className="w-full rounded-lg border border-slate-300 px-2.5 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="flex-1 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            {loading ? '분해 중...' : '분해 실행'}
          </button>
        </div>
      </form>
    </section>
  );
}
