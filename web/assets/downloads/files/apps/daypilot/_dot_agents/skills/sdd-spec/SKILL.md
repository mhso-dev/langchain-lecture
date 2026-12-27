---
name: sdd-spec
description: EARS 5대 문법과 명확화 게이트를 적용해 DayPilot 기능의 SDD 3종 문서(spec.md, plan.md, tasks.md)를 작성하거나 갱신할 때 사용합니다.
---

# SDD Spec 작성 스킬 (`sdd-spec`)

코드를 한 줄이라도 작성하기 전에 `specs/SPEC-XXX-<slug>/` 디렉터리 아래에 `spec.md`, `plan.md`, `tasks.md` 3종 정본 문서를 수립합니다.

## 1. 작업 절차
1. `AGENTS.md`의 보편 언어 사전(`Goal`, `Task`, `TimeBlock`, `TaskStatus`, `TaskPriority`, `ConfirmationStatus`)과 불변식을 먼저 확인합니다.
2. `assets/spec_template.md` 템플릿을 기반으로 `spec.md` 초안을 작성합니다.
3. 모호한 정책(예: 임계치, 타임존, 동시성 충돌 코드)은 임의 추측하지 않고 `[NEEDS CLARIFICATION: 질문]` 마커로 표시해 해소 이력을 남깁니다.
4. 요구사항이 확정되면 `plan.md`(데이터 모델·계층 경계·API 표)와 `tasks.md`(검증 명령이 붙은 슬라이스 체크리스트)를 순서대로 작성합니다.

## 2. EARS 5대 요구사항 문법 규칙
모든 기능 요구사항은 아래 5가지 패턴 중 하나로 명확히 기술합니다.
- **Ubiquitous (상시 적용 규칙)**: `시스템은 항상 <응답/불변식>을 보장해야 한다.`
- **When (이벤트 구동)**: `WHEN <트리거 이벤트>가 발생하면, 시스템은 <동작>을 수행해야 한다.`
- **While (상태 구동)**: `WHILE <특정 상태>가 유지되는 동안, 시스템은 <동작>을 유지해야 한다.`
- **If / Unwanted (예외·방어)**: `IF <비정상 조건/위협>이 감지되면, 시스템은 <오류 코드 및 보호 동작>을 반환해야 한다.`
- **Where (선택 기능/모드)**: `WHERE <환경변수/기능 플래그>가 활성화되면, 시스템은 <모드별 동작>을 제공해야 한다.`

## 3. 필수 포함 섹션
- 해소된 명확화 기록(`Resolved Clarifications`)
- 측정 가능한 수용 기준(`Acceptance Criteria`)
- 범위 외 항목(`### Out of Scope`) — 과잉 설계(Gold-Plating) 차단용 필수 섹션
