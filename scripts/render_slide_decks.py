#!/usr/bin/env python3
"""JSON 슬라이드 명세(docs/slides-spec/**/*.json)를 16:9 인터랙티브 웹 슬라이드(web/slides/**/*.html)로 렌더링합니다.

사용법:
    uv run python scripts/render_slide_decks.py --unit unit-01,unit-02
    uv run python scripts/render_slide_decks.py --all --build-hub
"""

from __future__ import annotations

import argparse
import html
import json
import os
from pathlib import Path
import posixpath
import re
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
SPEC_ROOT = ROOT / "docs" / "slides-spec"
SLIDES_ROOT = WEB_DIR / "slides"


def inline_md(text: str) -> str:
    """안전하게 HTML 이스케이프한 뒤 **강조**(내부 `코드` 포함 가능)와 `인라인 코드`를 변환합니다."""
    if not text:
        return ""
    parts = re.split(r"(`[^`]+`)", str(text))
    code_slots: list[str] = []
    out: list[str] = []
    for part in parts:
        if len(part) >= 2 and part.startswith("`") and part.endswith("`"):
            token = f"\x00CODE{len(code_slots)}\x00"
            code_slots.append(f"<code>{html.escape(part[1:-1])}</code>")
            out.append(token)
        else:
            out.append(html.escape(part))
    merged = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", "".join(out))
    for idx, code_html in enumerate(code_slots):
        merged = merged.replace(f"\x00CODE{idx}\x00", code_html)
    return merged


def format_code_with_tips(code: str, highlights: list[dict[str, str]] | None) -> str:
    """코드 원문에 highlights([{match, tip}])를 적용해 <span class="code-hl" data-tip="...">로 감쌉니다.

    들여쓰기 공백은 항상 태그 바깥에 두어 브라우저 렌더링 정렬을 보존합니다.
    """
    raw = (code or "").rstrip("\n")
    hl_list = [h for h in (highlights or []) if h.get("match") and h.get("tip")]
    if not hl_list:
        return html.escape(raw)

    lines_out: list[str] = []
    for line in raw.splitlines():
        indent_len = len(line) - len(line.lstrip(" "))
        indent = line[:indent_len]
        body = line[indent_len:]
        matched = False
        for h in hl_list:
            m_str = h["match"].strip()
            tip_esc = html.escape(h["tip"], quote=True)
            if m_str and m_str in body:
                idx = body.find(m_str)
                before = html.escape(body[:idx])
                target = html.escape(m_str)
                after = html.escape(body[idx + len(m_str):])
                lines_out.append(
                    f'{indent}{before}<span class="code-hl" data-tip="{tip_esc}">{target}</span>{after}'
                )
                matched = True
                break
        if not matched:
            lines_out.append(html.escape(line))
    return "\n".join(lines_out)


def _code_split_class(code: str) -> str:
    """72자 이상 긴 줄이 포함된 코드 블록에 .code-compact를 자동 부여합니다."""
    lines = (code or "").rstrip("\n").splitlines()
    return "code-split code-compact" if any(len(line) >= 72 for line in lines) else "code-split"


def format_notes_html(notes: str | list[str]) -> str:
    if isinstance(notes, list):
        paras = [inline_md(p) for p in notes if str(p).strip()]
    else:
        paras = [inline_md(p) for p in str(notes or "").split("\n") if p.strip()]
    if not paras:
        return "<p>강사 발표 노트</p>"
    return "".join(f"<p>{p}</p>" for p in paras)


def rel_url(from_web_rel: str, to_web_rel: str) -> str:
    """web/ 기준 상대 경로 두 개 사이의 POSIX 상대 URL을 계산합니다."""
    from_dir = posixpath.dirname(from_web_rel.lstrip("/"))
    target = to_web_rel.lstrip("/")
    rel = posixpath.relpath(target, from_dir or ".")
    return rel


def deck_tracks() -> list[list[str]]:
    """웹 목차처럼 정규 강의는 이어 주고 선택 실습은 각 그룹 안에서만 이동한다."""
    app_js = (WEB_DIR / "assets/js/app.js").read_text(encoding="utf-8")
    tracks: list[list[str]] = [[]]
    for group in re.split(r'group:\s*"[^"]+"', app_js)[1:]:
        paths = re.findall(r'\{\s*title:\s*"[^"]+"\s*,\s*path:\s*"/([^"]+\.html)"\s*\}', group)
        decks = [p for p in paths if p != "index.html" and not p.endswith("/reading-guide.html")]
        if re.search(r'isAppendix:\s*true', group):
            tracks.append(decks)
        else:
            tracks[0].extend(decks)
    return tracks


def unit_matches(rel_path: str, units_filter: set[str] | None) -> bool:
    if not units_filter:
        return True
    parts = Path(rel_path).parts
    if parts[0] in ("appendix", "appendix-c"):
        return parts[0] in units_filter
    if len(parts) >= 2:
        return parts[1] in units_filter
    return False


def _extract_first_ipynb(text: str | None) -> str:
    if not text:
        return ""
    m = re.search(r"((?:appendix/)?notebooks-student/[^\s,)\"']+\.ipynb)", str(text))
    return m.group(1) if m else ""


def _infer_code_lang(explicit_lang: str | None, code_label: str | None) -> str:
    if explicit_lang:
        return str(explicit_lang).strip().lower()
    lbl = str(code_label or "").lower()
    if "cypher" in lbl or "neo4j" in lbl:
        return "cypher"
    if "yaml" in lbl or "yml" in lbl or "compose" in lbl:
        return "yaml"
    if any(k in lbl for k in ("bash", "shell", "terminal", "dockerfile", "powershell")):
        return "shell"
    if "json" in lbl and "python" not in lbl and "bash" not in lbl:
        return "json"
    if any(k in lbl for k in ("typescript", "javascript", "tsx", "jsx")):
        return "jsts"
    if "sql" in lbl and "python" not in lbl:
        return "sql"
    return "python"


def setup_lines(spec: dict[str, Any]) -> list[str]:
    """표지, 웹 교재, 노트북이 공유하는 설치 안내. 첫 줄은 패키지, 둘째 줄은 준비 명령."""
    setup = spec["setup"]
    if setup.get("tools"):
        names = setup["tools"]
        command = setup["command"]
    else:
        names = setup["packages"]
        folder = "`appendix/`" if spec["rel_path"].startswith("appendix/") else "교재 루트"
        command = f"{folder} 터미널에서 처음 한 번만 `uv sync --locked`"
    lines = [" · ".join(f"`{name}`" for name in names), command, setup["note"]]
    if setup.get("extra"):
        lines.append(setup["extra"])
    return lines


def setup_title(spec: dict[str, Any]) -> str:
    return "실습 전 · 도구 준비" if spec["setup"].get("tools") else "실습 전 · 설치 라이브러리"


def cover_setup(spec: dict[str, Any]) -> str:
    if not spec.get("setup"):
        return ""
    libraries, command, note, *_ = map(inline_md, setup_lines(spec))
    return f"""
          <div class="cover-setup">
            <div><strong>{setup_title(spec)}</strong> {libraries}</div>
            <div>{command} · {note}</div>
          </div>"""


def render_single_slide(
    slide: dict[str, Any],
    idx: int,
    total: int,
    spec: dict[str, Any],
    slide_web_rel: str,
    next_deck_href: str | None,
) -> str:
    kind = str(slide.get("kind") or slide.get("type") or "concept").strip()
    notes_html = format_notes_html(slide.get("speaker_notes", ""))
    step_pill = f'<span class="slide-step-pill">{idx + 1:02d} / {total:02d}</span>'
    textbook_href = rel_url(slide_web_rel, spec["rel_path"])
    raw_anchor = str(slide.get("source_anchor") or "").strip()
    source_anchor = (raw_anchor if raw_anchor.startswith("#") else f"#{raw_anchor}") if raw_anchor else ""
    anchor_attr = f' data-source-anchor="{html.escape(source_anchor)}"' if source_anchor else ""

    if kind == "cover":
        badges = [f'<span class="sl-badge sl-badge-brand">{html.escape(spec.get("unit_badge", ""))}</span>']
        if spec.get("time_badge"):
            badges.append(f'<span class="sl-badge">{html.escape(spec["time_badge"])}</span>')
        if spec.get("elective_badge"):
            badges.append(f'<span class="sl-badge sl-badge-amber">{html.escape(spec["elective_badge"])}</span>')
        if "mp" in Path(spec["rel_path"]).stem.lower():
            badges.append('<span class="sl-badge sl-badge-amber">🚀 마일스톤 미니 프로젝트</span>')

        goals = spec.get("goals", [])[:3]
        goals_html = "".join(
            f'<div class="cover-goal-card"><span class="cover-goal-num">학습 목표 0{i + 1}</span>'
            f'<p class="cover-goal-text">{inline_md(g)}</p></div>'
            for i, g in enumerate(goals)
        )
        files_pills = []
        if spec.get("notebook_student"):
            files_pills.append(
                f'<span class="cover-file-pill">✏️ 실습 파일: {html.escape(spec["notebook_student"])}</span>'
            )
        if spec.get("notebook_complete"):
            files_pills.append(
                f'<span class="cover-file-pill">📘 완성본: {html.escape(spec["notebook_complete"])}</span>'
            )
        cover_footer_html = (
            f'\n        <div class="cover-footer"><div class="cover-files">{"".join(files_pills)}</div></div>'
            if files_pills
            else ""
        )

        return f"""      <section class="slide slide-cover"{anchor_attr}>
        <div class="cover-badges">{''.join(badges)}</div>
        <div class="cover-main">
          <h1 class="cover-title">{inline_md(spec.get("title", ""))}</h1>{cover_setup(spec)}
          <p class="cover-subtitle">{inline_md(spec.get("subtitle", ""))}</p>
          <div class="cover-goals">{goals_html}</div>
        </div>{cover_footer_html}
        <aside class="speaker-notes">{notes_html}</aside>
      </section>"""

    eyebrow = html.escape(str(slide.get("eyebrow") or slide.get("kicker") or kind.upper()))
    title_html = inline_md(slide.get("title", ""))
    top_html = f"""        <div class="slide-top">
          <div>
            <div class="slide-eyebrow">{eyebrow}</div>
            <h2 class="slide-title">{title_html}</h2>
          </div>
          <div class="slide-top-right">
            {step_pill}
          </div>
        </div>"""

    banner_html = (
        f'<div class="slide-key-banner">{inline_md(slide["banner"])}</div>'
        if slide.get("banner")
        else ""
    )

    if kind == "visual":
        svg_web_rel = (slide.get("image") or slide.get("svg", "")).lstrip("/")
        if svg_web_rel.startswith("../../"):
            # 정규화: 항상 web/ 기준 assets/images/... 로 환산
            svg_web_rel = "assets/images/" + Path(svg_web_rel).name
        elif not svg_web_rel.startswith("assets/"):
            svg_web_rel = "assets/images/" + Path(svg_web_rel).name
        svg_src = rel_url(slide_web_rel, svg_web_rel)
        callouts = slide.get("callouts", [])
        mode = str(slide.get("mode") or slide.get("layout") or "split").strip()
        if mode == "full" or not callouts:
            obs_row_items = "".join(
                f'<div class="obs-item"><span class="obs-num">{i + 1}</span>'
                f'<div class="obs-text"><strong>{inline_md(c.get("title", ""))}</strong>{inline_md(c.get("text", ""))}</div></div>'
                for i, c in enumerate(callouts[:3])
            )
            obs_row_html = f'\n            <div class="obs-row">{obs_row_items}</div>' if obs_row_items else ""
            body_inner = f"""          {banner_html}
          <div class="visual-full">
            <div class="svg-stage-box">
              <img class="slide-svg" src="{html.escape(svg_src)}" alt="{html.escape(slide.get('title', 'SVG 애니메이션'))}" />
              <span class="svg-zoom-hint">🔍 클릭 또는 Z키로 전체 확대</span>
            </div>{obs_row_html}
          </div>"""
        else:
            obs_items = "".join(
                f'<div class="obs-item"><span class="obs-num">{i + 1}</span>'
                f'<div class="obs-text"><strong>{inline_md(c.get("title", ""))}</strong>{inline_md(c.get("text", ""))}</div></div>'
                for i, c in enumerate(callouts[:4])
            )
            body_inner = f"""          {banner_html}
          <div class="visual-split">
            <div class="svg-stage-box">
              <img class="slide-svg" src="{html.escape(svg_src)}" alt="{html.escape(slide.get('title', 'SVG 애니메이션'))}" />
              <span class="svg-zoom-hint">🔍 클릭 또는 Z키로 전체 확대</span>
            </div>
            <div class="obs-list">{obs_items}</div>
          </div>"""

    elif kind == "predict":
        prompt_txt = slide.get("prompt", "")
        prompt_html = f'<div class="predict-prompt">{inline_md(prompt_txt)}</div>' if prompt_txt else ""
        code_raw = (slide.get("code") or "").rstrip("\n")
        lang_attr = _infer_code_lang(slide.get("lang"), slide.get("code_label"))
        choices = slide.get("choices", [])
        ans_idx = int(slide.get("answer_index", 0))
        explanation = slide.get("explanation", "")

        choices_html = "".join(
            f'<button type="button" class="predict-choice" data-choice-idx="{i}"><span>{inline_md(c)}</span></button>'
            for i, c in enumerate(choices[:4])
        )
        quiz_html = f"""            <div class="predict-quiz-panel" data-answer-index="{ans_idx}">
              <div class="predict-choices">{choices_html}</div>
              <div class="predict-actions">
                <button type="button" class="predict-reveal-btn">💡 정답 및 이유 공개 (R)</button>
              </div>
              <div class="predict-explanation"><strong>💡 핵심 이유:</strong> {inline_md(explanation)}</div>
            </div>"""

        if code_raw:
            code_html = format_code_with_tips(code_raw, slide.get("highlights"))
            code_head = html.escape(slide.get("code_label") or f"{lang_attr.upper()} · 실행 결과 예측")
            body_inner = f"""          {prompt_html}
          <div class="predict-layout">
            <div class="predict-code-panel">
              <div class="sl-code-head"><span>{code_head}</span></div>
              <pre><code data-lang="{html.escape(lang_attr)}">{code_html}</code></pre>
            </div>
{quiz_html}
          </div>"""
        else:
            body_inner = f"""          {prompt_html}
          <div class="predict-layout predict-no-code">
{quiz_html}
          </div>"""

    elif kind == "checkpoint":
        done_li = "".join(f"<li>{inline_md(it)}</li>" for it in slide.get("done_items", [])[:4])
        next_li = "".join(f"<li>{inline_md(it)}</li>" for it in slide.get("next_items", [])[:4])
        kq = inline_md(slide.get("key_question", "지금까지 구현한 핵심 원리를 한 문장으로 설명해 볼까요?"))
        body_inner = f"""          {banner_html}
          <div class="checkpoint-layout">
            <div class="grid-2">
              <div class="sl-card tone-solution">
                <div class="sl-card-tag">DONE SO FAR</div>
                <h3 class="sl-card-title">✅ 여기까지 조립한 부품</h3>
                <ul class="sl-bullets">{done_li}</ul>
              </div>
              <div class="sl-card tone-brand">
                <div class="sl-card-tag">NEXT UP</div>
                <h3 class="sl-card-title">🧭 이어서 해결할 문제</h3>
                <ul class="sl-bullets">{next_li}</ul>
              </div>
            </div>
            <div class="checkpoint-question-box">
              <div class="checkpoint-question-label">💬 학생 이해도 확인 질문</div>
              <p class="checkpoint-question-text">{kq}</p>
            </div>
          </div>"""

    elif kind == "code":
        if slide.get("agent_tabs"):
            tab_btns = []
            tab_panes = []
            for t_idx, tab in enumerate(slide["agent_tabs"]):
                ag = html.escape(tab.get("agent", f"tab{t_idx}"))
                act = " active" if t_idx == 0 else ""
                tab_btns.append(
                    f'<button type="button" class="sl-agent-tab-btn{act}" data-agent="{ag}">{html.escape(tab.get("label", ag))}</button>'
                )
                t_code = format_code_with_tips(tab.get("code", ""), tab.get("highlights"))
                t_lang = _infer_code_lang(tab.get("lang") or slide.get("lang"), tab.get("code_label"))
                t_bullets = "".join(f"<li>{inline_md(b)}</li>" for b in tab.get("bullets", [])[:4])
                t_out = html.escape((tab.get("output") or "").rstrip("\n"))
                out_block = (
                    f'<div class="sl-output-box"><div class="sl-output-head">{html.escape(tab.get("output_label", "▶ 실행 / 검증 결과"))}</div><pre>{t_out}</pre></div>'
                    if t_out
                    else ""
                )
                note_block = (
                    f'<div class="sl-output-note">🔍 {inline_md(tab["output_note"])}</div>'
                    if tab.get("output_note")
                    else ""
                )
                tab_split_cls = _code_split_class(tab.get("code", ""))
                tab_panes.append(
                    f"""              <div class="sl-agent-tab-pane{act}" data-agent="{ag}">
                <div class="{tab_split_cls}">
                  <div class="sl-code-panel">
                    <div class="sl-code-head"><span>{html.escape(tab.get("code_label", "Code"))}</span><div class="sl-code-actions"><button type="button" class="sl-expand-btn" title="코드 전체 폭 확대/복원 (C)">⤢ 코드 확대 (C)</button><button type="button" class="sl-copy-btn">복사</button></div></div>
                    <pre><code data-lang="{html.escape(t_lang)}">{t_code}</code></pre>
                  </div>
                  <div class="sl-code-side">
                    <div class="sl-card"><ul class="sl-bullets">{t_bullets}</ul></div>
                    {out_block}
                    {note_block}
                  </div>
                </div>
              </div>"""
                )
            body_inner = f"""          <div class="sl-agent-tabs">
            <div class="sl-agent-tab-bar">{''.join(tab_btns)}</div>
{chr(10).join(tab_panes)}
          </div>"""
        else:
            code_html = format_code_with_tips(slide.get("code", ""), slide.get("highlights"))
            code_lang = _infer_code_lang(slide.get("lang"), slide.get("code_label"))
            bullets_html = "".join(f"<li>{inline_md(b)}</li>" for b in slide.get("bullets", [])[:4])
            bullets_card = (
                f'<div class="sl-card"><div class="sl-card-tag">핵심 코드 포인트</div><ul class="sl-bullets">{bullets_html}</ul></div>'
                if bullets_html
                else ""
            )
            out_raw = (slide.get("output") or "").rstrip("\n")
            out_box = (
                f'<div class="sl-output-box"><div class="sl-output-head">{html.escape(slide.get("output_label", "▶ 실행 결과 (stdout)"))}</div><pre>{html.escape(out_raw)}</pre></div>'
                if out_raw
                else ""
            )
            out_note = (
                f'<div class="sl-output-note"><strong>🔍 결과 읽기:</strong> {inline_md(slide["output_note"])}</div>'
                if slide.get("output_note")
                else ""
            )
            split_cls = _code_split_class(slide.get("code", ""))
            body_inner = f"""          {banner_html}
          <div class="{split_cls}">
            <div class="sl-code-panel">
              <div class="sl-code-head"><span>{html.escape(slide.get("code_label", "Python · 핵심 코드"))}</span><div class="sl-code-actions"><button type="button" class="sl-expand-btn" title="코드 전체 폭 확대/복원 (C)">⤢ 코드 확대 (C)</button><button type="button" class="sl-copy-btn">복사</button></div></div>
              <pre><code data-lang="{html.escape(code_lang)}">{code_html}</code></pre>
            </div>
            <div class="sl-code-side">
              {bullets_card}
              {out_box}
              {out_note}
            </div>
          </div>"""

    elif kind in ("todo", "handoff"):
        st_file = slide.get("student_file") or spec.get("notebook_student") or "학생용 실습 파일"
        st_nb_path = _extract_first_ipynb(st_file) or _extract_first_ipynb(spec.get("notebook_student"))
        nb_attr = f' data-nb-path="{html.escape(st_nb_path)}"' if st_nb_path else ""
        mins = int(slide.get("timer_minutes", 10))
        todos_list = slide.get("todos") or slide.get("steps") or []
        study_items = slide.get("study_items") or []
        todos_li = "".join(f"<li>{inline_md(t)}</li>" for t in todos_list[:4])
        pitfall_txt = inline_md(slide.get("pitfall", "빈칸 상태로 전체 실행(Run All)하지 말고, 위에서부터 셀 단위로 TODO를 채운 뒤 실행 결과를 확인하세요."))

        if study_items:
            study_li = "".join(f"<li>{inline_md(it)}</li>" for it in study_items[:4])
            body_inner = f"""          <div class="todo-layout todo-2track">
            <div class="todo-main-card">
              <div class="sl-card-tag" style="color:var(--sl-emerald);font-size:15px;">🏫 수업 중 함께 푸는 핵심 실습 (타이머)</div>
              <div class="todo-file-bar"{nb_attr}><span class="todo-file-path">📂 {html.escape(st_file)}</span></div>
              <ul class="todo-steps">{todos_li}</ul>
              <div class="timer-card timer-compact" data-default-sec="{mins * 60}">
                <div class="timer-display">{mins:02d}:00</div>
                <div class="timer-presets">
                  <button type="button" class="timer-btn" data-timer-min="5">5분</button>
                  <button type="button" class="timer-btn" data-timer-min="10">10분</button>
                  <button type="button" class="timer-btn" data-timer-min="15">15분</button>
                </div>
                <div class="timer-actions">
                  <button type="button" class="timer-btn primary" data-timer-toggle="1">▶ 시작</button>
                  <button type="button" class="timer-btn" data-timer-reset="1">↺ 리셋</button>
                </div>
              </div>
            </div>
            <div class="todo-side-col">
              <div class="todo-study-card">
                <div class="sl-card-tag" style="color:var(--sl-brand);font-size:15px;">📚 스터디 · 자습 완주 미션 (백지 훈련 포함)</div>
                <ul class="todo-study-steps">{study_li}</ul>
              </div>
              <div class="pitfall-mini">
                <strong>⚠️ 단골 실수 &amp; 힌트 가이드</strong>
                {pitfall_txt}
              </div>
            </div>
          </div>"""
        else:
            body_inner = f"""          <div class="todo-layout">
            <div class="todo-main-card">
              <div class="sl-card-tag" style="color:var(--sl-emerald);font-size:15px;">✏️ 지금 학생용 파일을 열어 직접 코드를 작성하세요</div>
              <div class="todo-file-bar"{nb_attr}><span class="todo-file-path">📂 {html.escape(st_file)}</span></div>
              <ul class="todo-steps">{todos_li}</ul>
            </div>
            <div class="todo-side-col">
              <div class="timer-card" data-default-sec="{mins * 60}">
                <div class="timer-label">⏱️ 실습 제한 시간 타이머</div>
                <div class="timer-display">{mins:02d}:00</div>
                <div class="timer-presets">
                  <button type="button" class="timer-btn" data-timer-min="5">5분</button>
                  <button type="button" class="timer-btn" data-timer-min="10">10분</button>
                  <button type="button" class="timer-btn" data-timer-min="15">15분</button>
                </div>
                <div class="timer-actions">
                  <button type="button" class="timer-btn primary" data-timer-toggle="1">▶ 시작</button>
                  <button type="button" class="timer-btn" data-timer-reset="1">↺ 리셋</button>
                </div>
              </div>
              <div class="pitfall-mini">
                <strong>⚠️ 단골 실수 &amp; 힌트 가이드</strong>
                {pitfall_txt}
              </div>
            </div>
          </div>"""

    elif kind == "table":
        headers = slide.get("headers", [])
        rows = slide.get("rows", [])
        th_html = "".join(f"<th>{inline_md(h)}</th>" for h in headers)
        trs_html = "".join(
            "<tr>" + "".join(f"<td>{inline_md(cell)}</td>" for cell in row) + "</tr>"
            for row in rows[:7]
        )
        body_inner = f"""          {banner_html}
          <div class="sl-table-wrap">
            <table class="sl-table">
              <thead><tr>{th_html}</tr></thead>
              <tbody>{trs_html}</tbody>
            </table>
          </div>"""

    elif kind == "summary":
        tks_html = "".join(f"<li>{inline_md(t)}</li>" for t in slide.get("takeaways", [])[:4])
        sm = slide.get("study_mission", {}) or {}
        reading = inline_md(sm.get("reading", "웹 교재 본문과 출력 해설(.output-note)을 정독하며 개념을 복습하세요."))
        drill = inline_md(sm.get("blank_drill", "하단 백지 훈련 코딩을 스스로 작성한 뒤 <details> 강사 참고 풀이와 비교하세요."))
        nxt = inline_md(sm.get("next_preview", "다음 강의로 이어집니다."))
        nxt_btn = (
            f'<div style="margin-top:auto;padding-top:10px;"><a class="chrome-btn active" style="font-size:16px;padding:10px 18px;" href="{html.escape(next_deck_href)}">다음 강의 슬라이드 열기 →</a></div>'
            if next_deck_href
            else ""
        )
        body_inner = f"""          <div class="grid-2">
            <div class="sl-card tone-brand">
              <div class="sl-card-tag">KEY TAKEAWAYS</div>
              <h3 class="sl-card-title">오늘 수업 핵심 3가지</h3>
              <ul class="sl-bullets">{tks_html}</ul>
            </div>
            <div class="sl-card tone-solution">
              <div class="sl-card-tag">SELF-STUDY &amp; BLANK DRILL</div>
              <h3 class="sl-card-title">🏠 스터디 · 자습 시간 체크리스트</h3>
              <ul class="sl-bullets">
                <li><strong>📖 웹 교재 정독:</strong> {reading}</li>
                <li><strong>✍️ 백지 훈련 코딩:</strong> {drill}</li>
                <li><strong>🔜 다음 연결:</strong> {nxt}</li>
              </ul>
              {nxt_btn}
            </div>
          </div>"""

    else:  # concept (2-column, 3-column, or single card)
        cols = slide.get("columns", [])
        if len(cols) >= 3:
            grid_cls = "grid-3"
            cols = cols[:3]
        elif len(cols) == 2:
            grid_cls = "grid-2"
        else:
            grid_cls = ""

        if cols:
            cards_html = []
            for col in cols:
                tone = col.get("tone", "")
                tone_cls = f" tone-{tone}" if tone in ("problem", "solution", "brand", "amber") else ""
                tag_html = f'<div class="sl-card-tag">{inline_md(col["tag"])}</div>' if col.get("tag") else ""
                ctitle = f'<h3 class="sl-card-title">{inline_md(col["title"])}</h3>' if col.get("title") else ""
                cbullets = "".join(f"<li>{inline_md(b)}</li>" for b in col.get("bullets", [])[:5])
                cards_html.append(
                    f'<div class="sl-card{tone_cls}">{tag_html}{ctitle}<ul class="sl-bullets">{cbullets}</ul></div>'
                )
            inner_cards = f'<div class="{grid_cls}">{"".join(cards_html)}</div>' if grid_cls else "".join(cards_html)
        else:
            b_list = "".join(f"<li>{inline_md(b)}</li>" for b in slide.get("bullets", [])[:5])
            inner_cards = f'<div class="sl-card"><ul class="sl-bullets">{b_list}</ul></div>'

        body_inner = f"""          {banner_html}
          {inner_cards}"""

    slide_cls = "slide-todo" if kind == "handoff" else f"slide-{html.escape(kind)}"
    return f"""      <section class="slide {slide_cls}"{anchor_attr}>
{top_html}
        <div class="slide-body">
{body_inner}
        </div>
        <aside class="speaker-notes">{notes_html}</aside>
      </section>"""


def render_deck_file(
    spec_path: Path,
    prev_next_map: dict[str, tuple[str | None, str | None]],
) -> Path:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    rel_path = spec["rel_path"].lstrip("/")
    slide_web_rel = f"slides/{rel_path}"
    out_path = WEB_DIR / slide_web_rel
    out_path.parent.mkdir(parents=True, exist_ok=True)

    css_href = rel_url(slide_web_rel, "assets/css/slides.css")
    syntax_hl_href = rel_url(slide_web_rel, "assets/js/syntax-hl.js")
    js_href = rel_url(slide_web_rel, "assets/js/slides.js")
    hub_href = rel_url(slide_web_rel, "slides/index.html")
    textbook_href = rel_url(slide_web_rel, rel_path)

    prev_rel, next_rel = prev_next_map.get(rel_path, (None, None))
    # 선택 실습을 마친 뒤 정규 수업에 복귀하는 덱은 해당 수업으로 연결한다.
    next_rel = spec.get("return_to_deck", next_rel)
    prev_deck_href = rel_url(slide_web_rel, f"slides/{prev_rel}") if prev_rel else None
    next_deck_href = rel_url(slide_web_rel, f"slides/{next_rel}") if next_rel else None

    slides_data = spec.get("slides", [])
    slides_rendered = "\n".join(
        render_single_slide(s, i, len(slides_data), spec, slide_web_rel, next_deck_href)
        for i, s in enumerate(slides_data)
    )

    prev_deck_btn = (
        f'<a class="chrome-btn" href="{html.escape(prev_deck_href)}" title="이전 강의 슬라이드 덱">⏮ 이전 덱</a>'
        if prev_deck_href
        else ""
    )
    next_deck_btn = (
        f'<a class="chrome-btn" href="{html.escape(next_deck_href)}" title="다음 강의 슬라이드 덱">다음 덱 ⏭</a>'
        if next_deck_href
        else ""
    )

    textbook_page_file = WEB_DIR / rel_path
    has_simulator = False
    if textbook_page_file.exists():
        tb_raw = textbook_page_file.read_text(encoding="utf-8", errors="ignore")
        has_simulator = ('class="micro-lab' in tb_raw) or ('class="wf-sim' in tb_raw)

    sim_btn_html = (
        '\n      <button type="button" class="chrome-btn" id="btn-sim-modal" title="교재 라이브 시뮬레이터 모달 시연 (M)">🎛️ 시뮬레이터 (M)</button>'
        if has_simulator
        else ""
    )

    doc_title = f"[슬라이드] {spec.get('title', rel_path)} — 한경 × 토스뱅크 LLM 과정"

    page_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(doc_title)}</title>
  <link rel="stylesheet" href="{html.escape(css_href)}" />
</head>
<body data-deck-id="/{html.escape(slide_web_rel)}" data-textbook-page="/{html.escape(rel_path)}">
  <header class="deck-chrome-top">
    <div class="chrome-left">
      <a class="chrome-brand" href="{html.escape(hub_href)}">
        <span class="chrome-brand-badge">SLIDES</span>
        <span>한경 × 토스뱅크 LLM</span>
      </a>
      <span class="chrome-deck-title">{html.escape(spec.get("unit_badge", ""))} · {html.escape(spec.get("title", ""))}</span>
    </div>
    <div class="chrome-right">
      <a class="chrome-btn" id="btn-textbook-link" href="{html.escape(textbook_href)}" title="현재 섹션에 대응하는 웹 교재 본문으로 이동">📖 웹 교재</a>{sim_btn_html}
      <button type="button" class="chrome-btn" id="btn-overview" title="전체 장표 그리드 (O / G)">⊞ 전체보기</button>
      <button type="button" class="chrome-btn" id="btn-fullscreen" title="전체화면 발표 (F)">⛶ 전체화면</button>
      <details class="chrome-more-menu">
        <summary class="chrome-btn" title="발표자 노트 · 발표자 콘솔 · PDF · 테마 도구">⋯ 도구</summary>
        <div class="chrome-more-popover">
          <button type="button" class="chrome-btn" id="btn-toggle-notes" title="강사용 발표자 노트 하단 패널 (N / S)">🎙️ 발표노트 (N)</button>
          <button type="button" class="chrome-btn" id="btn-presenter" title="듀얼 모니터용 발표자 콘솔 새 창 (P)">🖥️ 발표자창 (P)</button>
          <button type="button" class="chrome-btn" id="btn-print-pdf" title="16:9 PDF로 인쇄/저장">🖨️ PDF 인쇄</button>
          <button type="button" class="chrome-btn" id="btn-toggle-theme" title="라이트/다크 테마 전환 (T)">🌙 다크</button>
        </div>
      </details>
    </div>
  </header>

  <main class="deck-viewport">
    <div class="deck-stage">
{slides_rendered}
    </div>
  </main>

  <footer class="deck-chrome-bottom">
    <div class="deck-progress-track"><div class="deck-progress-fill" id="deck-progress-fill"></div></div>
    <div class="nav-controls">
      {prev_deck_btn}
      {next_deck_btn}
    </div>
    <div class="nav-controls">
      <button type="button" class="chrome-btn" id="btn-prev-slide" title="이전 슬라이드 (←)">◀ 이전</button>
      <span class="slide-counter" id="slide-counter">1 / {len(slides_data)}</span>
      <button type="button" class="chrome-btn" id="btn-next-slide" title="다음 슬라이드 (→ / Space)">다음 ▶</button>
    </div>
    <div style="font-size:12px;color:#94a3b8;">단축키: <strong>←/→</strong> 이동 · <strong>R</strong> 정답공개 · <strong>M</strong> 시뮬레이터 · <strong>N</strong> 노트 · <strong>Z</strong> 도식확대 · <strong>C</strong> 코드확대 · <strong>B</strong> 블랙 · <strong>L</strong> 레이저 · <strong>O</strong> 조감도</div>
  </footer>

  <section class="speaker-notes-drawer" id="speaker-notes-drawer" aria-label="강사용 발표자 노트">
    <div class="notes-drawer-head">
      <span>🎙️ 강사용 발표자 노트 (단축키 N / S 토글 · P 새 창)</span>
      <button type="button" class="chrome-btn" id="btn-close-notes">닫기 ✕</button>
    </div>
    <div class="notes-drawer-body" id="notes-drawer-body"></div>
  </section>

  <div class="svg-lightbox" id="svg-lightbox" aria-label="SVG 애니메이션 전체화면 확대">
    <div class="svg-lightbox-bar">
      <span>🔍 휠 확대(100~250%) · 드래그 이동 · 더블 클릭 리셋</span>
      <button type="button" id="btn-lb-zoom-out" title="축소">−</button>
      <span class="svg-lightbox-zoom-pct" id="svg-lightbox-zoom-pct">100%</span>
      <button type="button" id="btn-lb-zoom-in" title="확대">+</button>
      <button type="button" id="btn-lb-reset" title="100% 리셋">리셋</button>
      <button type="button" id="btn-lb-close" title="닫기 (Esc)">닫기 ✕</button>
    </div>
    <div class="svg-lightbox-inner"><img id="svg-lightbox-img" src="" alt="확대된 다이어그램" /></div>
  </div>

  <div class="overview-modal" id="overview-modal" aria-label="슬라이드 전체 조감도">
    <div class="overview-head">
      <h2 style="margin:0;font-size:20px;">⊞ 슬라이드 전체 조감도 ({len(slides_data)}장) — 클릭하여 이동</h2>
      <button type="button" class="chrome-btn" id="btn-close-overview">닫기 (Esc)</button>
    </div>
    <div class="overview-grid" id="overview-grid"></div>
  </div>

  <div class="blackout-overlay" id="blackout-overlay" aria-hidden="true"><span>화면 가림 모드 (B 또는 Esc로 복귀)</span></div>
  <div class="laser-dot" id="laser-dot"></div>
  <script src="{html.escape(syntax_hl_href)}"></script>
  <script src="{html.escape(js_href)}"></script>
</body>
</html>
"""
    out_path.write_text(page_html, encoding="utf-8")
    return out_path


def build_slides_portal_hub() -> Path:
    """web/slides/index.html 전체 강의 슬라이드 포털 허브를 생성합니다."""
    app_js = (WEB_DIR / "assets" / "js" / "app.js").read_text(encoding="utf-8")
    # 그룹별로 묶기 위해 COURSE_NAV 그룹 헤더와 아이템 파싱
    group_blocks = re.split(r'group:\s*"([^"]+)"', app_js)[1:]
    groups_html: list[str] = []
    total_decks = 0
    total_slides = 0

    for i in range(0, len(group_blocks), 2):
        g_title = group_blocks[i]
        g_body = group_blocks[i + 1]
        items = re.findall(r'\{\s*title:\s*"([^"]+)"\s*,\s*path:\s*"(/[^"]+\.html)"\s*\}', g_body)
        cards: list[str] = []
        for it_title, it_path in items:
            if it_path == "/index.html" or it_path.endswith("/reading-guide.html"):
                continue
            rel = it_path.lstrip("/")
            spec_file = SPEC_ROOT / (rel[:-5] + ".json")
            slide_count = 0
            unit_badge = ""
            elective_badge = ""
            has_todo = False
            if spec_file.exists():
                sp = json.loads(spec_file.read_text(encoding="utf-8"))
                slide_count = len(sp.get("slides", []))
                unit_badge = sp.get("unit_badge", "")
                elective_badge = sp.get("elective_badge", "")
                has_todo = any((s.get("kind") or s.get("type")) in ("todo", "handoff") for s in sp.get("slides", []))
            deck_file = SLIDES_ROOT / rel
            if deck_file.exists():
                total_decks += 1
                total_slides += slide_count
            meta_tags = [f"<span>{slide_count}장</span>"] if slide_count else ["<span>준비중</span>"]
            if unit_badge:
                meta_tags.insert(0, f"<span>{html.escape(unit_badge)}</span>")
            if elective_badge:
                meta_tags.append(f'<span class="tag-amber">{html.escape(elective_badge)}</span>')
            if has_todo:
                meta_tags.append('<span class="tag-emerald">✏️ #TODO 실습</span>')

            cards.append(
                f"""          <div class="hub-card" data-search="{html.escape((g_title + ' ' + it_title + ' ' + rel).lower())}">
            <div class="hub-card-meta">{' · '.join(meta_tags)}</div>
            <a class="hub-card-title" href="./{html.escape(rel)}">🎬 {html.escape(it_title)}</a>
            <div class="hub-card-links">
              <a href="./{html.escape(rel)}">슬라이드 발표 열기 →</a>
              <a href="../{html.escape(rel)}" class="muted">📖 웹 교재 본문</a>
            </div>
          </div>"""
            )
        if cards:
            groups_html.append(
                f"""      <section class="hub-group">
        <h2 class="hub-group-title">{html.escape(g_title)} <small>({len(cards)}개 덱)</small></h2>
        <div class="hub-grid">
{chr(10).join(cards)}
        </div>
      </section>"""
            )

    hub_path = SLIDES_ROOT / "index.html"
    hub_path.parent.mkdir(parents=True, exist_ok=True)
    hub_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>강의 슬라이드 전체 포털 ({total_decks}개 덱 · {total_slides}장) — 2027 한경 × 토스뱅크 LLM 과정</title>
  <style>
    :root {{
      --bg: #f8fafc; --card: #ffffff; --border: #e2e8f0; --text: #0f172a;
      --sec: #475569; --brand: #2563eb; --brand-soft: #eff6ff;
    }}
    [data-theme="dark"] {{
      --bg: #020617; --card: #0f172a; --border: #1e293b; --text: #f8fafc;
      --sec: #94a3b8; --brand: #60a5fa; --brand-soft: rgba(37,99,235,0.18);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: var(--bg); color: var(--text);
      font-family: "Pretendard", -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", sans-serif;
      line-height: 1.55;
    }}
    .topbar {{
      position: sticky; top: 0; z-index: 50; background: rgba(15,23,42,0.94); color: #f8fafc;
      padding: 12px 24px; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
    }}
    .topbar a {{ color: #e2e8f0; text-decoration: none; font-weight: 700; font-size: 14px; }}
    .wrap {{ max-width: 1320px; margin: 0 auto; padding: 32px 24px 72px; }}
    .hero {{
      background: var(--card); border: 1px solid var(--border); border-radius: 18px;
      padding: 28px 32px; margin-bottom: 28px;
    }}
    .hero h1 {{ margin: 8px 0 10px; font-size: 28px; }}
    .hero p {{ margin: 0 0 16px; color: var(--sec); font-size: 15.5px; }}
    .shortcuts {{
      display: flex; flex-wrap: wrap; gap: 8px; font-size: 13px; color: var(--sec); margin-bottom: 16px;
    }}
    .shortcuts code {{
      background: var(--brand-soft); color: var(--brand); padding: 2px 7px; border-radius: 5px; font-weight: 700;
    }}
    .search-input {{
      width: 100%; max-width: 520px; padding: 11px 15px; border-radius: 10px;
      border: 1.5px solid var(--border); background: var(--bg); color: var(--text); font-size: 15px;
    }}
    .hub-group {{ margin-bottom: 34px; }}
    .hub-group-title {{ font-size: 19px; border-bottom: 2px solid var(--border); padding-bottom: 8px; margin-bottom: 14px; }}
    .hub-group-title small {{ color: var(--sec); font-weight: 600; font-size: 14px; }}
    .hub-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px; }}
    .hub-card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 12px;
      padding: 15px 17px; display: flex; flex-direction: column; gap: 8px;
      transition: border-color 0.15s, transform 0.12s;
    }}
    .hub-card:hover {{ border-color: var(--brand); transform: translateY(-2px); }}
    .hub-card-meta {{ font-size: 12px; color: var(--sec); font-weight: 600; }}
    .tag-emerald {{ color: #059669; font-weight: 700; }}
    .tag-amber {{ color: #d97706; font-weight: 700; }}
    .hub-card-title {{ color: var(--text); text-decoration: none; font-weight: 800; font-size: 15px; line-height: 1.4; }}
    .hub-card-title:hover {{ color: var(--brand); }}
    .hub-card-links {{ display: flex; justify-content: space-between; font-size: 12.5px; margin-top: auto; padding-top: 6px; }}
    .hub-card-links a {{ color: var(--brand); text-decoration: none; font-weight: 700; }}
    .hub-card-links a.muted {{ color: var(--sec); font-weight: 600; }}
  </style>
</head>
<body>
  <header class="topbar">
    <div><strong>🎬 2027 한국경제신문 × 토스뱅크 LLM 과정 — 강의 슬라이드 포털</strong> ({total_decks}개 덱 · 총 {total_slides}장)</div>
    <div style="display:flex;gap:14px;align-items:center;">
      <a href="../index.html">📖 학생용 웹 교재 홈으로 →</a>
      <button type="button" id="hub-theme-btn" style="background:rgba(255,255,255,0.12);color:#fff;border:1px solid rgba(255,255,255,0.25);border-radius:7px;padding:5px 11px;cursor:pointer;font-weight:700;">🌙 다크</button>
    </div>
  </header>
  <main class="wrap">
    <section class="hero">
      <div style="font-size:13px;font-weight:800;color:var(--brand);">16:9 LIVE SVG ANIMATION &amp; HANDS-ON LAB SLIDES</div>
      <h1>전·후반부 · 바이브 코딩 · 심화 부록 강의 슬라이드 ({total_decks}개 덱 · {total_slides}장)</h1>
      <p>교재의 모든 한국어 SVG 애니메이션 실시간 재생, 핵심 코드(15줄 이내) &amp; 실행 출력 비교, 학생용 <code># TODO</code> 노트북 타이머 전환 장표, 강사용 발표자 노트가 1:1로 연동되어 있습니다.</p>
      <p><strong>개강 오리엔테이션</strong>　<a href="../roadmap.html">24주 로드맵 발표하기</a>　·　<a href="../roadmap.pdf" download>학생용 PDF</a></p>
      <div class="shortcuts">
        <span>발표 단축키:</span>
        <span><code>←/→/Space</code> 이동</span>
        <span><code>N</code> 또는 <code>S</code> 발표자 노트</span>
        <span><code>P</code> 듀얼 모니터 발표자 창</span>
        <span><code>Z</code> SVG 전체 확대(휠 줌)</span>
        <span><code>C</code> 코드 전체 폭 확대</span>
        <span><code>B</code> 블랙스크린</span>
        <span><code>O</code> 슬라이드 조감도</span>
        <span><code>L</code> 레이저 포인터</span>
        <span><code>F</code> 전체화면</span>
        <span><code>T</code> 라이트/다크</span>
      </div>
      <input type="search" id="hub-search" class="search-input" placeholder="🔍 단원, 강의명, 키워드(예: Kiwi, MCP, RAGAS, Text-to-SQL, MP-09) 검색..." />
    </section>
{chr(10).join(groups_html)}
  </main>
  <script>
    const saved = localStorage.getItem("hk_toss_theme") || localStorage.getItem("hk_toss_slide_theme") || "light";
    document.documentElement.setAttribute("data-theme", saved);
    const tBtn = document.getElementById("hub-theme-btn");
    tBtn.textContent = saved === "dark" ? "☀️ 라이트" : "🌙 다크";
    tBtn.onclick = () => {{
      const nxt = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", nxt);
      localStorage.setItem("hk_toss_theme", nxt);
      tBtn.textContent = nxt === "dark" ? "☀️ 라이트" : "🌙 다크";
    }};
    document.getElementById("hub-search").addEventListener("input", function() {{
      const q = this.value.trim().toLowerCase();
      document.querySelectorAll(".hub-group").forEach((grp) => {{
        let vis = 0;
        grp.querySelectorAll(".hub-card").forEach((c) => {{
          const ok = !q || (c.getAttribute("data-search") || "").includes(q);
          c.style.display = ok ? "" : "none";
          if (ok) vis++;
        }});
        grp.style.display = vis > 0 ? "" : "none";
      }});
    }});
  </script>
</body>
</html>
"""
    hub_path.write_text(hub_html, encoding="utf-8")
    return hub_path


def main() -> None:
    parser = argparse.ArgumentParser(description="16:9 웹 강의 슬라이드 렌더러")
    parser.add_argument("--unit", help="쉼표로 구분한 단원 필터 (예: unit-01,unit-02 또는 appendix)")
    parser.add_argument("--all", action="store_true", help="모든 JSON 명세 렌더링")
    parser.add_argument("--build-hub", action="store_true", help="web/slides/index.html 포털 허브 빌드")
    args = parser.parse_args()

    prev_next_map: dict[str, tuple[str | None, str | None]] = {}
    for track in deck_tracks():
        for i, rel in enumerate(track):
            prev_rel = track[i - 1] if i > 0 else None
            next_rel = track[i + 1] if i + 1 < len(track) else None
            prev_next_map[rel] = (prev_rel, next_rel)

    units_filter = {u.strip() for u in args.unit.split(",") if u.strip()} if args.unit else None

    spec_files = sorted(SPEC_ROOT.rglob("*.json")) if SPEC_ROOT.exists() else []
    rendered_count = 0
    for sf in spec_files:
        rel_json = sf.relative_to(SPEC_ROOT).as_posix()
        rel_html = rel_json[:-5] + ".html"
        if not args.all and units_filter and not unit_matches(rel_html, units_filter):
            continue
        render_deck_file(sf, prev_next_map)
        rendered_count += 1

    print(f"Rendered {rendered_count} slide decks.")
    if args.build_hub:
        hub = build_slides_portal_hub()
        print(f"Built slide portal hub: {hub.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
