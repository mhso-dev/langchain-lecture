import { useState, type FormEvent } from 'react';
import type {
  ConflictItem,
  TimeBlockCheckResponse,
  TimeBlockCreate,
  TimeBlockRead,
} from '../types/api';

interface TimeBlockConflictPanelProps {
  blocks: TimeBlockRead[];
  conflicts?: ConflictItem[];
  onCreateBlock: (payload: TimeBlockCreate) => Promise<TimeBlockCheckResponse>;
}

function formatKstTime(isoString: string): string {
  const dt = new Date(isoString);
  return dt.toLocaleTimeString('ko-KR', {
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
    timeZone: 'Asia/Seoul',
  });
}

export function TimeBlockConflictPanel({
  blocks,
  conflicts,
  onCreateBlock,
}: TimeBlockConflictPanelProps) {
  const todayStr = new Date().toISOString().slice(0, 10);
  const [title, setTitle] = useState('');
  const [day, setDay] = useState(todayStr);
  const [startHm, setStartHm] = useState('10:00');
  const [endHm, setEndHm] = useState('11:00');
  const [localConflicts, setLocalConflicts] = useState<ConflictItem[]>([]);
  const visibleConflicts = conflicts ?? localConflicts;

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!title.trim()) return;
    const response = await onCreateBlock({
      title: title.trim(),
      start_at: `${day}T${startHm}:00+09:00`,
      end_at: `${day}T${endHm}:00+09:00`,
      task_id: null,
    });
    setLocalConflicts(response.conflicts);
    setTitle('');
  }

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="mb-1 text-base font-semibold text-slate-900">
        타임블록 스케줄러 & 충돌 탐지 (KST +09:00)
      </h2>
      <p className="mb-3 text-xs text-slate-500">
        끝점 접촉(예: 10:00~11:00 직후 11:00~12:00)은 허용되며, 실제 시간 교집합만 충돌로 경고합니다.
      </p>

      <form onSubmit={handleSubmit} className="mb-4 grid gap-2 sm:grid-cols-12">
        <input
          type="text"
          required
          placeholder="타임블록 제목 (예: 오전 딥워크)"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm sm:col-span-5"
        />
        <input
          type="date"
          required
          value={day}
          onChange={(e) => setDay(e.target.value)}
          className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm sm:col-span-3"
        />
        <input
          type="time"
          required
          value={startHm}
          onChange={(e) => setStartHm(e.target.value)}
          className="rounded-lg border border-slate-300 px-2 py-1.5 text-sm sm:col-span-2"
        />
        <div className="flex gap-1.5 sm:col-span-2">
          <input
            type="time"
            required
            value={endHm}
            onChange={(e) => setEndHm(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-2 py-1.5 text-sm"
          />
          <button
            type="submit"
            className="shrink-0 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            등록
          </button>
        </div>
      </form>

      {visibleConflicts.length > 0 && (
        <div className="mb-3 rounded-xl border border-amber-300 bg-amber-50 p-3 text-xs text-amber-900">
          <p className="mb-1 font-bold">
            시간 충돌 {visibleConflicts.length}건이 감지되었습니다:
          </p>
          <ul className="list-inside list-disc space-y-0.5">
            {visibleConflicts.map((item) => (
              <li key={item.existing_block_id}>
                {item.existing_title} ({formatKstTime(item.existing_start_at)}~
                {formatKstTime(item.existing_end_at)}, {item.overlap_minutes}분 겹침)
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="space-y-1.5">
        {blocks.length === 0 ? (
          <p className="py-3 text-center text-xs text-slate-400">등록된 타임블록이 없습니다.</p>
        ) : (
          blocks.map((blk) => (
            <div
              key={blk.id}
              className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 px-3 py-2 text-xs"
            >
              <span className="font-medium text-slate-800">{blk.title}</span>
              <span className="font-mono text-slate-600">
                {blk.start_at.slice(0, 10)} · {formatKstTime(blk.start_at)} ~{' '}
                {formatKstTime(blk.end_at)}
              </span>
            </div>
          ))
        )}
      </div>
    </section>
  );
}
