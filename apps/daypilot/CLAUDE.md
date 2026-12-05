@AGENTS.md

# Claude Code 전용 빠른 운영 가이드

위 `@AGENTS.md` 헌법(SSOT)이 최우선 적용됩니다. Claude Code 세션에서는 아래 표준 명령과 단축키를 활용하십시오.

## 1. 권장 실행 명령어
- **일상 구현 세션**:
  ```bash
  claude --model sonnet --effort medium
  ```
- **설계 · 동시성 · 보안 감사 세션**:
  ```bash
  claude --model opus --effort high
  ```
- **격리된 Git Worktree 병렬 작업**:
  ```bash
  claude -w feat-timeblock
  ```

## 2. 핵심 워크플로 단축키 및 슬래시 명령
- `Shift+Tab`: **Plan Mode** 전환 — `specs/SPEC-XXX/` 명세 검토 및 다중 파일 수정 전 설계 합의에 사용합니다.
- `/sdd-spec` · `/fullstack-contract-sync`: `.claude/skills/`에 등록된 프로젝트 표준 스킬을 호출합니다.
- `qa-security-auditor` 서브에이전트 호출: 구현 완료 후 파일 편집 도구 없이(`Read, Grep, Glob, Bash`) 독립 보안·품질 감사를 수행합니다. 편집 도구 분리는 역할 규약이며, `Bash`가 남아 있으므로 OS 수준 읽기 전용은 아닙니다.
