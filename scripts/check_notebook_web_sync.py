#!/usr/bin/env python3
"""노트북 ↔ 웹 교재 동기화 · 복잡도 감사기 (V12 Wave 0 · 모든 Wave 완료 판정용)

사용법
    uv run python scripts/check_notebook_web_sync.py --summary
    uv run python scripts/check_notebook_web_sync.py --unit unit-07
    uv run python scripts/check_notebook_web_sync.py --unit unit-05 --check parity,asserts
    uv run python scripts/check_notebook_web_sync.py --json > audit.json

점검 항목 (--check 로 골라 실행, 기본 all)
  cells   ① 셀 길이 감사: 50줄 초과 / 60줄 이상 코드 셀을 코드형·데이터형(리터럴 위주)으로 구분해 나열 (+ 50줄 초과 마크다운 셀)
  parity  ② HTML ↔ 노트북 정합성: <pre><code> 블록(code-hl 태그 제거 · HTML 엔티티 해제)과 짝 노트북(badge-nb) 코드 셀 대조
            - 웹 미수록 대형 셀(≥50줄 코드 셀이 HTML에 사실상 없음)
            - 숨김 정의 참조(HTML 코드가 쓰는 이름이 웹 Python 코드에 미수록된 노트북 셀에서만 정의됨)
            - .nb-output-pre 출력 블록이 비었거나, 짝 노트북 셀에 출력이 없는데 HTML에 출력이 있는 경우
  html    ③ HTML 구조 무결성: div/section/main/article/aside/header/footer/pre/table/details 열고 닫기 균형·중첩,
            <footer class="lesson-footer" id="lesson-footer">가 <main> 안에 있는지
  asserts ④ 실제 LLM을 호출하는 셀의 하드 assert
  fakes   ⑤ Unit 02~15 완성본·학생본·도전본 코드 셀의 대역 모델 사용

종료 코드: 기본 0. --strict 를 주면 html 구조 오류 · 대역 모델 사용 또는 P0급(웹 미수록 ≥60줄 셀 · 숨김 정의) 이슈가 있을 때 1.
"""

from __future__ import annotations

import argparse
import ast
import builtins
import html as html_lib
import io
import json
import re
import sys
import tokenize
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"
WEB_DIR = ROOT / "web"

OVER_LINES = 50  # "50줄 초과" 기준
WALL_LINES = 60  # "60줄 이상" 벽 셀 기준
SHOWN_RATIO = 0.15  # 셀 줄의 15% 이상이 HTML에 있으면 "수록(발췌 포함)"으로 봄
BLOCK_MATCH_RATIO = 0.5  # HTML 블록 줄의 50% 이상이 한 셀과 겹치면 그 셀의 블록으로 봄
BLOCK_TAGS = ("div", "section", "main", "article", "aside", "header", "footer", "pre", "table", "details")
FAKE_MODEL_RE = re.compile(
    r"\b(?:[A-Za-z0-9_]*Fake\w*ChatModel[A-Za-z0-9_]*|RuleChatModel|\w*Scripted\w*Model|"
    r"Deterministic\w*Model|scripted\s*\(|fake_reflector|force_mock\s*=\s*True|"
    r"langchain_lecture\.fakes|from\s+langchain_lecture\s+import\s+fakes|"
    r"""(?:DAYPILOT|CARE)_AGENT_MODE["']?\s*(?:\]|,)?\s*=?\s*["']?deterministic\b)"""
)
LIVE_MODEL_CTOR_RE = re.compile(r"\b(ChatOpenAI|AsyncOpenAI|OpenAI|init_chat_model|ChatAnthropic|AzureChatOpenAI)\s*\(")
LIVE_CALL_RE = re.compile(r"\b(responses\.(create|parse)|chat\.completions\.create|make_llm_groundedness_evaluator)\b")
BUILTIN_NAMES = set(dir(builtins)) | {"self", "cls", "display", "get_ipython", "__name__", "__file__"}


# ---------------------------------------------------------------------------
# 공통 유틸
# ---------------------------------------------------------------------------


def rel(p: Path) -> str:
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def norm_lines(text: str) -> list[str]:
    """비교용 정규화: 앞뒤 공백 제거, 빈 줄 제거."""
    return [ln.strip() for ln in text.splitlines() if ln.strip()]


def unit_of_path(path: str) -> str | None:
    if "appendix-c/" in path:
        return "appendix-c"
    if "appendix/" in path:
        return "appendix"
    m = re.search(r"(unit-\d+b?)", path)
    return m.group(1) if m else None


def load_notebook(path: Path) -> list[dict[str, Any]]:
    nb = json.loads(path.read_text(encoding="utf-8"))
    cells = []
    for idx, c in enumerate(nb.get("cells", [])):
        src = "".join(c.get("source", []))
        cells.append(
            {
                "idx": idx,
                "type": c.get("cell_type"),
                "src": src,
                "lines": len(src.splitlines()),
                "outputs": c.get("outputs", []) if c.get("cell_type") == "code" else [],
            }
        )
    return cells


def iter_notebooks(unit: str | None) -> list[Path]:
    app_nb_dir = ROOT / "appendix" / "notebooks"
    if unit == "appendix":
        return sorted(app_nb_dir.glob("*.ipynb")) if app_nb_dir.exists() else []
    if unit:
        return sorted(NB_DIR.glob(f"{unit}/*.ipynb"))
    nbs = sorted(NB_DIR.glob("unit-*/*.ipynb"))
    nbs.extend(sorted(NB_DIR.glob("appendix-c/*.ipynb")))
    if app_nb_dir.exists():
        nbs.extend(sorted(app_nb_dir.glob("*.ipynb")))
    return nbs


# ---------------------------------------------------------------------------
# ① 셀 길이 감사
# ---------------------------------------------------------------------------

_LITERAL_NODES = (ast.Dict, ast.List, ast.Tuple, ast.Set, ast.Constant, ast.JoinedStr)


def _is_literalish(node: ast.AST) -> bool:
    """리터럴(또는 리터럴만 담은 컨테이너·문자열 연결)인지."""
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.JoinedStr):
        return True
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return all(_is_literalish(e) for e in node.elts)
    if isinstance(node, ast.Dict):
        return all((k is None or _is_literalish(k)) and _is_literalish(v) for k, v in zip(node.keys, node.values))
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return _is_literalish(node.left) and _is_literalish(node.right)
    return False


def classify_code_cell(src: str) -> tuple[str, float]:
    """코드 셀을 'data'(리터럴 ≥60%) · 'mixed'(리터럴 35~60% → data/ JSON 이관 후보) · 'code'로 분류합니다."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return "code", 0.0
    total = max(1, len(src.splitlines()))
    data_lines = 0
    for node in tree.body:
        value = getattr(node, "value", None)
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and value is not None and _is_literalish(value):
            data_lines += (node.end_lineno or node.lineno) - node.lineno + 1
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            # store.put(..., {...}) 처럼 리터럴 인자만 넘기는 시드 적재 호출
            call = node.value
            if call.args and all(_is_literalish(a) for a in call.args) and all(_is_literalish(k.value) for k in call.keywords):
                data_lines += (node.end_lineno or node.lineno) - node.lineno + 1
    ratio = data_lines / total
    kind = "data" if ratio >= 0.6 else ("mixed" if ratio >= 0.35 else "code")
    return kind, round(ratio, 2)


def audit_cells(notebooks: list[Path]) -> dict[str, Any]:
    rows = []
    md_rows = []
    for nb_path in notebooks:
        for c in load_notebook(nb_path):
            if c["type"] == "code" and c["lines"] > OVER_LINES:
                kind, ratio = classify_code_cell(c["src"])
                rows.append(
                    {
                        "notebook": rel(nb_path),
                        "cell": c["idx"],
                        "lines": c["lines"],
                        "kind": kind,
                        "literal_ratio": ratio,
                        "ge60": c["lines"] >= WALL_LINES,
                        "ge100": c["lines"] >= 100,
                        "first_line": c["src"].splitlines()[0][:90] if c["src"] else "",
                    }
                )
            elif c["type"] == "markdown" and c["lines"] > OVER_LINES:
                md_rows.append({"notebook": rel(nb_path), "cell": c["idx"], "lines": c["lines"]})
    rows.sort(key=lambda r: (-r["lines"], r["notebook"]))
    return {
        "code_over50": rows,
        "markdown_over50": md_rows,
        "counts": {
            "code_over50": len(rows),
            "code_ge60": sum(r["ge60"] for r in rows),
            "code_ge100": sum(r["ge100"] for r in rows),
            "data_ge60": sum(r["ge60"] and r["kind"] == "data" for r in rows),
            "mixed_ge60": sum(r["ge60"] and r["kind"] == "mixed" for r in rows),
            "markdown_over50": len(md_rows),
        },
    }


# ---------------------------------------------------------------------------
# HTML 파싱: 코드 블록 · 출력 블록 · 구조 검사
# ---------------------------------------------------------------------------

_PRE_RE = re.compile(r"<pre(?P<attrs>[^>]*)>(?P<body>.*?)</pre>", re.S | re.I)
_HEADER_RE = re.compile(r'<div class="code-block-header"[^>]*>\s*<span>(?P<h>.*?)</span>', re.S)
_IO_OUTPUT_RE = re.compile(r'<div class="io-panel-header output">(?:(?!</div>).)*</div>\s*<div class="io-panel-body">\s*$', re.S)
_NON_PYTHON_RE = re.compile(
    r"terminal|bash|shell|ya?ml|json|toml|dockerfile|sql|cypher|nginx|javascript|typescript|tsx|html|markdown|env|출력|output",
    re.I,
)
_TAG_RE = re.compile(r"<[^>]+>")
_BADGE_NB_RE = re.compile(r'class="badge badge-nb"[^>]*>[^<]*?((?:appendix/)?notebooks/[^<\s]+?\.ipynb)\s*<')


def html_to_code_text(fragment: str) -> str:
    """<pre> 안쪽 HTML을 순수 코드 텍스트로: <code>/<span class="code-hl"> 등 태그 제거 → 엔티티 해제."""
    return html_lib.unescape(_TAG_RE.sub("", fragment))


@dataclass
class HtmlBlock:
    kind: str  # "code" (Python) | "yaml" | "output" | "other"
    header: str
    text: str
    start: int  # 문자 오프셋(순서 비교용)
    line_no: int


def _block_kind(attrs: str, header: str, text: str, prefix: str) -> str:
    if "nb-output-pre" in attrs:
        return "output"
    if _IO_OUTPUT_RE.search(prefix):
        return "other"
    if re.match(r"python\b", header, re.I):
        return "code"
    if re.match(r"ya?ml\b", header, re.I):
        return "yaml"
    if _NON_PYTHON_RE.search(header):
        return "other"
    if not header:
        # 제목 없는 풀이와 터미널 명령·출력·의사코드를 구분한다.
        try:
            ast.parse(text.strip())
        except SyntaxError:
            return "other"
    return "code"


def parse_html_blocks(page_html: str) -> list[HtmlBlock]:
    blocks: list[HtmlBlock] = []
    previous_end = 0
    for m in _PRE_RE.finditer(page_html):
        attrs = m.group("attrs") or ""
        text = html_to_code_text(m.group("body"))
        prefix = page_html[previous_end:m.start()]
        previous_end = m.end()
        headers = _HEADER_RE.findall(prefix)
        header = html_to_code_text(headers[-1]).strip() if headers else ""
        kind = _block_kind(attrs, header, text, prefix)
        blocks.append(HtmlBlock(kind=kind, header=header, text=text, start=m.start(), line_no=page_html.count("\n", 0, m.start()) + 1))
    return blocks


class _StructParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, int]] = []
        self.errors: list[str] = []
        self.footer_found = False
        self.footer_in_main = False
        self.counts: Counter[str] = Counter()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in BLOCK_TAGS:
            return
        self.counts[f"open:{tag}"] += 1
        line = self.getpos()[0]
        if tag == "footer":
            a = dict(attrs)
            if a.get("id") == "lesson-footer" and "lesson-footer" in (a.get("class") or ""):
                self.footer_found = True
                self.footer_in_main = any(t == "main" for t, _ in self.stack)
        self.stack.append((tag, line))

    def handle_endtag(self, tag: str) -> None:
        if tag not in BLOCK_TAGS:
            return
        self.counts[f"close:{tag}"] += 1
        line = self.getpos()[0]
        if not self.stack:
            self.errors.append(f"L{line}: 여는 태그 없이 </{tag}>")
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
            return
        # 중첩 오류: 스택 안쪽에 같은 태그가 있으면 그 사이 태그들이 안 닫힌 것
        names = [t for t, _ in self.stack]
        if tag in names:
            while self.stack and self.stack[-1][0] != tag:
                t, ln = self.stack.pop()
                self.errors.append(f"L{ln}: <{t}>가 닫히지 않은 채 </{tag}>(L{line})를 만남")
            self.stack.pop()
        else:
            self.errors.append(f"L{line}: 짝이 없는 </{tag}> (현재 열린 태그: <{self.stack[-1][0]}> L{self.stack[-1][1]})")


_FRAGMENT_SUFFIXES = (".body.html", ".head.html", ".tail.html")


def classify_html_scope(page: Path) -> str:
    """HTML 파일을 main(본교재) · practice_book(별책 본문) · fragment(별책 조각) 스코프로 분류."""
    rel_p = page.relative_to(WEB_DIR).as_posix()
    if rel_p.startswith("practice-book/"):
        if rel_p.endswith(_FRAGMENT_SUFFIXES):
            return "fragment"
        return "practice_book"
    return "main"


def audit_html_structure(page: Path, *, scope: str | None = None) -> dict[str, Any]:
    page_scope = scope or classify_html_scope(page)
    raw = page.read_text(encoding="utf-8")
    cleaned = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    cleaned = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), cleaned, flags=re.S | re.I)
    p = _StructParser()
    p.feed(cleaned)
    p.close()
    errors = list(p.errors)
    for t, ln in p.stack:
        errors.append(f"L{ln}: <{t}>가 문서 끝까지 닫히지 않음")
    balance = {t: p.counts[f"open:{t}"] - p.counts[f"close:{t}"] for t in BLOCK_TAGS if p.counts[f"open:{t}"] or p.counts[f"close:{t}"]}
    has_main = p.counts["open:main"] > 0
    if page_scope == "main":
        if page == WEB_DIR / "roadmap.html":
            # OT 발표 자료에는 강의 이동 푸터 대신 주차별 슬라이드와 내비게이션이 있다.
            if not has_main or cleaned.count('<section class="week ') != 24 or '<nav' not in cleaned:
                errors.append("로드맵 본문·24주차 슬라이드·탐색 메뉴 확인 필요")
        elif has_main and not p.footer_found:
            errors.append('lesson-footer 없음: <footer class="lesson-footer" id="lesson-footer">를 찾지 못함')
        elif p.footer_found and not p.footer_in_main:
            errors.append("lesson-footer가 <main> 바깥에 있음")
    return {"page": rel(page), "scope": page_scope, "errors": errors, "unbalanced": {k: v for k, v in balance.items() if v}}


# ---------------------------------------------------------------------------
# ② HTML ↔ 노트북 정합성
# ---------------------------------------------------------------------------

_DEF_PATTERNS = [
    re.compile(r"^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)", re.M),
    re.compile(r"^\s*class\s+([A-Za-z_]\w*)", re.M),
    re.compile(r"^\s*for\s+([A-Za-z_][\w\s,()]*)\s+in\b", re.M),
    re.compile(r"\bas\s+([A-Za-z_]\w*)"),
    re.compile(r"^\s*import\s+([\w., ]+)", re.M),
    re.compile(r"^\s*from\s+[\w.]+\s+import\s+\(?([\w, \n]+)\)?", re.M),
    re.compile(r"\b([A-Za-z_]\w*)\s*:="),
]
_ASSIGN_RE = re.compile(r"^\s*([A-Za-z_][\w\s,\[\]()*]*?)\s*(?::[^=\n]+)?=(?!=)", re.M)


def names_defined_in_text(text: str) -> set[str]:
    """HTML 코드 텍스트(발췌라 문법이 깨졌을 수 있음)에서 정의된 이름을 관대하게 뽑습니다."""
    names: set[str] = set()
    try:
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                names.add(node.name)
                names.update(a.arg for a in node.args.args + node.args.kwonlyargs) if not isinstance(node, ast.ClassDef) else None
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                names.add(node.id)
            elif isinstance(node, ast.alias):
                names.add((node.asname or node.name).split(".")[0])
            elif isinstance(node, ast.arg):
                names.add(node.arg)
        return names
    except SyntaxError:
        pass
    for pat in _DEF_PATTERNS:
        for m in pat.finditer(text):
            for part in re.split(r"[\s,()]+", m.group(1)):
                if part and part.isidentifier():
                    names.add(part.split(".")[0])
    for m in _ASSIGN_RE.finditer(text):
        for part in re.split(r"[\s,\[\]()*]+", m.group(1)):
            if part.isidentifier():
                names.add(part)
    return names


def names_used_in_text(text: str) -> set[str]:
    """코드 텍스트에서 '읽히는' 식별자(속성 이름·키워드 인자 이름·문자열·주석 제외)를 뽑습니다."""
    used: set[str] = set()
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        toks = []
        # 토큰화 실패 시: 문자열·주석을 대충 지우고 정규식으로
        stripped = re.sub(r"#.*", "", text)
        stripped = re.sub(r"(\"\"\"|''')[\s\S]*?\1|\"[^\"\n]*\"|'[^'\n]*'", "", stripped)
        for m in re.finditer(r"(?<![.\w])([A-Za-z_]\w*)(?!\s*=[^=])", stripped):
            used.add(m.group(1))
        return used - set(__import__("keyword").kwlist)
    prev = None
    for i, tok in enumerate(toks):
        if tok.type == tokenize.NAME:
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            is_attr = prev is not None and prev.type == tokenize.OP and prev.string == "."
            is_kwarg = nxt is not None and nxt.type == tokenize.OP and nxt.string == "=" and prev is not None and prev.string in ("(", ",")
            if not is_attr and not is_kwarg:
                used.add(tok.string)
        if tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT):
            prev = tok
    return used - set(__import__("keyword").kwlist)


def cell_definitions(src: str) -> dict[str, str]:
    """노트북 셀의 최상위 정의 이름 → 종류(def/class/assign). import는 제외."""
    out: dict[str, str] = {}
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return out
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out[node.name] = "def"
        elif isinstance(node, ast.ClassDef):
            out[node.name] = "class"
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                for n in ast.walk(t):
                    if isinstance(n, ast.Name):
                        out.setdefault(n.id, "assign")
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.With, ast.AsyncWith, ast.If, ast.Try)):
            # 블록 안쪽 최상위 할당도 전역 정의가 됨
            for sub in ast.walk(node):
                if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                    out.setdefault(sub.id, "assign")
    return out


def _output_text(outputs: list[dict[str, Any]]) -> str:
    parts = []
    for o in outputs:
        if "text" in o:
            parts.append("".join(o["text"]) if isinstance(o["text"], list) else str(o["text"]))
        elif "data" in o and "text/plain" in o["data"]:
            tp = o["data"]["text/plain"]
            parts.append("".join(tp) if isinstance(tp, list) else str(tp))
    return "".join(parts)


def _matched_yaml_lines(src: str, yaml_blocks: set[str]) -> set[str]:
    """셀을 실행하지 않고 YAML 전체와 일치하는 문자열의 본문 줄만 인정한다."""
    if not yaml_blocks:
        return set()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return set()
    matched = set()
    for stmt in tree.body:
        if not isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.Expr)):
            continue
        value = stmt.value
        if isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute):
            if value.func.attr == "strip" and not value.args and not value.keywords:
                value = value.func.value
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            body = value.value.strip()
            if "\n" in body and body in yaml_blocks:
                matched.update(norm_lines(body))
    return matched


def audit_page_parity(page: Path, nb_rel: str) -> dict[str, Any]:
    nb_path = ROOT / nb_rel
    result: dict[str, Any] = {"page": rel(page), "notebook": nb_rel, "issues": []}
    if not nb_path.exists():
        result["issues"].append({"type": "notebook_missing", "detail": f"badge-nb 노트북이 없습니다: {nb_rel}"})
        return result
    cells = [c for c in load_notebook(nb_path) if c["type"] == "code"]
    page_html = page.read_text(encoding="utf-8")
    blocks = parse_html_blocks(page_html)
    code_blocks = [b for b in blocks if b.kind == "code"]
    yaml_blocks = {b.text.strip() for b in blocks if b.kind == "yaml"}

    cell_lines = {c["idx"]: set(norm_lines(c["src"])) for c in cells}
    html_lines_all: set[str] = set()
    block_cell: list[int | None] = []
    for b in code_blocks:
        bl = norm_lines(b.text)
        html_lines_all.update(bl)
        best, best_ratio = None, 0.0
        if bl:
            for c in cells:
                if not cell_lines[c["idx"]]:
                    continue
                ratio = sum(1 for ln in bl if ln in cell_lines[c["idx"]]) / len(bl)
                if ratio > best_ratio:
                    best, best_ratio = c["idx"], ratio
        block_cell.append(best if best_ratio >= BLOCK_MATCH_RATIO else None)

    coverage = {}
    python_shown = set()
    for c in cells:
        cl = cell_lines[c["idx"]]
        matched = cl & html_lines_all
        # YAML 원문은 장문 셀 수록 근거일 뿐 Python 정의를 보여 주지 않는다.
        if not cl or len(matched) / len(cl) >= SHOWN_RATIO:
            python_shown.add(c["idx"])
        elif c["lines"] >= OVER_LINES:
            matched.update(cl & _matched_yaml_lines(c["src"], yaml_blocks))
        coverage[c["idx"]] = len(matched) / len(cl) if cl else 1.0
    shown = {i for i, r in coverage.items() if r >= SHOWN_RATIO}

    # (a) 웹 미수록 대형 셀
    for c in cells:
        if c["lines"] >= OVER_LINES and c["idx"] not in shown:
            result["issues"].append(
                {"type": "omitted_large_cell", "cell": c["idx"], "lines": c["lines"], "coverage": round(coverage[c["idx"]], 2),
                 "severity": "P0" if c["lines"] >= WALL_LINES else "P1"}
            )

    # (b) 숨김 정의 참조
    html_text = "\n".join(b.text for b in code_blocks)
    html_defined = names_defined_in_text(html_text)
    for b in code_blocks:
        html_defined |= names_defined_in_text(b.text)
    html_used = set()
    for b in code_blocks:
        html_used |= names_used_in_text(b.text)
    hidden_defs: dict[str, list[int]] = defaultdict(list)
    visible_defs: set[str] = set()
    for c in cells:
        defs = cell_definitions(c["src"])
        for name in defs:
            (visible_defs.add(name) if c["idx"] in python_shown else hidden_defs[name].append(c["idx"]))
    for name in sorted(html_used - html_defined - BUILTIN_NAMES):
        if name in hidden_defs and name not in visible_defs:
            result["issues"].append(
                {"type": "hidden_definition", "symbol": name, "defined_in_cells": hidden_defs[name],
                 "hidden_lines": sum(next(c["lines"] for c in cells if c["idx"] == i) for i in hidden_defs[name])}
            )

    # (c) .nb-output-pre 정합성
    for i, b in enumerate(blocks):
        if b.kind != "output":
            continue
        if not b.text.strip():
            result["issues"].append({"type": "empty_output_block", "html_line": b.line_no})
            continue
        # 바로 앞 코드 블록의 짝 셀이 출력이 없는지
        prev_code_idx = None
        for j in range(i - 1, -1, -1):
            if blocks[j].kind == "code":
                k = code_blocks.index(blocks[j])
                prev_code_idx = block_cell[k]
                break
            if blocks[j].kind == "output":
                break
        if prev_code_idx is not None:
            cell = next(c for c in cells if c["idx"] == prev_code_idx)
            if not _output_text(cell["outputs"]).strip():
                result["issues"].append({"type": "html_output_without_nb_output", "cell": prev_code_idx, "html_line": b.line_no})

    result["stats"] = {
        "code_cells": len(cells),
        "html_code_blocks": len(code_blocks),
        "unmatched_html_blocks": sum(1 for x in block_cell if x is None),
        "cells_shown": len(shown),
        "hidden_cell_lines": sum(c["lines"] for c in cells if c["idx"] not in shown),
        "referenced_hidden_cell_lines": sum(
            c["lines"] for c in cells
            if any(i["type"] == "hidden_definition" and c["idx"] in i["defined_in_cells"] for i in result["issues"])
        ),
    }
    return result


def iter_paired_pages(unit: str | None) -> list[tuple[Path, str]]:
    pairs = []
    # The notebook's unit may differ from the page's unit.
    for page in iter_pages(None):
        txt = page.read_text(encoding="utf-8")
        m = _BADGE_NB_RE.search(txt)
        if not m:
            continue
        nb_rel = m.group(1).strip()
        if "~" in nb_rel or "*" in nb_rel:
            continue  # 단원 index 페이지의 범위 표기(예: 01~13.ipynb)는 짝 노트북이 아님
        if unit and unit_of_path(nb_rel) != unit:
            continue
        pairs.append((page, nb_rel))
    return pairs


def iter_pages(unit: str | None) -> list[Path]:
    pages = []
    for page in sorted(WEB_DIR.rglob("*.html")):
        parts = page.relative_to(WEB_DIR).parts
        if "slides" in parts or parts[:2] == ("assets", "downloads"):
            continue
        if not unit or unit in parts[:-1]:
            pages.append(page)
    return pages


# ---------------------------------------------------------------------------
# ④ 실제 LLM 셀의 하드 assert (스코프·변수 단위 정밀 taint 추적)
# ---------------------------------------------------------------------------

_SCOPE_BOUNDARY = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
_INVOKE_ATTRS = {"invoke", "ainvoke", "stream", "astream", "batch", "abatch", "astream_events", "run", "arun", "get_tools"}


def _iter_in_scope(node: ast.AST) -> Iterable[ast.AST]:
    """현재 스코프 내부의 AST 노드만 순회 (중첩 def/class/lambda/comprehension 내부로는 내려가지 않음)."""
    stack = list(ast.iter_child_nodes(node))
    while stack:
        cur = stack.pop()
        yield cur
        if isinstance(cur, _SCOPE_BOUNDARY):
            # 기본 인자/데코레이터/이터러블 등 바깥 스코프에서 평가되는 부분만 방문
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                stack.extend(cur.decorator_list)
                stack.extend(cur.args.defaults)
                stack.extend(d for d in cur.args.kw_defaults if d is not None)
            elif isinstance(cur, ast.ClassDef):
                stack.extend(cur.decorator_list)
                stack.extend(cur.bases)
            elif isinstance(cur, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                if cur.generators:
                    stack.append(cur.generators[0].iter)
            continue
        stack.extend(ast.iter_child_nodes(cur))


def _target_names(target: ast.AST) -> set[str]:
    names: set[str] = set()
    for n in ast.walk(target):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            names.add(n.id)
        elif isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name):
            names.add(n.value.id)
    return names


def _written_names(node: ast.stmt) -> set[str]:
    """현재 스코프에서 문장이 쓰는 이름만 추출 (중첩 함수·컴프리헨션 로컬 변수 누수 차단)."""
    out: set[str] = set()
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {node.name}
    if isinstance(node, ast.Assign):
        for t in node.targets:
            out |= _target_names(t)
        return out
    if isinstance(node, (ast.AnnAssign, ast.AugAssign)):
        return _target_names(node.target)
    if isinstance(node, ast.Expr) and isinstance(node.value, (ast.Call, ast.Await)):
        call = node.value.value if isinstance(node.value, ast.Await) else node.value
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name):
            out.add(call.func.value.id)
        return out
    for sub in _iter_in_scope(node):
        if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
            out.add(sub.id)
        elif isinstance(sub, ast.ExceptHandler) and sub.name:
            out.add(sub.name)
    return out


def _read_names(node: ast.AST, *, descend_scopes: bool = False) -> set[str]:
    nodes = ast.walk(node) if descend_scopes else [node, *_iter_in_scope(node)]
    return {n.id for n in nodes if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def _func_param_names(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    a = fn.args
    names = {arg.arg for arg in (*a.posonlyargs, *a.args, *a.kwonlyargs)}
    if a.vararg:
        names.add(a.vararg.arg)
    if a.kwarg:
        names.add(a.kwarg.arg)
    return names


def _calls_live(node: ast.AST, seg: str, live_models: set[str], *, descend_scopes: bool = False) -> bool:
    """현재 스코프에서 실제 LLM을 직접 '호출'하는지 판정 (def 선언 자체는 호출로 보지 않음)."""
    if not descend_scopes and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return False
    nodes = list(ast.walk(node)) if descend_scopes else [node, *_iter_in_scope(node)]
    for sub in nodes:
        if not isinstance(sub, ast.Call):
            continue
        f = sub.func
        if isinstance(f, ast.Name) and f.id in live_models:
            return True
        if isinstance(f, ast.Attribute):
            if f.attr in _INVOKE_ATTRS and (_read_names(f.value) & live_models):
                return True
            if isinstance(f.value, ast.Attribute):
                dotted = f"{f.value.attr}.{f.attr}"
                if dotted in ("responses.create", "responses.parse", "completions.create"):
                    return True
        fname = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")
        if fname == "make_llm_groundedness_evaluator":
            return True
        if fname in ("evaluate", "aevaluate") and any(
            _read_names(arg) & live_models for arg in [*sub.args, *(k.value for k in sub.keywords)]
        ):
            return True
    if descend_scopes and LIVE_CALL_RE.search(seg):
        return True
    return False


_LIVE_CTOR_NAMES = {"ChatOpenAI", "AsyncOpenAI", "OpenAI", "init_chat_model", "ChatAnthropic", "AzureChatOpenAI"}


def _has_live_ctor(node: ast.AST, live_ctors: set[str]) -> bool:
    for sub in [node, *_iter_in_scope(node)]:
        if isinstance(sub, ast.Call):
            f = sub.func
            fname = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")
            if fname in live_ctors:
                return True
    return False


def _analyze_stmts(
    stmts: list[ast.stmt],
    src: str,
    live_models: set[str],
    live_values: set[str],
    live_ctors: set[str],
    flagged: list[ast.Assert],
) -> bool:
    """문장 목록을 순서대로 추적하며 live_models/live_values를 전파하고, 실제 LLM 결과에 의존하는 assert만 수집."""
    called_live_here = False
    for stmt in stmts:
        seg = ast.get_source_segment(src, stmt) or ""
        fake_here = bool(FAKE_MODEL_RE.search(seg))

        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            params = _func_param_names(stmt)
            local_models = live_models - params
            local_values = live_values - params
            fn_flagged: list[ast.Assert] = []
            fn_calls_live = False
            if not fake_here:
                fn_calls_live = _analyze_stmts(stmt.body, src, local_models, local_values, live_ctors, fn_flagged)
            if fn_calls_live:
                live_models.add(stmt.name)
                live_values.discard(stmt.name)
                flagged.extend(fn_flagged)
            else:
                # 결정론적 함수/단위 테스트 함수: 내부 assert를 라이브 LLM assert로 오탐하지 않음
                live_models.discard(stmt.name)
                live_values.discard(stmt.name)
            continue

        if isinstance(stmt, ast.ClassDef):
            if not fake_here and any(
                (isinstance(b, ast.Name) and b.id in live_ctors)
                or (isinstance(b, ast.Attribute) and b.attr in live_ctors)
                for b in stmt.bases
            ):
                live_ctors.add(stmt.name)
            else:
                live_ctors.discard(stmt.name)
                live_models.discard(stmt.name)
                live_values.discard(stmt.name)
            continue

        if isinstance(stmt, ast.Assert):
            if not fake_here:
                reads = _read_names(stmt)
                if _calls_live(stmt, seg, live_models):
                    called_live_here = True
                    flagged.append(stmt)
                elif reads & live_values:
                    flagged.append(stmt)
            continue

        if isinstance(stmt, (ast.If, ast.For, ast.AsyncFor, ast.With, ast.AsyncWith, ast.Try)):
            if isinstance(stmt, (ast.For, ast.AsyncFor)):
                iter_seg = ast.get_source_segment(src, stmt.iter) or ""
                tgt = _target_names(stmt.target)
                if not fake_here and _calls_live(stmt.iter, iter_seg, live_models):
                    called_live_here = True
                    live_values |= tgt
                    live_models -= tgt
                elif _read_names(stmt.iter) & live_values:
                    live_values |= tgt
                    live_models -= tgt
                else:
                    live_models -= tgt
                    live_values -= tgt
            elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                for item in stmt.items:
                    ctx_seg = ast.get_source_segment(src, item.context_expr) or ""
                    if not fake_here and _calls_live(item.context_expr, ctx_seg, live_models):
                        called_live_here = True
                        if item.optional_vars is not None:
                            live_values |= _target_names(item.optional_vars)
                    elif item.optional_vars is not None:
                        tgt = _target_names(item.optional_vars)
                        if _read_names(item.context_expr) & live_values:
                            live_values |= tgt
                        else:
                            live_models -= tgt
                            live_values -= tgt
            elif isinstance(stmt, ast.If):
                test_seg = ast.get_source_segment(src, stmt.test) or ""
                if not fake_here and _calls_live(stmt.test, test_seg, live_models):
                    called_live_here = True
            sub_blocks: list[list[ast.stmt]] = [stmt.body]
            if hasattr(stmt, "orelse") and stmt.orelse:
                sub_blocks.append(stmt.orelse)
            if isinstance(stmt, ast.Try):
                for h in stmt.handlers:
                    sub_blocks.append(h.body)
                if stmt.finalbody:
                    sub_blocks.append(stmt.finalbody)
            for blk in sub_blocks:
                if _analyze_stmts(blk, src, live_models, live_values, live_ctors, flagged):
                    called_live_here = True
            continue

        written = _written_names(stmt)
        if fake_here:
            if isinstance(stmt, (ast.Assign, ast.AnnAssign)):
                live_models -= written
                live_values -= written
            continue

        is_live_call = _calls_live(stmt, seg, live_models)
        reads = _read_names(stmt)
        if is_live_call:
            called_live_here = True
            live_values |= written
            live_models -= written
        elif _has_live_ctor(stmt, live_ctors) or bool(reads & live_models):
            # ChatOpenAI(...) 생성, chain = prompt | llm, builder.add_node(..., live_fn) 등 모델/실행기 전파
            live_models |= written
            if isinstance(stmt, (ast.Assign, ast.AnnAssign)):
                live_values -= written
        elif bool(reads & live_values):
            live_values |= written
            if isinstance(stmt, (ast.Assign, ast.AnnAssign)):
                live_models -= written
        elif isinstance(stmt, (ast.Assign, ast.AnnAssign)):
            # 순수 결정론적 값으로 재할당되면 이전 taint 해제
            live_models -= written
            live_values -= written

    return called_live_here


def audit_fake_models(unit: str | None) -> list[dict[str, Any]]:
    """완성본에 짝이 없는 학생본·도전본도 각 디렉터리에서 독립적으로 찾습니다."""
    findings = []
    for root in (NB_DIR, ROOT / "notebooks-student", ROOT / "notebooks-challenge"):
        for path in sorted(root.glob("unit-*/*.ipynb")):
            name = path.parent.name
            if (unit and name != unit) or not re.fullmatch(r"unit-(?:0[2-9]|1[0-5])b?", name):
                continue
            for cell in load_notebook(path):
                if cell["type"] != "code":
                    continue
                match = FAKE_MODEL_RE.search(cell["src"])
                if match:
                    findings.append({
                        "notebook": rel(path),
                        "cell": cell["idx"],
                        "line": cell["src"].count("\n", 0, match.start()) + 1,
                        "pattern": match.group(),
                    })
    return findings


def audit_live_asserts(notebooks: list[Path]) -> list[dict[str, Any]]:
    findings = []
    for nb_path in notebooks:
        live_models: set[str] = set()
        live_values: set[str] = set()
        live_ctors: set[str] = set(_LIVE_CTOR_NAMES)
        for c in load_notebook(nb_path):
            if c["type"] != "code":
                continue
            src = c["src"]
            try:
                tree = ast.parse(src)
            except SyntaxError:
                continue
            uses_fake = bool(FAKE_MODEL_RE.search(src))
            flagged: list[ast.Assert] = []
            cell_called_live = _analyze_stmts(tree.body, src, live_models, live_values, live_ctors, flagged)
            if not flagged or not cell_called_live or uses_fake:
                continue
            findings.append(
                {
                    "notebook": rel(nb_path),
                    "cell": c["idx"],
                    "assert_count": len(flagged),
                    "asserts": [
                        {"line": a.lineno, "code": (ast.get_source_segment(src, a) or "").splitlines()[0][:110]} for a in flagged
                    ],
                }
            )
    return findings


# ---------------------------------------------------------------------------
# 실행 · 출력
# ---------------------------------------------------------------------------


def run(unit: str | None, checks: set[str]) -> dict[str, Any]:
    notebooks = iter_notebooks(unit)
    report: dict[str, Any] = {"unit": unit or "ALL", "notebooks": len(notebooks)}
    if "cells" in checks:
        report["cells"] = audit_cells(notebooks)
    if "parity" in checks:
        pages = [audit_page_parity(p, nb) for p, nb in iter_paired_pages(unit)]
        issues = Counter(i["type"] for pg in pages for i in pg["issues"])
        report["parity"] = {
            "pages": [pg for pg in pages if pg["issues"]],
            "paired_pages": len(pages),
            "counts": dict(issues),
            "hidden_cell_lines_total": sum(pg.get("stats", {}).get("hidden_cell_lines", 0) for pg in pages),
            "referenced_hidden_cell_lines_total": sum(pg.get("stats", {}).get("referenced_hidden_cell_lines", 0) for pg in pages),
        }
    if "html" in checks:
        all_pages = [audit_html_structure(p) for p in iter_pages(unit)]
        main_pages = [pg for pg in all_pages if pg["scope"] == "main"]
        pb_pages = [pg for pg in all_pages if pg["scope"] == "practice_book"]
        frag_pages = [pg for pg in all_pages if pg["scope"] == "fragment"]
        report["html"] = {
            "pages_checked": len(main_pages),
            "pages_with_errors": [pg for pg in main_pages if pg["errors"] or pg["unbalanced"]],
            "practice_book_checked": len(pb_pages),
            "practice_book_with_errors": [pg for pg in pb_pages if pg["errors"] or pg["unbalanced"]],
            "fragments_checked": len(frag_pages),
            "fragments_with_errors": [pg for pg in frag_pages if pg["errors"] or pg["unbalanced"]],
        }
    if "asserts" in checks:
        f = audit_live_asserts(notebooks)
        report["asserts"] = {"cells": f, "cell_count": len(f), "assert_count": sum(x["assert_count"] for x in f)}
    if "fakes" in checks:
        hits = audit_fake_models(unit)
        report["fakes"] = {"cells": hits, "cell_count": len(hits)}
    return report


def print_summary(r: dict[str, Any]) -> None:
    print(f"🔎 노트북 ↔ 웹 동기화 감사 · 범위={r['unit']} · 노트북 {r['notebooks']}개")
    if "cells" in r:
        c = r["cells"]["counts"]
        print(f"  ① 셀 길이   : >50줄 코드 {c['code_over50']} · ≥60줄 {c['code_ge60']}(데이터형 {c['data_ge60']} · 혼합형 {c['mixed_ge60']}) · ≥100줄 {c['code_ge100']} · >50줄 마크다운 {c['markdown_over50']}")
    if "parity" in r:
        p = r["parity"]
        cnt = p["counts"]
        print(
            f"  ② 정합성   : 짝 페이지 {p['paired_pages']}편 · 웹 미수록 ≥50줄 셀 {cnt.get('omitted_large_cell', 0)} · "
            f"숨김 정의 참조 {cnt.get('hidden_definition', 0)} · 빈 출력 블록 {cnt.get('empty_output_block', 0)} · "
            f"출력 불일치 {cnt.get('html_output_without_nb_output', 0)} · 노트북 없음 {cnt.get('notebook_missing', 0)}\n"
            f"               HTML 미수록 셀 줄 합계 {p['hidden_cell_lines_total']} · 그중 HTML 코드가 참조하는 숨김 셀 줄 {p['referenced_hidden_cell_lines_total']}"
        )
    if "html" in r:
        h = r["html"]
        print(
            f"  ③ HTML 구조: 메인 교재 {h['pages_checked']}편 점검(오류 {len(h['pages_with_errors'])}편) · "
            f"별책 {h['practice_book_checked']}편(오류 {len(h['practice_book_with_errors'])}편) · "
            f"fragment {h['fragments_checked']}편(오류 {len(h['fragments_with_errors'])}편)"
        )
    if "asserts" in r:
        a = r["asserts"]
        print(f"  ④ 하드 assert: 실제 LLM 셀 {a['cell_count']}개 · assert {a['assert_count']}개")
    if "fakes" in r:
        print(f"  ⑤ 대역 모델: 완성본·학생본·도전본 코드 셀 {r['fakes']['cell_count']}개")


def print_detail(r: dict[str, Any], limit: int) -> None:
    print_summary(r)
    if "cells" in r:
        print("\n① 50줄 초과 코드 셀 (줄 수 내림차순)")
        for row in r["cells"]["code_over50"][:limit]:
            flag = "🟥≥100" if row["ge100"] else ("🟧≥60" if row["ge60"] else "🟨>50")
            print(f"  {flag} {row['lines']:>4}줄 [{row['kind']:5s}] {row['notebook']} · cell {row['cell']} — {row['first_line']}")
        for row in r["cells"]["markdown_over50"][:limit]:
            print(f"  📝 {row['lines']:>4}줄 [md   ] {row['notebook']} · cell {row['cell']}")
    if "parity" in r:
        print("\n② HTML ↔ 노트북 정합성 이슈")
        for pg in r["parity"]["pages"][:limit]:
            print(f"  📄 {pg['page']}  ↔  {pg['notebook']}")
            for it in pg["issues"]:
                t = it["type"]
                if t == "omitted_large_cell":
                    print(f"     [{it['severity']}] 웹 미수록 셀 cell {it['cell']} ({it['lines']}줄, 수록률 {it['coverage']:.0%})")
                elif t == "hidden_definition":
                    print(f"     [숨김] `{it['symbol']}` ← HTML에 없는 cell {it['defined_in_cells']}에서만 정의")
                elif t == "empty_output_block":
                    print(f"     [출력] 빈 .nb-output-pre (HTML L{it['html_line']})")
                elif t == "html_output_without_nb_output":
                    print(f"     [출력] HTML엔 출력이 있으나 노트북 cell {it['cell']} 출력 없음 (HTML L{it['html_line']})")
                else:
                    print(f"     [{t}] {it.get('detail', '')}")
    if "html" in r:
        print("\n③ HTML 구조 오류")
        for pg in r["html"]["pages_with_errors"][:limit]:
            print(f"  📄 [main] {pg['page']} 불균형={pg['unbalanced']}")
            for e in pg["errors"][:8]:
                print(f"     - {e}")
        for pg in r["html"].get("practice_book_with_errors", [])[:limit]:
            print(f"  📄 [practice-book] {pg['page']} 불균형={pg['unbalanced']}")
            for e in pg["errors"][:8]:
                print(f"     - {e}")
        for pg in r["html"].get("fragments_with_errors", [])[:limit]:
            print(f"  📄 [fragment] {pg['page']} 불균형={pg['unbalanced']}")
            for e in pg["errors"][:8]:
                print(f"     - {e}")
    if "asserts" in r:
        print("\n④ 실제 LLM 호출 셀의 하드 assert (soft_check 전환 후보)")
        for f in r["asserts"]["cells"][:limit]:
            print(f"  ⚠️ {f['notebook']} · cell {f['cell']} · assert {f['assert_count']}개")
            for a in f["asserts"][:4]:
                print(f"       L{a['line']}: {a['code']}")
    if "fakes" in r:
        for hit in r["fakes"]["cells"][:limit]:
            print(f"  [대역] {hit['notebook']} · cell {hit['cell']} L{hit['line']} · {hit['pattern']}")


def main(argv: Iterable[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="노트북 ↔ 웹 교재 동기화 · 복잡도 감사기")
    ap.add_argument("--unit", help="단원 필터 (예: unit-07, unit-10b)")
    ap.add_argument("--check", default="all", help="cells,parity,html,asserts,fakes 중 쉼표로 선택 (기본 all)")
    ap.add_argument("--json", action="store_true", help="전체 결과를 JSON으로 출력")
    ap.add_argument("--summary", action="store_true", help="요약만 출력")
    ap.add_argument("--limit", type=int, default=400, help="상세 출력 최대 행 수")
    ap.add_argument("--strict", action="store_true", help="HTML 구조 오류·웹 미수록 ≥60줄 셀·숨김 정의·대역 모델 사용 시 종료 코드 1")
    args = ap.parse_args(list(argv) if argv is not None else None)

    unit = args.unit
    if unit and unit not in ("appendix", "appendix-c") and not unit.startswith("unit-"):
        unit = f"unit-{unit}"
    available = {"cells", "parity", "html", "asserts", "fakes"}
    checks = available if args.check == "all" else {c.strip() for c in args.check.split(",") if c.strip()}
    unknown = checks - available
    if unknown:
        ap.error(f"알 수 없는 --check 항목: {sorted(unknown)}")

    report = run(unit, checks)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
    elif args.summary:
        print_summary(report)
    else:
        print_detail(report, args.limit)

    if args.strict:
        bad = report.get("fakes", {}).get("cell_count", 0)
        if "html" in report:
            bad += len(report["html"]["pages_with_errors"])
        if "parity" in report:
            for pg in report["parity"]["pages"]:
                bad += sum(1 for i in pg["issues"] if i["type"] == "hidden_definition" or (i["type"] == "omitted_large_cell" and i["severity"] == "P0"))
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
