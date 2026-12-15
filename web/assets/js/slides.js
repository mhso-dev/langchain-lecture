/* ==========================================================================
   2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정
   16:9 인터랙티브 웹 강의 슬라이드 런타임 (slides.js)
   - 키보드: ←/→/Space/PageUp/PageDown/Home/End 이동
   - 단축키: N 또는 S (발표자 노트), P (듀얼 모니터 발표자 창), Z (SVG 확대·휠 줌/드래그 팬),
             C (코드 전체 폭 확대), B (블랙스크린 토글), O 또는 G (전체 슬라이드 그리드),
             F (전체화면), L (레이저 포인터), T (라이트/다크 테마)
   - 실습 타이머 위젯 · VS Code 문법 하이라이팅 · code-hl[data-tip] 해설 팝업 · 3탭 동기화
   ========================================================================== */
(function () {
  "use strict";

  const PY_KW = new Set([
    "import", "from", "as", "def", "class", "return", "yield", "async", "await",
    "if", "elif", "else", "for", "while", "break", "continue", "pass", "in", "not",
    "and", "or", "is", "with", "try", "except", "finally", "raise", "assert",
    "lambda", "True", "False", "None", "match", "case", "SELECT", "FROM", "WHERE",
    "JOIN", "LEFT", "GROUP", "BY", "ORDER", "LIMIT", "WITH", "RECURSIVE", "MATCH",
    "RETURN", "MERGE", "CREATE", "const", "let", "function", "export"
  ]);

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function highlightSegment(raw) {
    const tokenRe = /(#[^\n]*|\/\/[^\n]*|"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|@[A-Za-z_][A-Za-z0-9_.]*|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b)/g;
    let out = "";
    let last = 0;
    let m;
    while ((m = tokenRe.exec(raw)) !== null) {
      out += escapeHtml(raw.slice(last, m.index));
      const tok = m[0];
      if (tok.startsWith("#") || tok.startsWith("//")) {
        out += '<span class="tok-com">' + escapeHtml(tok) + "</span>";
      } else if (tok.startsWith('"') || tok.startsWith("'")) {
        out += '<span class="tok-str">' + escapeHtml(tok) + "</span>";
      } else if (tok.startsWith("@")) {
        out += '<span class="tok-dec">' + escapeHtml(tok) + "</span>";
      } else if (/^\d/.test(tok)) {
        out += '<span class="tok-num">' + escapeHtml(tok) + "</span>";
      } else if (PY_KW.has(tok)) {
        out += '<span class="tok-kw">' + escapeHtml(tok) + "</span>";
      } else {
        const after = raw.slice(m.index + tok.length);
        if (/^\s*\(/.test(after)) {
          out += '<span class="tok-fn">' + escapeHtml(tok) + "</span>";
        } else {
          out += escapeHtml(tok);
        }
      }
      last = m.index + tok.length;
    }
    out += escapeHtml(raw.slice(last));
    return out;
  }

  function highlightCodeBlocks() {
    document.querySelectorAll(".sl-code-panel pre code").forEach((codeEl) => {
      if (codeEl.dataset.highlighted === "1") return;
      codeEl.dataset.highlighted = "1";
      const children = Array.from(codeEl.childNodes);
      let html = "";
      children.forEach((node) => {
        if (node.nodeType === Node.TEXT_NODE) {
          html += highlightSegment(node.nodeValue || "");
        } else if (node.nodeType === Node.ELEMENT_NODE && node.classList.contains("code-hl")) {
          const tip = (node.getAttribute("data-tip") || "").replace(/"/g, "&quot;");
          html += '<span class="code-hl" data-tip="' + tip + '">' + highlightSegment(node.textContent || "") + "</span>";
        } else {
          html += highlightSegment(node.textContent || "");
        }
      });
      codeEl.innerHTML = html;
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    const slides = Array.from(document.querySelectorAll(".deck-stage > .slide"));
    if (!slides.length) return;

    const stage = document.querySelector(".deck-stage");
    const viewport = document.querySelector(".deck-viewport");
    const counterEl = document.getElementById("slide-counter");
    const progressEl = document.getElementById("deck-progress-fill");
    const notesBodyEl = document.getElementById("notes-drawer-body");
    const notesBtn = document.getElementById("btn-toggle-notes");
    const themeBtn = document.getElementById("btn-toggle-theme");
    const overviewModal = document.getElementById("overview-modal");
    const overviewGrid = document.getElementById("overview-grid");
    const lightbox = document.getElementById("svg-lightbox");
    const lightboxInner = lightbox ? lightbox.querySelector(".svg-lightbox-inner") : null;
    const lightboxImg = document.getElementById("svg-lightbox-img");
    const lightboxZoomPct = document.getElementById("svg-lightbox-zoom-pct");
    const blackoutOverlay = document.getElementById("blackout-overlay");
    const laserDot = document.getElementById("laser-dot");

    const THEME_KEY = "hk_toss_theme";
    const LEGACY_THEME_KEY = "hk_toss_slide_theme";
    const AGENT_KEY = "hk_toss_preferred_agent";
    const LEGACY_AGENT_KEY = "hk_toss_agent_tab";

    const deckId = document.body.getAttribute("data-deck-id") || location.pathname;
    let channel = null;
    try {
      if ("BroadcastChannel" in window) {
        channel = new BroadcastChannel("hk_toss_slides_sync");
      }
    } catch (_) {
      channel = null;
    }
    let presenterWin = null;

    // 테마 복원 (app.js와 hk_toss_theme 공유, 구 hk_toss_slide_theme 폴백 지원)
    const savedTheme =
      localStorage.getItem(THEME_KEY) ||
      localStorage.getItem(LEGACY_THEME_KEY) ||
      "light";
    document.documentElement.setAttribute("data-theme", savedTheme);
    if (themeBtn) themeBtn.textContent = savedTheme === "dark" ? "☀️ 라이트" : "🌙 다크";

    highlightCodeBlocks();

    // 72자 이상 줄이 있는 코드 블록에 .code-compact 자동 부여 (런타임 보강)
    document.querySelectorAll(".code-split").forEach((splitEl) => {
      if (splitEl.classList.contains("code-compact")) return;
      const codeEl = splitEl.querySelector(".sl-code-panel pre code");
      if (!codeEl) return;
      const lines = (codeEl.textContent || "").split("\n");
      if (lines.some((line) => line.length >= 72)) {
        splitEl.classList.add("code-compact");
      }
    });

    let currentIdx = 0;
    const hashMatch = location.hash.match(/^#slide-(\d+)$/);
    if (hashMatch) {
      const n = parseInt(hashMatch[1], 10) - 1;
      if (n >= 0 && n < slides.length) currentIdx = n;
    }

    function fitStage() {
      if (!stage || !viewport) return;
      if (window.matchMedia("print").matches) {
        stage.style.transform = "none";
        return;
      }
      const rect = viewport.getBoundingClientRect();
      const padX = 28;
      const padY = 20;
      const scale = Math.max(0.2, Math.min((rect.width - padX) / 1600, (rect.height - padY) / 900));
      stage.style.transform = "scale(" + scale.toFixed(4) + ")";
    }

    function getSlideTitle(slideEl, idx) {
      const h = slideEl.querySelector(".cover-title, .slide-title");
      return h ? h.textContent.trim() : "Slide " + (idx + 1);
    }

    function getSlideNotesHtml(slideEl) {
      const aside = slideEl.querySelector("aside.speaker-notes");
      return aside ? aside.innerHTML.trim() : "<p>이 장표의 별도 발표자 노트가 없습니다.</p>";
    }

    function buildSyncPayload() {
      const nextSlide = slides[currentIdx + 1] || null;
      return {
        type: "hk_toss_slides_sync",
        deckId: deckId,
        index: currentIdx,
        total: slides.length,
        title: getSlideTitle(slides[currentIdx], currentIdx),
        nextTitle: nextSlide ? getSlideTitle(nextSlide, currentIdx + 1) : "마지막 슬라이드입니다",
        notesHtml: getSlideNotesHtml(slides[currentIdx]),
      };
    }

    function broadcastState() {
      const payload = buildSyncPayload();
      if (channel) {
        try {
          channel.postMessage(payload);
        } catch (_) {}
      }
      if (presenterWin && !presenterWin.closed) {
        try {
          presenterWin.postMessage(payload, "*");
        } catch (_) {}
      }
    }

    function handleSyncMessage(d) {
      if (!d || d.deckId !== deckId) return;
      if (d.cmd === "goto" && typeof d.index === "number") {
        const clamped = Math.max(0, Math.min(slides.length - 1, d.index));
        if (clamped !== currentIdx) {
          goTo(clamped, false);
        } else {
          broadcastState();
        }
      } else if (d.cmd === "request_sync") {
        broadcastState();
      } else if (d.cmd === "toggle_blackout") {
        toggleBlackout();
      }
    }

    function goTo(idx, skipBroadcast) {
      if (idx < 0) idx = 0;
      if (idx >= slides.length) idx = slides.length - 1;
      currentIdx = idx;
      slides.forEach((s, i) => s.classList.toggle("active", i === currentIdx));
      if (counterEl) counterEl.textContent = (currentIdx + 1) + " / " + slides.length;
      if (progressEl) {
        const pct = slides.length > 1 ? ((currentIdx + 1) / slides.length) * 100 : 100;
        progressEl.style.width = pct.toFixed(1) + "%";
      }
      if (notesBodyEl) {
        notesBodyEl.innerHTML = getSlideNotesHtml(slides[currentIdx]);
      }
      history.replaceState(null, "", "#slide-" + (currentIdx + 1));
      if (overviewGrid) {
        Array.from(overviewGrid.children).forEach((c, i) => c.classList.toggle("current", i === currentIdx));
      }
      hideTipPopover();
      if (!skipBroadcast) broadcastState();
    }

    if (channel) {
      channel.addEventListener("message", (ev) => handleSyncMessage(ev.data));
    }
    window.addEventListener("message", (ev) => {
      const d = ev.data;
      if (d && d.type === "hk_toss_slides_sync") {
        handleSyncMessage(d);
      }
    });

    // 조감도 그리드 생성
    if (overviewGrid) {
      slides.forEach((s, idx) => {
        const card = document.createElement("div");
        card.className = "overview-card" + (idx === currentIdx ? " current" : "");
        const eyebrow = s.querySelector(".slide-eyebrow");
        const tag = eyebrow ? eyebrow.textContent.trim() : (idx === 0 ? "COVER" : "SLIDE");
        card.innerHTML =
          '<div class="overview-num">#' + (idx + 1) + " · " + escapeHtml(tag) + "</div>" +
          '<div class="overview-title">' + escapeHtml(getSlideTitle(s, idx)) + "</div>";
        card.addEventListener("click", () => {
          overviewModal.classList.remove("open");
          goTo(idx);
        });
        overviewGrid.appendChild(card);
      });
    }

    // 버튼 바인딩
    const prevBtn = document.getElementById("btn-prev-slide");
    const nextBtn = document.getElementById("btn-next-slide");
    if (prevBtn) prevBtn.addEventListener("click", () => goTo(currentIdx - 1));
    if (nextBtn) nextBtn.addEventListener("click", () => goTo(currentIdx + 1));

    function toggleNotes() {
      document.body.classList.toggle("notes-open");
      if (notesBtn) notesBtn.classList.toggle("active", document.body.classList.contains("notes-open"));
      setTimeout(fitStage, 30);
    }
    if (notesBtn) notesBtn.addEventListener("click", toggleNotes);

    const closeNotesBtn = document.getElementById("btn-close-notes");
    if (closeNotesBtn) closeNotesBtn.addEventListener("click", toggleNotes);

    function toggleOverview() {
      if (!overviewModal) return;
      overviewModal.classList.toggle("open");
    }
    const overviewBtn = document.getElementById("btn-overview");
    if (overviewBtn) overviewBtn.addEventListener("click", toggleOverview);
    const closeOverviewBtn = document.getElementById("btn-close-overview");
    if (closeOverviewBtn) closeOverviewBtn.addEventListener("click", toggleOverview);

    function toggleTheme() {
      const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", cur);
      localStorage.setItem(THEME_KEY, cur);
      if (themeBtn) themeBtn.textContent = cur === "dark" ? "☀️ 라이트" : "🌙 다크";
    }
    if (themeBtn) themeBtn.addEventListener("click", toggleTheme);

    function toggleFullscreen() {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(() => {});
      } else {
        document.exitFullscreen().catch(() => {});
      }
    }
    const fsBtn = document.getElementById("btn-fullscreen");
    if (fsBtn) fsBtn.addEventListener("click", toggleFullscreen);

    document.addEventListener("fullscreenchange", () => {
      document.body.classList.toggle("fullscreen-clean", Boolean(document.fullscreenElement));
      fitStage();
    });

    // 블랙스크린 토글 (B 키 — 강사 판서/질문 집중용)
    function toggleBlackout(forceState) {
      const next = typeof forceState === "boolean" ? forceState : !document.body.classList.contains("blackout-on");
      document.body.classList.toggle("blackout-on", next);
      if (blackoutOverlay) {
        blackoutOverlay.setAttribute("aria-hidden", next ? "false" : "true");
      }
    }
    if (blackoutOverlay) {
      blackoutOverlay.addEventListener("click", () => toggleBlackout(false));
    }

    // 코드 집중 확대 모드 (C 키 / 헤더 버튼)
    function getActiveCodeSplit() {
      const activeSlide = slides[currentIdx];
      if (!activeSlide) return null;
      return (
        activeSlide.querySelector(".sl-agent-tab-pane.active .code-split") ||
        activeSlide.querySelector(".code-split")
      );
    }

    function setCodeExpanded(splitEl, expanded) {
      if (!splitEl) return;
      splitEl.classList.toggle("code-expanded", expanded);
      const btn = splitEl.querySelector(".sl-expand-btn");
      if (btn) {
        btn.classList.toggle("active", expanded);
        btn.textContent = expanded ? "⤡ 해설 보기 (C)" : "⤢ 코드 확대 (C)";
      }
    }

    function toggleCodeFocus(targetSplit) {
      const splitEl = targetSplit || getActiveCodeSplit();
      if (!splitEl) return;
      setCodeExpanded(splitEl, !splitEl.classList.contains("code-expanded"));
    }

    document.querySelectorAll(".sl-expand-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const splitEl = btn.closest(".code-split");
        toggleCodeFocus(splitEl);
      });
    });

    const printBtn = document.getElementById("btn-print-pdf");
    if (printBtn) printBtn.addEventListener("click", () => window.print());

    // 듀얼 모니터 발표자 팝업 창 (P 키 · BroadcastChannel + window.opener/postMessage 양방향 폴백)
    function openPresenterPopup() {
      const win = window.open("", "hk_toss_presenter", "width=980,height=680");
      if (!win) return;
      presenterWin = win;
      const initialPayload = buildSyncPayload();
      const html = `<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8"><title>🎙️ 강사용 발표자 콘솔</title>
      <style>
        body{margin:0;padding:22px;background:#020617;color:#f8fafc;font-family:-apple-system,BlinkMacSystemFont,"Pretendard",sans-serif;display:flex;flex-direction:column;gap:16px;height:100vh;box-sizing:border-box;}
        .top{display:flex;justify-content:space-between;align-items:center;background:#0f172a;padding:14px 20px;border-radius:12px;border:1px solid #334155;gap:12px;flex-wrap:wrap;}
        .clock{font-family:monospace;font-size:28px;font-weight:800;color:#34d399;}
        .ctrls button{background:#2563eb;color:#fff;border:none;padding:9px 14px;border-radius:8px;font-size:14px;font-weight:700;cursor:pointer;margin-left:6px;}
        .ctrls button.secondary{background:#334155;}
        .meta{display:grid;grid-template-columns:1.3fr 1fr;gap:14px;}
        .box{background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px 20px;}
        .lbl{font-size:12px;font-weight:800;color:#60a5fa;text-transform:uppercase;margin-bottom:6px;}
        .val{font-size:20px;font-weight:800;}
        .notes{flex:1;background:#0f172a;border:2px solid #3b82f6;border-radius:14px;padding:20px 24px;overflow-y:auto;font-size:19px;line-height:1.68;}
        .notes strong{color:#fbbf24;}
      </style></head><body>
      <div class="top">
        <div><strong id="p-pos">1 / 1</strong> · 강사용 듀얼 모니터 발표자 창</div>
        <div class="clock" id="p-clock">00:00</div>
        <div class="ctrls">
          <button id="p-prev">◀ 이전 (←)</button>
          <button id="p-next">다음 (→) ▶</button>
          <button id="p-black" class="secondary">⬛ 화면가림 (B)</button>
        </div>
      </div>
      <div class="meta">
        <div class="box"><div class="lbl">현재 장표</div><div class="val" id="p-cur">-</div></div>
        <div class="box"><div class="lbl">다음 장표 미리보기</div><div class="val" id="p-nxt" style="color:#94a3b8;font-size:17px;">-</div></div>
      </div>
      <div class="notes" id="p-notes">슬라이드와 동기화 중...</div>
      <script>
        let ch = null;
        try {
          if ("BroadcastChannel" in window) ch = new BroadcastChannel("hk_toss_slides_sync");
        } catch (_) { ch = null; }
        const deckId = ${JSON.stringify(deckId)};
        let idx = ${currentIdx};
        const t0 = Date.now();
        setInterval(() => {
          const s = Math.floor((Date.now() - t0) / 1000);
          const mm = String(Math.floor(s / 60)).padStart(2, "0");
          const ss = String(s % 60).padStart(2, "0");
          document.getElementById("p-clock").textContent = mm + ":" + ss;
        }, 1000);
        function applySync(d) {
          if (!d || d.deckId !== deckId || typeof d.index !== "number") return;
          idx = d.index;
          document.getElementById("p-pos").textContent = (d.index + 1) + " / " + d.total;
          document.getElementById("p-cur").textContent = d.title;
          document.getElementById("p-nxt").textContent = d.nextTitle;
          document.getElementById("p-notes").innerHTML = d.notesHtml;
        }
        function sendCmd(payload) {
          const msg = Object.assign({ type: "hk_toss_slides_sync", deckId: deckId }, payload);
          if (ch) { try { ch.postMessage(msg); } catch (_) {} }
          if (window.opener && !window.opener.closed) {
            try { window.opener.postMessage(msg, "*"); } catch (_) {}
          }
        }
        if (ch) ch.onmessage = (e) => applySync(e.data);
        window.addEventListener("message", (e) => {
          if (e.data && e.data.type === "hk_toss_slides_sync") applySync(e.data);
        });
        document.getElementById("p-prev").onclick = () => sendCmd({ cmd: "goto", index: idx - 1 });
        document.getElementById("p-next").onclick = () => sendCmd({ cmd: "goto", index: idx + 1 });
        document.getElementById("p-black").onclick = () => sendCmd({ cmd: "toggle_blackout" });
        document.addEventListener("keydown", (e) => {
          if (e.key === "ArrowRight" || e.key === " ") { e.preventDefault(); sendCmd({ cmd: "goto", index: idx + 1 }); }
          else if (e.key === "ArrowLeft") { e.preventDefault(); sendCmd({ cmd: "goto", index: idx - 1 }); }
          else if (e.key === "b" || e.key === "B") { e.preventDefault(); sendCmd({ cmd: "toggle_blackout" }); }
        });
        applySync(${JSON.stringify(initialPayload)});
        sendCmd({ cmd: "request_sync" });
      <\/script></body></html>`;
      win.document.open();
      win.document.write(html);
      win.document.close();
      setTimeout(broadcastState, 120);
    }
    const presenterBtn = document.getElementById("btn-presenter");
    if (presenterBtn) presenterBtn.addEventListener("click", openPresenterPopup);

    // SVG 확대 라이트박스 (클릭 또는 Z 키 · 휠 줌 100%~250% · 더블클릭 리셋 · 드래그 팬)
    let lbZoom = 1;
    let lbPanX = 0;
    let lbPanY = 0;
    let lbDragging = false;
    let lbMoved = false;
    let lbStartX = 0;
    let lbStartY = 0;

    function applyLightboxTransform() {
      if (!lightboxImg) return;
      lightboxImg.style.transform =
        "translate(" + lbPanX.toFixed(1) + "px, " + lbPanY.toFixed(1) + "px) scale(" + lbZoom.toFixed(2) + ")";
      if (lightboxZoomPct) {
        lightboxZoomPct.textContent = Math.round(lbZoom * 100) + "%";
      }
      if (lightboxInner) {
        lightboxInner.classList.toggle("is-zoomed", lbZoom > 1.01);
      }
    }

    function resetLightboxView() {
      lbZoom = 1;
      lbPanX = 0;
      lbPanY = 0;
      applyLightboxTransform();
    }

    function setLightboxZoom(nextZoom) {
      lbZoom = Math.max(1, Math.min(2.5, Math.round(nextZoom * 100) / 100));
      if (lbZoom <= 1.01) {
        lbZoom = 1;
        lbPanX = 0;
        lbPanY = 0;
      }
      applyLightboxTransform();
    }

    function closeSvgLightbox() {
      if (!lightbox) return;
      lightbox.classList.remove("open");
      lbDragging = false;
      if (lightboxInner) lightboxInner.classList.remove("is-dragging");
      resetLightboxView();
    }

    function openCurrentSvgLightbox(imgSrc) {
      if (!lightbox || !lightboxImg) return;
      let src = imgSrc;
      if (!src) {
        const activeImg = slides[currentIdx].querySelector("img.slide-svg");
        if (!activeImg) return;
        src = activeImg.getAttribute("src");
      }
      lightboxImg.setAttribute("src", src);
      resetLightboxView();
      lightbox.classList.add("open");
    }

    document.querySelectorAll(".svg-stage-box").forEach((box) => {
      box.addEventListener("click", () => {
        const img = box.querySelector("img.slide-svg");
        if (img) openCurrentSvgLightbox(img.getAttribute("src"));
      });
    });

    if (lightbox) {
      lightbox.addEventListener("click", (e) => {
        if (e.target === lightbox && !lbMoved) {
          closeSvgLightbox();
        }
        lbMoved = false;
      });
      lightbox.addEventListener("wheel", (e) => {
        if (!lightbox.classList.contains("open")) return;
        e.preventDefault();
        const delta = e.deltaY < 0 ? 0.15 : -0.15;
        setLightboxZoom(lbZoom + delta);
      }, { passive: false });
    }

    if (lightboxInner) {
      lightboxInner.addEventListener("dblclick", (e) => {
        e.stopPropagation();
        resetLightboxView();
      });
      lightboxInner.addEventListener("mousedown", (e) => {
        if (e.button !== 0 || lbZoom <= 1.01) return;
        e.preventDefault();
        lbDragging = true;
        lbMoved = false;
        lbStartX = e.clientX - lbPanX;
        lbStartY = e.clientY - lbPanY;
        lightboxInner.classList.add("is-dragging");
      });
    }

    window.addEventListener("mousemove", (e) => {
      if (!lbDragging) return;
      lbPanX = e.clientX - lbStartX;
      lbPanY = e.clientY - lbStartY;
      lbMoved = true;
      applyLightboxTransform();
    });

    window.addEventListener("mouseup", () => {
      if (!lbDragging) return;
      lbDragging = false;
      if (lightboxInner) lightboxInner.classList.remove("is-dragging");
    });

    const lbZoomInBtn = document.getElementById("btn-lb-zoom-in");
    const lbZoomOutBtn = document.getElementById("btn-lb-zoom-out");
    const lbResetBtn = document.getElementById("btn-lb-reset");
    const lbCloseBtn = document.getElementById("btn-lb-close");
    if (lbZoomInBtn) lbZoomInBtn.addEventListener("click", (e) => { e.stopPropagation(); setLightboxZoom(lbZoom + 0.25); });
    if (lbZoomOutBtn) lbZoomOutBtn.addEventListener("click", (e) => { e.stopPropagation(); setLightboxZoom(lbZoom - 0.25); });
    if (lbResetBtn) lbResetBtn.addEventListener("click", (e) => { e.stopPropagation(); resetLightboxView(); });
    if (lbCloseBtn) lbCloseBtn.addEventListener("click", (e) => { e.stopPropagation(); closeSvgLightbox(); });

    // 코드 복사 버튼
    document.querySelectorAll(".sl-copy-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pre = btn.closest(".sl-code-panel").querySelector("pre");
        if (!pre) return;
        navigator.clipboard.writeText(pre.textContent || "").then(() => {
          const old = btn.textContent;
          btn.textContent = "복사됨!";
          setTimeout(() => (btn.textContent = old), 1300);
        });
      });
    });

    // code-hl[data-tip] 팝업
    const popover = document.createElement("div");
    popover.className = "sl-tip-popover";
    document.body.appendChild(popover);

    function hideTipPopover() {
      popover.classList.remove("visible");
    }

    document.addEventListener("click", (ev) => {
      const hl = ev.target.closest("span.code-hl[data-tip]");
      if (!hl) {
        hideTipPopover();
        return;
      }
      ev.stopPropagation();
      const tip = hl.getAttribute("data-tip") || "";
      if (!tip) return;
      popover.textContent = "💡 " + tip;
      popover.classList.add("visible");
      const r = hl.getBoundingClientRect();
      const left = Math.min(window.innerWidth - 460, Math.max(16, r.left));
      const top = r.bottom + 10 + 140 > window.innerHeight ? Math.max(54, r.top - 110) : r.bottom + 8;
      popover.style.left = left + "px";
      popover.style.top = top + "px";
    });

    // 실습 카운트다운 타이머 위젯
    document.querySelectorAll(".timer-card").forEach((card) => {
      const disp = card.querySelector(".timer-display");
      const toggleBtn = card.querySelector("[data-timer-toggle]");
      const resetBtn = card.querySelector("[data-timer-reset]");
      let defaultSec = parseInt(card.getAttribute("data-default-sec") || "600", 10);
      let remain = defaultSec;
      let timerId = null;

      function renderTime() {
        const mm = String(Math.floor(remain / 60)).padStart(2, "0");
        const ss = String(remain % 60).padStart(2, "0");
        disp.textContent = mm + ":" + ss;
      }

      card.querySelectorAll("[data-timer-min]").forEach((pBtn) => {
        pBtn.addEventListener("click", () => {
          if (timerId) {
            clearInterval(timerId);
            timerId = null;
            if (toggleBtn) toggleBtn.textContent = "▶ 시작";
          }
          defaultSec = parseInt(pBtn.getAttribute("data-timer-min"), 10) * 60;
          remain = defaultSec;
          disp.classList.remove("running", "done");
          renderTime();
        });
      });

      if (toggleBtn) {
        toggleBtn.addEventListener("click", () => {
          if (timerId) {
            clearInterval(timerId);
            timerId = null;
            disp.classList.remove("running");
            toggleBtn.textContent = "▶ 계속";
          } else {
            if (remain <= 0) remain = defaultSec;
            disp.classList.remove("done");
            disp.classList.add("running");
            toggleBtn.textContent = "⏸ 일시정지";
            timerId = setInterval(() => {
              remain -= 1;
              if (remain <= 0) {
                remain = 0;
                clearInterval(timerId);
                timerId = null;
                disp.classList.remove("running");
                disp.classList.add("done");
                toggleBtn.textContent = "▶ 시작";
              }
              renderTime();
            }, 1000);
          }
        });
      }

      if (resetBtn) {
        resetBtn.addEventListener("click", () => {
          if (timerId) {
            clearInterval(timerId);
            timerId = null;
          }
          remain = defaultSec;
          disp.classList.remove("running", "done");
          if (toggleBtn) toggleBtn.textContent = "▶ 시작";
          renderTime();
        });
      }
      renderTime();
    });

    // Unit 12 3대 에이전트 탭 전환 동기화 (app.js와 hk_toss_preferred_agent 공유, 구 hk_toss_agent_tab 폴백 지원)
    function activateAgentTab(agentKey) {
      localStorage.setItem(AGENT_KEY, agentKey);
      document.querySelectorAll(".sl-agent-tabs").forEach((wrap) => {
        wrap.querySelectorAll(".sl-agent-tab-btn").forEach((b) => {
          b.classList.toggle("active", b.getAttribute("data-agent") === agentKey);
        });
        wrap.querySelectorAll(".sl-agent-tab-pane").forEach((p) => {
          p.classList.toggle("active", p.getAttribute("data-agent") === agentKey);
        });
      });
    }
    const savedAgent =
      localStorage.getItem(AGENT_KEY) ||
      localStorage.getItem(LEGACY_AGENT_KEY);
    if (savedAgent) activateAgentTab(savedAgent);
    document.querySelectorAll(".sl-agent-tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => activateAgentTab(btn.getAttribute("data-agent")));
    });

    // 레이저 포인터 (L 키)
    document.addEventListener("mousemove", (e) => {
      if (!laserDot || !document.body.classList.contains("laser-on")) return;
      laserDot.style.left = e.clientX + "px";
      laserDot.style.top = e.clientY + "px";
    });

    // 터치 스와이프 지원
    let touchStartX = 0;
    document.addEventListener("touchstart", (e) => {
      if (e.touches.length === 1) touchStartX = e.touches[0].clientX;
    }, { passive: true });
    document.addEventListener("touchend", (e) => {
      if (!touchStartX || e.changedTouches.length !== 1) return;
      const dx = e.changedTouches[0].clientX - touchStartX;
      if (Math.abs(dx) > 60) {
        if (dx < 0) goTo(currentIdx + 1);
        else goTo(currentIdx - 1);
      }
      touchStartX = 0;
    }, { passive: true });

    // 키보드 단축키
    document.addEventListener("keydown", (e) => {
      if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;
      if (e.metaKey || e.ctrlKey || e.altKey) return;

      if (e.key === "Escape") {
        if (document.body.classList.contains("blackout-on")) {
          toggleBlackout(false);
          return;
        }
        if (lightbox && lightbox.classList.contains("open")) {
          closeSvgLightbox();
          return;
        }
        if (overviewModal && overviewModal.classList.contains("open")) {
          overviewModal.classList.remove("open");
          return;
        }
        const activeSplit = getActiveCodeSplit();
        if (activeSplit && activeSplit.classList.contains("code-expanded")) {
          setCodeExpanded(activeSplit, false);
          return;
        }
        document.body.classList.remove("laser-on");
        hideTipPopover();
        return;
      }

      if (e.key === "b" || e.key === "B") {
        e.preventDefault();
        toggleBlackout();
        return;
      }

      if (document.body.classList.contains("blackout-on")) return;

      if (e.key === "ArrowRight" || e.key === "PageDown" || e.key === " ") {
        e.preventDefault();
        goTo(currentIdx + 1);
      } else if (e.key === "ArrowLeft" || e.key === "PageUp") {
        e.preventDefault();
        goTo(currentIdx - 1);
      } else if (e.key === "Home") {
        e.preventDefault();
        goTo(0);
      } else if (e.key === "End") {
        e.preventDefault();
        goTo(slides.length - 1);
      } else if (e.key === "n" || e.key === "N" || e.key === "s" || e.key === "S") {
        e.preventDefault();
        toggleNotes();
      } else if (e.key === "o" || e.key === "O" || e.key === "g" || e.key === "G") {
        e.preventDefault();
        toggleOverview();
      } else if (e.key === "z" || e.key === "Z") {
        e.preventDefault();
        if (lightbox && lightbox.classList.contains("open")) closeSvgLightbox();
        else openCurrentSvgLightbox();
      } else if (e.key === "c" || e.key === "C") {
        e.preventDefault();
        toggleCodeFocus();
      } else if (e.key === "f" || e.key === "F") {
        e.preventDefault();
        toggleFullscreen();
      } else if (e.key === "t" || e.key === "T") {
        e.preventDefault();
        toggleTheme();
      } else if (e.key === "l" || e.key === "L") {
        e.preventDefault();
        document.body.classList.toggle("laser-on");
      } else if (e.key === "p" || e.key === "P") {
        e.preventDefault();
        openPresenterPopup();
      }
    });

    window.addEventListener("resize", fitStage);
    window.addEventListener("beforeprint", () => {
      if (stage) stage.style.transform = "none";
    });
    window.addEventListener("afterprint", fitStage);

    fitStage();
    goTo(currentIdx);
  });
})();
