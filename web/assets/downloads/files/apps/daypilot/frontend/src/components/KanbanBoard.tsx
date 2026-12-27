import { useState, type FormEvent } from 'react';
import { TASK_STATUSES, isTaskPriority } from '../api/guards';
import type { TaskCreate, TaskPriority, TaskRead, TaskStatus } from '../types/api';

interface KanbanBoardProps {
  tasks: TaskRead[];
  onAddTask: (payload: TaskCreate) => Promise<void>;
  onChangeStatus: (taskId: string, nextStatus: TaskStatus) => Promise<void>;
  onBulkClear: (includeUnfinished: boolean) => Promise<void>;
}

const COLUMNS: Array<{ status: TaskStatus; label: string; accent: string }> = [
  { status: 'TODO', label: '대기 (TODO)', accent: 'border-slate-300 bg-slate-50/80' },
  { status: 'IN_PROGRESS', label: '진행 중 (IN_PROGRESS)', accent: 'border-amber-300 bg-amber-50/50' },
  { status: 'DONE', label: '완료 (DONE)', accent: 'border-emerald-300 bg-emerald-50/50' },
];

const PRIORITY_BADGE: Record<TaskPriority, string> = {
  HIGH: 'bg-rose-100 text-rose-700',
  MEDIUM: 'bg-amber-100 text-amber-800',
  LOW: 'bg-slate-200 text-slate-700',
};

export function KanbanBoard({
  tasks,
  onAddTask,
  onChangeStatus,
  onBulkClear,
}: KanbanBoardProps) {
  const [quickTitle, setQuickTitle] = useState('');
  const [priority, setPriority] = useState<TaskPriority>('MEDIUM');

  async function handleQuickAdd(e: FormEvent) {
    e.preventDefault();
    if (!quickTitle.trim()) return;
    await onAddTask({
      title: quickTitle.trim(),
      priority,
      estimated_minutes: 45,
      due_date: null,
      goal_id: null,
    });
    setQuickTitle('');
  }

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-base font-semibold text-slate-900">칸반 보드 ({tasks.length}건)</h2>
          <p className="text-xs text-slate-500">
            미완료 할일이 3건 이상일 때 전체 정리를 요청하면 2단계 일괄 정리 확인 모달이 작동합니다.
          </p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => void onBulkClear(false)}
            className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
          >
            완료 항목만 정리
          </button>
          <button
            type="button"
            onClick={() => void onBulkClear(true)}
            className="rounded-lg border border-rose-300 bg-rose-50 px-3 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-100"
          >
            미완료 포함 일괄 정리 (2단계 확인)
          </button>
        </div>
      </div>

      <form onSubmit={handleQuickAdd} className="mb-4 flex gap-2">
        <input
          type="text"
          placeholder="단일 할일 빠른 추가..."
          value={quickTitle}
          onChange={(e) => setQuickTitle(e.target.value)}
          className="flex-1 rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
        />
        <select
          value={priority}
          onChange={(e) => {
            if (isTaskPriority(e.target.value)) setPriority(e.target.value);
          }}
          className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-medium"
        >
          <option value="HIGH">HIGH</option>
          <option value="MEDIUM">MEDIUM</option>
          <option value="LOW">LOW</option>
        </select>
        <button
          type="submit"
          className="rounded-lg bg-slate-900 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-slate-800"
        >
          할일 추가
        </button>
      </form>

      <div className="grid gap-4 lg:grid-cols-3">
        {COLUMNS.map((col) => {
          const items = tasks.filter((t) => t.status === col.status);
          return (
            <div key={col.status} className={`rounded-xl border p-3 ${col.accent}`}>
              <div className="mb-2.5 flex items-center justify-between">
                <h3 className="text-xs font-bold uppercase tracking-wide text-slate-700">
                  {col.label}
                </h3>
                <span className="rounded-full bg-white px-2 py-0.5 text-xs font-semibold text-slate-600">
                  {items.length}
                </span>
              </div>

              <div className="space-y-2.5">
                {items.length === 0 && (
                  <p className="py-6 text-center text-xs text-slate-400">할일이 없습니다.</p>
                )}
                {items.map((task) => (
                  <article
                    key={task.id}
                    className="rounded-lg border border-slate-200 bg-white p-3 shadow-xs"
                  >
                    <div className="mb-1.5 flex items-center justify-between gap-2">
                      <span
                        className={`rounded px-1.5 py-0.5 text-[10px] font-bold ${PRIORITY_BADGE[task.priority]}`}
                      >
                        {task.priority}
                      </span>
                      <span className="text-[11px] text-slate-500">
                        {task.estimated_minutes}분{task.due_date ? ` · ~${task.due_date}` : ''}
                      </span>
                    </div>
                    <p className="mb-2.5 text-sm font-medium text-slate-800">{task.title}</p>
                    <div className="flex flex-wrap gap-1.5">
                      {TASK_STATUSES
                        .filter((st) => st !== task.status)
                        .map((target) => (
                          <button
                            key={target}
                            type="button"
                            onClick={() => void onChangeStatus(task.id, target)}
                            className="rounded border border-slate-200 bg-slate-50 px-2 py-0.5 text-[11px] font-medium text-slate-600 hover:bg-indigo-50 hover:text-indigo-700"
                          >
                            → {target}
                          </button>
                        ))}
                    </div>
                  </article>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
