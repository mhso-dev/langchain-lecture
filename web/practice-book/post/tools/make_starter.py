"""완성본(solution/)에서 학생용 뼈대(starter/)를 만듭니다.

실행 (저장소 루트에서):
    uv run python web/practice-book/post/tools/make_starter.py            # 전체 단원
    uv run python web/practice-book/post/tools/make_starter.py unit-07    # 한 단원만

방법: solution의 파이썬 파일을 ast로 읽어, tools/starter_specs.py에 적힌 함수의 본문(독스트링 뒤)을
'힌트 주석 + raise NotImplementedError'로 바꿉니다. 함수 이름·인자·독스트링은 그대로 남습니다.
뼈대와 완성본이 같은 원본에서 나오므로 두 폴더의 함수 목록이 어긋나지 않습니다.
"""

from __future__ import annotations

import ast
import py_compile
import shutil
import sys
from pathlib import Path

POST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from starter_specs import SPECS  # noqa: E402


def _find(tree: ast.AST, qualname: str) -> ast.FunctionDef | ast.AsyncFunctionDef:
    node: ast.AST = tree
    for part in qualname.split("."):
        for child in ast.walk(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and child.name == part and child is not node:
                node = child
                break
        else:
            raise KeyError(f"함수를 찾지 못했습니다: {qualname} ({part})")
    assert isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)), qualname
    return node


def blank_functions(source: str, entries: list[dict]) -> str:
    tree = ast.parse(source)
    lines = source.splitlines()
    spans = []
    for entry in entries:
        fn = _find(tree, entry["func"])
        body = fn.body
        has_doc = isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
            and isinstance(body[0].value.value, str)
        first = body[1] if has_doc and len(body) > 1 else body[0]
        start = (body[0].end_lineno + 1) if has_doc else first.lineno
        indent = " " * (fn.col_offset + 4)
        label = f"{entry['stage']} · {entry['func'].split('.')[-1]}"
        new = [f"{indent}# TODO({entry['stage']}): {entry['hint'][0]}"]
        new += [f"{indent}#   {h}" for h in entry["hint"][1:]]
        new.append(f'{indent}raise NotImplementedError("{label} 을(를) 구현하세요")')
        new += [f"{indent}{line}" for line in entry.get("tail", [])]  # 제너레이터 함수는 yield가 남아 있어야 합니다
        spans.append((start, fn.end_lineno, new))
    for start, end, new in sorted(spans, reverse=True):
        lines[start - 1:end] = new
    return "\n".join(lines) + "\n"


def build_unit(unit: str) -> None:
    spec = SPECS[unit]
    src_dir, dst_dir = POST / unit / "solution", POST / unit / "starter"
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    dst_dir.mkdir(parents=True)
    for rel in spec.get("copy", []):
        target = dst_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if (src_dir / rel).is_dir():
            shutil.copytree(src_dir / rel, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
        else:
            shutil.copy2(src_dir / rel, target)
    todo_count = 0
    for rel, entries in spec.get("blank", {}).items():
        text = (src_dir / rel).read_text(encoding="utf-8")
        for old, new in spec.get("replace", {}).get(rel, []):
            assert text.count(old) == 1, (unit, rel, old[:60], text.count(old))
            text = text.replace(old, new)
        text = blank_functions(text, entries)
        target = dst_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        py_compile.compile(str(target), doraise=True)
        todo_count += len(entries)
    for rel, pairs in spec.get("patch", {}).items():  # 파이썬이 아닌 파일의 빈칸(문자열 치환)
        text = (src_dir / rel).read_text(encoding="utf-8")
        for old, new in pairs:
            assert text.count(old) == 1, (unit, rel, old[:60], text.count(old))
            text = text.replace(old, new)
        target = dst_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        todo_count += len(pairs)
    for rel, text in spec.get("write", {}).items():
        target = dst_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text.lstrip("\n"), encoding="utf-8")
    for script in dst_dir.rglob("*.sh"):
        script.chmod(0o755)
    for cache in dst_dir.rglob("__pycache__"):
        shutil.rmtree(cache)
    files = sorted(p.relative_to(dst_dir).as_posix() for p in dst_dir.rglob("*") if p.is_file())
    print(f"{unit}: starter 파일 {len(files)}개 · 구현할 함수 {todo_count}개")
    for f in files:
        print(f"   {f}")


if __name__ == "__main__":
    for name in (sys.argv[1:] or list(SPECS)):
        build_unit(name)
