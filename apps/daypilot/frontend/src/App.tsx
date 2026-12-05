import { useCallback, useEffect, useRef, useState } from 'react';
import { ApiHttpError, daypilotClient } from './api/client';
import { DailyBriefingDrawer } from './components/DailyBriefingDrawer';
import { GoalDecomposerCard } from './components/GoalDecomposerCard';
import { BulkConfirmModal } from './components/BulkConfirmModal';
import { KanbanBoard } from './components/KanbanBoard';
import { TimeBlockConflictPanel } from './components/TimeBlockConflictPanel';
import type {
  ConfirmationRead,
  ConflictItem,
  GoalDecomposeRequest,
  TaskCreate,
  TaskRead,
  TaskStatus,
  TimeBlockCreate,
  TimeBlockRead,
} from './types/api';

const DEMO_USERS = ['demo-alice', 'demo-bob'] as const;

export function App() {
  const [currentUser, setCurrentUser] = useState<string>('demo-alice');
  const [tasks, setTasks] = useState<TaskRead[]>([]);
  const [blocks, setBlocks] = useState<TimeBlockRead[]>([]);
  const [latestConflicts, setLatestConflicts] = useState<ConflictItem[]>([]);
  const [pendingConfirmation, setPendingConfirmation] = useState<ConfirmationRead | null>(null);
  const [briefingOpen, setBriefingOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [infoMessage, setInfoMessage] = useState<string | null>(null);

  const requestSeqRef = useRef(0);
  const abortControllerRef = useRef<AbortController | null>(null);
  const activeUserRef = useRef(currentUser);
  activeUserRef.current = currentUser;

  const resetUserWorkspaceState = useCallback(() => {
    setTasks([]);
    setBlocks([]);
    setLatestConflicts([]);
    setPendingConfirmation(null);
    setError(null);
    setInfoMessage(null);
    setBriefingOpen(false);
  }, []);

  const reportError = useCallback((err: unknown) => {
    setInfoMessage(null);
    if (err instanceof ApiHttpError) {
      setError(`[HTTP ${err.status}] ${err.message}`);
      return;
    }
    setError(err instanceof Error ? err.message : '요청 처리 중 알 수 없는 오류가 발생했습니다.');
  }, []);

  const refreshWorkspace = useCallback(
    async (userId: string) => {
      abortControllerRef.current?.abort();
      const controller = new AbortController();
      abortControllerRef.current = controller;
      const seq = ++requestSeqRef.current;
      const isStale = () =>
        controller.signal.aborted || seq !== requestSeqRef.current || activeUserRef.current !== userId;

      try {
        const [taskList, blockList] = await Promise.all([
          daypilotClient.listTasks(userId, controller.signal),
          daypilotClient.listTimeBlocks(userId, controller.signal),
        ]);
        if (isStale()) return;
        setTasks(taskList);
        setBlocks(blockList);
      } catch (err) {
        if (isStale() || (err instanceof Error && err.name === 'AbortError')) return;
        reportError(err);
      }
    },
    [reportError],
  );

  useEffect(() => {
    activeUserRef.current = currentUser;
    resetUserWorkspaceState();
    void refreshWorkspace(currentUser);
    return () => {
      abortControllerRef.current?.abort();
    };
  }, [currentUser, refreshWorkspace, resetUserWorkspaceState]);

  function handleSelectUser(nextUser: string) {
    if (nextUser === currentUser) return;
    activeUserRef.current = nextUser;
    abortControllerRef.current?.abort();
    requestSeqRef.current += 1;
    resetUserWorkspaceState();
    setCurrentUser(nextUser);
  }

  async function handleDecompose(payload: GoalDecomposeRequest) {
    const requestUser = currentUser;
    try {
      const res = await daypilotClient.decomposeGoal(requestUser, payload);
      if (activeUserRef.current !== requestUser) return res;
      await refreshWorkspace(requestUser);
      if (activeUserRef.current === requestUser) {
        setError(null);
        setInfoMessage(`'${res.goal_title}' 목표가 ${res.tasks.length}개의 세부 할일로 분해되었습니다.`);
      }
      return res;
    } catch (err) {
      if (activeUserRef.current === requestUser) reportError(err);
      throw err;
    }
  }

  async function handleAddTask(payload: TaskCreate) {
    const requestUser = currentUser;
    try {
      await daypilotClient.createTask(requestUser, payload);
      if (activeUserRef.current === requestUser) await refreshWorkspace(requestUser);
    } catch (err) {
      if (activeUserRef.current === requestUser) reportError(err);
    }
  }

  async function handleChangeStatus(taskId: string, nextStatus: TaskStatus) {
    const requestUser = currentUser;
    try {
      await daypilotClient.updateTaskStatus(requestUser, taskId, { status: nextStatus });
      if (activeUserRef.current === requestUser) await refreshWorkspace(requestUser);
    } catch (err) {
      if (activeUserRef.current === requestUser) reportError(err);
    }
  }

  async function handleBulkClear(includeUnfinished: boolean) {
    const requestUser = currentUser;
    try {
      const res = await daypilotClient.bulkClearTasks(requestUser, {
        include_unfinished: includeUnfinished,
        reason: includeUnfinished ? '대시보드 미완료 포함 일괄 정리 요청' : '완료 항목 정리',
      });
      if (activeUserRef.current !== requestUser) return;
      if (res.requires_confirmation && res.confirmation) {
        setPendingConfirmation(res.confirmation);
      } else {
        setError(null);
        setInfoMessage(`총 ${res.deleted_count}건의 할일을 정리했습니다.`);
        await refreshWorkspace(requestUser);
      }
    } catch (err) {
      if (activeUserRef.current === requestUser) reportError(err);
    }
  }

  async function handleResolveConfirmation(confirmationId: string, decision: 'approve' | 'reject') {
    const requestUser = currentUser;
    try {
      const resolved = await daypilotClient.resolveConfirmation(requestUser, confirmationId, { decision });
      if (activeUserRef.current !== requestUser) return;
      setPendingConfirmation(null);
      setError(null);
      setInfoMessage(`승인 요청 처리 완료: ${resolved.status}`);
      await refreshWorkspace(requestUser);
    } catch (err) {
      if (activeUserRef.current === requestUser) reportError(err);
    }
  }

  async function handleCreateBlock(payload: TimeBlockCreate) {
    const requestUser = currentUser;
    try {
      const res = await daypilotClient.createTimeBlock(requestUser, payload);
      if (activeUserRef.current === requestUser) {
        setLatestConflicts(res.conflicts);
        await refreshWorkspace(requestUser);
      }
      return res;
    } catch (err) {
      if (activeUserRef.current === requestUser) reportError(err);
      throw err;
    }
  }

  const banner = error
    ? { kind: 'error' as const, text: error }
    : infoMessage
      ? { kind: 'info' as const, text: infoMessage }
      : null;

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3.5">
          <div className="flex items-center gap-2.5">
            <span className="rounded-lg bg-indigo-600 px-2.5 py-1 text-xs font-extrabold text-white">
              DayPilot
            </span>
            <div>
              <h1 className="text-sm font-bold text-slate-900">
                AI 스마트 할일·일정 분해 & 데일리 브리핑 비서
              </h1>
              <p className="text-[11px] text-slate-500">
                Unit 12 레퍼런스 워크스페이스 · 멀티테넌트 격리 & 원자적 동시성 제어 내장
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <div className="flex rounded-lg border border-slate-200 bg-slate-100 p-0.5">
              {DEMO_USERS.map((u) => (
                <button
                  key={u}
                  type="button"
                  onClick={() => handleSelectUser(u)}
                  className={`rounded-md px-3 py-1 text-xs font-semibold transition ${
                    currentUser === u
                      ? 'bg-white text-indigo-700 shadow-xs'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  {u}
                </button>
              ))}
            </div>

            <button
              type="button"
              onClick={() => setBriefingOpen(true)}
              className="rounded-lg bg-slate-900 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-slate-800"
            >
              실시간 데일리 브리핑
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl space-y-5 px-4 py-6">
        {banner && (
          <div
            className={`flex items-center justify-between rounded-xl border px-4 py-2.5 text-xs font-medium ${
              banner.kind === 'error'
                ? 'border-rose-300 bg-rose-50 text-rose-800'
                : 'border-indigo-200 bg-indigo-50 text-indigo-800'
            }`}
          >
            <span>{banner.text}</span>
            <button
              type="button"
              onClick={() => {
                setError(null);
                setInfoMessage(null);
              }}
              className="ml-4 underline"
            >
              닫기
            </button>
          </div>
        )}

        <GoalDecomposerCard key={`goal-${currentUser}`} onDecompose={handleDecompose} />
        <TimeBlockConflictPanel
          key={`block-${currentUser}`}
          blocks={blocks}
          conflicts={latestConflicts}
          onCreateBlock={handleCreateBlock}
        />
        <KanbanBoard
          key={`kanban-${currentUser}`}
          tasks={tasks}
          onAddTask={handleAddTask}
          onChangeStatus={handleChangeStatus}
          onBulkClear={handleBulkClear}
        />
      </main>

      <BulkConfirmModal
        confirmation={pendingConfirmation}
        onResolve={handleResolveConfirmation}
        onDismiss={() => setPendingConfirmation(null)}
      />

      <DailyBriefingDrawer
        key={currentUser}
        open={briefingOpen}
        userId={currentUser}
        onClose={() => setBriefingOpen(false)}
        onError={(msg) => {
          setInfoMessage(null);
          setError(msg);
        }}
      />
    </div>
  );
}
