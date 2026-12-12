"""Unit 10B 별책 미션 · 자막 검수 Deep Agent — ② 작업 공간 계층 (해설용 완성본)

에이전트가 일하는 '가상 파일 시스템'을 꾸립니다. 경로 이름에 따라 저장되는 곳이 다릅니다.

    /workspace/…   →  FilesystemBackend   디스크의 작업 폴더(root). 원본·보고서·수정본·스킬
    /memories/…    →  StoreBackend        세션이 바뀌어도 남는 운영 지침(AGENTS.md)
    그 밖(/notes/…) →  StateBackend        이 대화(스레드)의 상태 안에만 있는 임시 메모. 디스크에 생기지 않습니다

    S4  작업 공간 · 합성 백엔드 · 권한     prepare_workspace · build_store · build_backend · build_permissions · to_disk

권한은 두 가지를 막습니다. ① 원본·스킬·운영 지침에 **쓰기**, ② 원본 자막 CSV를 내장 파일 도구로 **읽기**.
②는 실제 모델을 붙이면서 넣은 가드입니다. 모델이 "원본을 직접 열어 보지 마라"는 지시를 늘 지킨다고 믿을 수 없기 때문입니다.
원본 CSV에는 연락처 원문이 들어 있어서, read_file·grep으로 열면 그 원문이 모델에게 보내는 대화에 그대로 들어갑니다.
원본은 우리 도구(check_subtitles · scan_contacts)로만 봅니다. 두 도구는 큐 번호와 가린 값만 돌려줍니다.

단계(S4)가 이 파일에 있습니다. 학생용 뼈대는 ../starter/qc_workspace.py 에 있습니다.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from deepagents import FilesystemPermission
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data
from langgraph.store.memory import InMemoryStore

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE.parents[1] / "data"  # web/practice-book/post/data
MEMORY_NS = ("memories",)
WORK_DIRS = ("incoming", "reports", "fixed", "skills/subtitle-qc")
PROTECTED = ("/workspace/incoming/**", "/workspace/skills/**", "/memories/**")  # 쓰기 금지
RAW_SOURCES = ("/workspace/incoming/*.csv",)  # 읽기도 금지(내장 파일 도구로는). 규정 문서(.md)는 읽을 수 있습니다


def prepare_workspace(root: Path) -> Path:
    """작업 폴더를 처음 상태로 만듭니다: 폴더 4개를 새로 만들고 원본 자막·규정·스킬 문서를 복사합니다.

    incoming/ep12_rough.csv · incoming/subtitle_style_guide.md · skills/subtitle-qc/SKILL.md 가 생기고,
    reports/ 와 fixed/ 는 비어 있어야 합니다(이전 실행의 결과가 남아 있으면 지웁니다).
    """
    root = Path(root)
    if root.exists():
        shutil.rmtree(root)
    for name in WORK_DIRS:
        (root / name).mkdir(parents=True)
    shutil.copy2(DATA_DIR / "subtitles" / "ep12_rough.csv", root / "incoming" / "ep12_rough.csv")
    shutil.copy2(DATA_DIR / "policy" / "subtitle_style_guide.md", root / "incoming" / "subtitle_style_guide.md")
    shutil.copy2(HERE / "skills" / "subtitle-qc" / "SKILL.md", root / "skills" / "subtitle-qc" / "SKILL.md")
    return root


def build_store() -> InMemoryStore:
    """운영 지침(AGENTS.md)을 넣은 저장소. 키는 "/AGENTS.md", 이름 공간은 MEMORY_NS 입니다."""
    store = InMemoryStore()
    store.put(MEMORY_NS, "/AGENTS.md", create_file_data((HERE / "AGENTS.md").read_text(encoding="utf-8")))
    return store


def build_backend(root: Path, store: InMemoryStore) -> CompositeBackend:
    """경로 이름으로 저장소를 고르는 합성 백엔드."""
    return CompositeBackend(
        default=StateBackend(),
        routes={
            "/workspace/": FilesystemBackend(root_dir=Path(root), virtual_mode=True),
            "/memories/": StoreBackend(namespace=lambda runtime: MEMORY_NS, store=store),
        },
    )


def build_permissions() -> list[FilesystemPermission]:
    """권한 규칙 2개. 주 에이전트와 서브에이전트의 내장 파일 도구에 모두 적용됩니다.

    ① 원본·스킬·운영 지침은 쓰기 금지 (write_file · edit_file · delete)
    ② 원본 자막 CSV는 읽기 금지 (read_file은 거부되고, ls · glob · grep 결과에서도 빠집니다)
    """
    return [FilesystemPermission(operations=["write"], paths=list(PROTECTED), mode="deny"),
            FilesystemPermission(operations=["read"], paths=list(RAW_SOURCES), mode="deny")]


def to_disk(root: Path, virtual_path: str) -> Path:
    """가상 경로("/workspace/…")를 디스크 경로로 바꿉니다. 작업 폴더 밖을 가리키면 ValueError.

    직접 만든 도구는 백엔드의 권한 검사를 거치지 않습니다. 그래서 도구 안에서 경로를 스스로 확인해야 합니다.
    """
    if not virtual_path.startswith("/workspace/"):
        raise ValueError(f"/workspace/ 아래의 경로만 쓸 수 있습니다: {virtual_path}")
    base = Path(root).resolve()
    target = (base / virtual_path[len("/workspace/"):]).resolve()
    if base != target and base not in target.parents:
        raise ValueError(f"작업 폴더 밖의 경로입니다: {virtual_path}")
    return target


def disk_files(root: Path) -> list[str]:
    """작업 폴더에 실제로 있는 파일(가상 경로 표기). 제공 함수."""
    return sorted("/workspace/" + p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file())
