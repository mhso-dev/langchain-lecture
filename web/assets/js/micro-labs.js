/* 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 — 능동 조작형 바닐라 JS Micro-Lab 8종 엔진 (오프라인 · 외부 의존성 0) */
(function () {
  "use strict";

  function esc(str) {
    return String(str == null ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatInt(n) {
    return Math.round(n).toLocaleString("ko-KR");
  }

  function createShell(container, badge, title, subtitle) {
    container.innerHTML = `
      <div class="ml-header">
        <div class="ml-title-wrap">
          <span class="ml-badge">${esc(badge)}</span>
          <strong class="ml-title">${esc(title)}</strong>
        </div>
        <span class="ml-hint">슬라이더·토글을 직접 움직여 보세요</span>
      </div>
      ${subtitle ? `<p class="ml-subtitle">${subtitle}</p>` : ""}
      <div class="ml-body"></div>
    `;
    return container.querySelector(".ml-body");
  }

  /* =========================================================================
     1. chunking-slicer (unit-03/06)
     ========================================================================= */
  function renderChunkingSlicer(container) {
    const body = createShell(
      container,
      "🧪 Micro-Lab · 실시간 청킹 분할기",
      "chunk_size · chunk_overlap 조절에 따른 프레시마켓 반품 약관 단서 조항 보존 실험",
      "슬라이더를 움직여 <strong>기본 반품 조건</strong>과 <strong>냉동식품 해동 예외 단서</strong>가 같은 청크 안에 안전하게 묶이는지 확인하세요."
    );

    const SAMPLE_TEXT =
      "[프레시마켓 반품·환불 약관 제4조] 일반 미개봉 상품은 수령 후 7일 이내에 고객센터 또는 앱에서 무료 반품·환불을 신청할 수 있습니다. " +
      "단, 냉동·신선식품은 고객 부주의로 상온 방치하여 해동되거나 포장을 개봉한 경우 재판매가 불가하므로 단순 변심 반품이 제한되며, " +
      "배송 직후 파손·변질 등 품질 이상 증빙 사진을 수령 후 24시간 이내에 첨부한 경우에 한하여 예외 환불이 승인됩니다. " +
      "보냉백 및 아이스팩은 다음 새벽 배송 시 문 앞에 내놓으시면 기사님이 무상으로 회수합니다.";

    const CORE_ANCHOR = "수령 후 7일 이내";
    const EX_ANCHOR_1 = "냉동·신선식품";
    const EX_ANCHOR_2 = "24시간 이내";

    let chunkSize = 140;
    let chunkOverlap = 0;

    body.innerHTML = `
      <div class="ml-controls-grid">
        <label class="ml-control">
          <div class="ml-control-top">
            <span>chunk_size (청크 크기)</span>
            <strong class="ml-val" data-out="size">140자</strong>
          </div>
          <input type="range" min="80" max="320" step="10" value="140" data-in="size" />
          <div class="ml-range-marks"><span>80자</span><span>200자</span><span>320자</span></div>
        </label>
        <label class="ml-control">
          <div class="ml-control-top">
            <span>chunk_overlap (겹침 길이)</span>
            <strong class="ml-val" data-out="overlap">0자</strong>
          </div>
          <input type="range" min="0" max="100" step="10" value="0" data-in="overlap" />
          <div class="ml-range-marks"><span>0자</span><span>50자</span><span>100자</span></div>
        </label>
      </div>
      <div class="ml-preset-row">
        <span class="ml-preset-label">빠른 실험 프리셋:</span>
        <button type="button" class="ml-pill-btn" data-preset="danger">⚠️ 위험 절단 (110자 / 겹침 0)</button>
        <button type="button" class="ml-pill-btn" data-preset="overlap">🔗 겹침 복구 (170자 / 겹침 70)</button>
        <button type="button" class="ml-pill-btn" data-preset="safe">✅ 여유 보존 (260자 / 겹침 50)</button>
      </div>
      <div class="ml-status-banner" data-out="verdict" aria-live="polite"></div>
      <div class="ml-legend">
        <span class="ml-legend-item"><i class="ml-swatch ml-sw-core"></i>기본 반품 원칙</span>
        <span class="ml-legend-item"><i class="ml-swatch ml-sw-exc"></i>냉동·해동 예외 단서</span>
        <span class="ml-legend-item"><i class="ml-swatch ml-sw-ov"></i>이전 청크와 겹친(overlap) 구간</span>
      </div>
      <div class="ml-chunk-list" data-out="chunks"></div>
    `;

    const sizeIn = body.querySelector('[data-in="size"]');
    const ovIn = body.querySelector('[data-in="overlap"]');
    const sizeOut = body.querySelector('[data-out="size"]');
    const ovOut = body.querySelector('[data-out="overlap"]');
    const verdictEl = body.querySelector('[data-out="verdict"]');
    const chunksEl = body.querySelector('[data-out="chunks"]');

    function splitText(text, size, overlap) {
      const effectiveOverlap = Math.min(overlap, size - 20);
      const step = Math.max(20, size - effectiveOverlap);
      const chunks = [];
      let start = 0;
      let prevEnd = 0;
      while (start < text.length) {
        let end = Math.min(text.length, start + size);
        // 단어 중간이 아닌 공백 근처로 자연스럽게 보정 (RecursiveCharacterTextSplitter 근사)
        if (end < text.length) {
          const backSpace = text.lastIndexOf(" ", end);
          if (backSpace > start + Math.floor(size * 0.65)) {
            end = backSpace + 1;
          }
        }
        const ovLen = start < prevEnd ? Math.min(prevEnd - start, end - start) : 0;
        chunks.push({
          idx: chunks.length + 1,
          start,
          end,
          ovLen,
          text: text.slice(start, end)
        });
        if (end >= text.length) break;
        prevEnd = end;
        const nextStart = Math.max(start + 20, end - effectiveOverlap);
        if (nextStart <= start) break;
        start = nextStart;
      }
      return chunks;
    }

    function decorateSnippet(str) {
      let html = esc(str);
      html = html.replace(
        esc(CORE_ANCHOR),
        `<mark class="ml-mark-core">${esc(CORE_ANCHOR)}</mark>`
      );
      html = html.replace(
        esc(EX_ANCHOR_1),
        `<mark class="ml-mark-exc">${esc(EX_ANCHOR_1)}</mark>`
      );
      html = html.replace(
        esc(EX_ANCHOR_2),
        `<mark class="ml-mark-exc">${esc(EX_ANCHOR_2)}</mark>`
      );
      return html;
    }

    function update() {
      const safeOv = Math.min(chunkOverlap, chunkSize - 20);
      sizeOut.textContent = `${chunkSize}자`;
      ovOut.textContent =
        safeOv < chunkOverlap
          ? `${safeOv}자 (chunk_size 제한 보정)`
          : `${chunkOverlap}자`;

      const chunks = splitText(SAMPLE_TEXT, chunkSize, safeOv);
      const preservingChunks = chunks.filter(
        (c) =>
          c.text.includes(CORE_ANCHOR) &&
          c.text.includes(EX_ANCHOR_1) &&
          c.text.includes(EX_ANCHOR_2)
      );
      const partialExc = chunks.some(
        (c) => c.text.includes(CORE_ANCHOR) && c.text.includes(EX_ANCHOR_1) && !c.text.includes(EX_ANCHOR_2)
      );

      if (preservingChunks.length > 0) {
        const ids = preservingChunks.map((c) => `Chunk #${c.idx}`).join(", ");
        verdictEl.className = "ml-status-banner is-ok";
        verdictEl.innerHTML = `
          <span class="ml-status-pill">✅ 조건+예외가 한 청크 안에 안전 보존됨</span>
          <span>총 <strong>${chunks.length}개</strong> 청크 생성 · <strong>${ids}</strong>에 기본 반품(7일)과 냉동 해동 예외(24시간 증빙)가 함께 유지되어 검색 누락 위험이 낮습니다.</span>
        `;
      } else if (partialExc) {
        verdictEl.className = "ml-status-banner is-warn";
        verdictEl.innerHTML = `
          <span class="ml-status-pill">⚠️ 단서 조항이 문맥과 분리되어 오답 위험!</span>
          <span>총 <strong>${chunks.length}개</strong> 청크 생성 · '냉동·신선식품' 언급은 닿았지만 핵심 예외 기한(<strong>24시간 이내 증빙</strong>)이 다음 청크로 잘려 나갔습니다.</span>
        `;
      } else {
        verdictEl.className = "ml-status-banner is-danger";
        verdictEl.innerHTML = `
          <span class="ml-status-pill">⚠️ 단서 조항이 문맥과 분리되어 오답 위험!</span>
          <span>총 <strong>${chunks.length}개</strong> 청크 생성 · 기본 조항(7일 이내 반품)과 냉동 해동 예외(24시간)가 서로 다른 청크로 쪼개져, Top-1 검색 시 "냉동식품도 7일 내 반품 가능" 같은 환각 오답을 유발할 수 있습니다.</span>
        `;
      }

      const palette = ["c0", "c1", "c2", "c3", "c4"];
      chunksEl.innerHTML = chunks
        .map((c, i) => {
          const ovPart = c.ovLen > 0 ? c.text.slice(0, c.ovLen) : "";
          const freshPart = c.text.slice(c.ovLen);
          const hasCore = c.text.includes(CORE_ANCHOR);
          const hasAllExc = c.text.includes(EX_ANCHOR_1) && c.text.includes(EX_ANCHOR_2);
          const tagHtml =
            hasCore && hasAllExc
              ? '<span class="ml-chip is-ok">조건+예외 완전 포함</span>'
              : hasCore
              ? '<span class="ml-chip is-warn">기본 조항만 포함</span>'
              : hasAllExc
              ? '<span class="ml-chip is-info">예외 단서만 분리됨</span>'
              : '<span class="ml-chip">보조 문맥</span>';

          return `
            <div class="ml-chunk-card ml-tone-${palette[i % palette.length]}">
              <div class="ml-chunk-head">
                <span class="ml-chunk-id">Chunk #${c.idx} <small>(${c.start}~${c.end}자 · ${c.text.length}자${c.ovLen > 0 ? ` · 겹침 ${c.ovLen}자` : ""})</small></span>
                ${tagHtml}
              </div>
              <div class="ml-chunk-text">
                ${ovPart ? `<span class="ml-overlap-span" title="이전 청크에서 이어진 overlap 구간">${decorateSnippet(ovPart)}</span>` : ""}${decorateSnippet(freshPart)}
              </div>
            </div>
          `;
        })
        .join("");
    }

    sizeIn.addEventListener("input", () => {
      chunkSize = parseInt(sizeIn.value, 10);
      update();
    });
    ovIn.addEventListener("input", () => {
      chunkOverlap = parseInt(ovIn.value, 10);
      update();
    });

    body.querySelectorAll("[data-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const p = btn.getAttribute("data-preset");
        if (p === "danger") {
          chunkSize = 110;
          chunkOverlap = 0;
        } else if (p === "overlap") {
          chunkSize = 170;
          chunkOverlap = 70;
        } else {
          chunkSize = 260;
          chunkOverlap = 50;
        }
        sizeIn.value = String(chunkSize);
        ovIn.value = String(chunkOverlap);
        update();
      });
    });

    update();
  }

  /* =========================================================================
     2. rrf-fusion (unit-03/13b)
     ========================================================================= */
  function renderRrfFusion(container) {
    const body = createShell(
      container,
      "🧪 Micro-Lab · BM25 + Vector RRF 융합 시뮬레이터",
      "가중치 α · 완충 상수 k 조절에 따른 하이브리드 RRF Top-3 순위 역전 실험",
      "공식 <code>score = α / (k + r_bm25) + (1 - α) / (k + r_vec)</code>에서 <strong>질의 유형 프리셋</strong>과 <code>k</code>·<code>α</code>를 바꾸며 최종 순위 변동을 확인하세요."
    );

    const DOCS = [
      { id: "DOC-A", code: "FM-P100-2026-V2", title: "냉동식품 상온 해동 예외 및 24시간 증빙 환불 조항" },
      { id: "DOC-B", code: "제4조의2", title: "일반 미개봉 상품 7일 무료 반품·교환 기본 원칙" },
      { id: "DOC-C", code: "에코백 v2.4", title: "새벽 배송 보냉백 회수 및 보증금 환급 안내" },
      { id: "DOC-D", code: "1588-0100", title: "고객센터 운영시간 및 긴급 파손 접수 채널" }
    ];

    const PRESETS = {
      code: {
        label: '🎯 코드명 정확 일치 ("FM-P100-2026-V2 환불 규정")',
        desc: "정확한 문서 코드가 포함된 질의: BM25는 DOC-A를 1위로 정확히 잡지만, Vector는 일반 환불 문서(DOC-B)를 1위로 올립니다.",
        ranks: {
          "DOC-A": { bm25: 1, vec: 4 },
          "DOC-B": { bm25: 3, vec: 1 },
          "DOC-C": { bm25: 2, vec: 2 },
          "DOC-D": { bm25: 4, vec: 3 }
        }
      },
      semantic: {
        label: '💬 의미 유사 구어체 ("새벽에 온 아이스크림 녹았어요")',
        desc: "코드 없이 구어체로 질문: Vector는 의미상 냉동식품 해동 조항(DOC-A)을 1위로 잡지만, BM25는 '새벽' 키워드가 겹친 보냉백 안내(DOC-C)를 1위로 올립니다.",
        ranks: {
          "DOC-A": { bm25: 4, vec: 1 },
          "DOC-B": { bm25: 2, vec: 2 },
          "DOC-C": { bm25: 1, vec: 4 },
          "DOC-D": { bm25: 3, vec: 3 }
        }
      },
      balanced: {
        label: '⚖️ 교차 보완 순위 역전 (둘 다 2위 vs 한쪽만 1위)',
        desc: "BM25 1위(Vector 4위)와 Vector 1위(BM25 4위)보다, 양쪽 검색기 모두 2위를 기록한 문서가 RRF 합산으로 1위로 역전하는 조건을 k 슬라이더로 확인해 보세요.",
        ranks: {
          "DOC-A": { bm25: 2, vec: 2 },
          "DOC-B": { bm25: 1, vec: 4 },
          "DOC-C": { bm25: 4, vec: 1 },
          "DOC-D": { bm25: 3, vec: 3 }
        }
      }
    };

    let activePreset = "code";
    let kVal = 60;
    let alpha = 0.5;

    body.innerHTML = `
      <div class="ml-preset-row">
        <span class="ml-preset-label">질의 시나리오:</span>
        <button type="button" class="ml-pill-btn active" data-preset="code">${esc(PRESETS.code.label)}</button>
        <button type="button" class="ml-pill-btn" data-preset="semantic">${esc(PRESETS.semantic.label)}</button>
        <button type="button" class="ml-pill-btn" data-preset="balanced">${esc(PRESETS.balanced.label)}</button>
      </div>
      <div class="ml-note-box" data-out="preset-desc"></div>
      <div class="ml-controls-grid">
        <label class="ml-control">
          <div class="ml-control-top">
            <span>완충 상수 k (순위 격차 완화)</span>
            <strong class="ml-val" data-out="k">k = 60</strong>
          </div>
          <input type="range" min="1" max="100" step="1" value="60" data-in="k" />
          <div class="ml-range-marks"><span>k=1 (1위 쏠림)</span><span>k=60 (표준)</span><span>k=100 (완만)</span></div>
        </label>
        <label class="ml-control">
          <div class="ml-control-top">
            <span>BM25 가중치 α / Vector (1 - α)</span>
            <strong class="ml-val" data-out="alpha">α = 0.50 (50% : 50%)</strong>
          </div>
          <input type="range" min="0" max="1" step="0.05" value="0.50" data-in="alpha" />
          <div class="ml-range-marks"><span>0.0 (Vector 전용)</span><span>0.5 (균형)</span><span>1.0 (BM25 전용)</span></div>
        </label>
      </div>
      <div class="ml-status-banner" data-out="summary" aria-live="polite"></div>
      <div class="ml-rrf-bars" data-out="bars"></div>
    `;

    const kIn = body.querySelector('[data-in="k"]');
    const aIn = body.querySelector('[data-in="alpha"]');
    const kOut = body.querySelector('[data-out="k"]');
    const aOut = body.querySelector('[data-out="alpha"]');
    const descEl = body.querySelector('[data-out="preset-desc"]');
    const summaryEl = body.querySelector('[data-out="summary"]');
    const barsEl = body.querySelector('[data-out="bars"]');

    function update() {
      const preset = PRESETS[activePreset];
      descEl.textContent = preset.desc;
      kOut.textContent = `k = ${kVal}`;
      const bmPct = Math.round(alpha * 100);
      const vecPct = 100 - bmPct;
      aOut.textContent = `α = ${alpha.toFixed(2)} (BM25 ${bmPct}% : Vector ${vecPct}%)`;

      const scored = DOCS.map((doc) => {
        const r = preset.ranks[doc.id];
        const bmTerm = alpha / (kVal + r.bm25);
        const vecTerm = (1 - alpha) / (kVal + r.vec);
        const total = bmTerm + vecTerm;
        return { ...doc, rBm25: r.bm25, rVec: r.vec, bmTerm, vecTerm, total };
      }).sort((a, b) => b.total - a.total || a.rBm25 + a.rVec - (b.rBm25 + b.rVec));

      const maxScore = Math.max(...scored.map((s) => s.total), 0.0001);
      const top1 = scored[0];
      const isReversal = top1.rBm25 !== 1 && top1.rVec !== 1;

      summaryEl.className = "ml-status-banner " + (isReversal ? "is-ok" : "is-info");
      summaryEl.innerHTML = `
        <span class="ml-status-pill">${isReversal ? "🔄 RRF 순위 역전 발생!" : `🏆 최종 Top-1: ${esc(top1.code)}`}</span>
        <span>Top-3 순서: <strong>1위 ${esc(scored[0].code)}</strong> → <strong>2위 ${esc(scored[1].code)}</strong> → <strong>3위 ${esc(scored[2].code)}</strong>${
          isReversal
            ? ` (단독 1위가 아니던 ${esc(top1.code)}가 양쪽 상위권 합산으로 1위 등극!)`
            : ""
        }</span>
      `;

      barsEl.innerHTML = scored
        .map((item, idx) => {
          const rankNum = idx + 1;
          const bmW = (item.bmTerm / maxScore) * 100;
          const vecW = (item.vecTerm / maxScore) * 100;
          const topClass = rankNum <= 3 ? `is-top${rankNum}` : "is-out";
          return `
            <div class="ml-rrf-row ${topClass}">
              <div class="ml-rrf-row-head">
                <div class="ml-rrf-doc">
                  <span class="ml-rank-badge">${rankNum <= 3 ? `Top ${rankNum}` : "4위"}</span>
                  <strong>${esc(item.code)}</strong>
                  <span class="ml-rrf-doc-title">${esc(item.title)}</span>
                </div>
                <div class="ml-rrf-meta">
                  <span class="ml-chip is-bm25">BM25 #${item.rBm25}</span>
                  <span class="ml-chip is-vec">Vector #${item.rVec}</span>
                  <code class="ml-score-val">${item.total.toFixed(5)}</code>
                </div>
              </div>
              <div class="ml-stacked-track" title="파랑: BM25 기여분 / 보라: Vector 기여분">
                <div class="ml-bar-seg is-bm25" style="width:${bmW.toFixed(1)}%"></div>
                <div class="ml-bar-seg is-vec" style="width:${vecW.toFixed(1)}%"></div>
              </div>
            </div>
          `;
        })
        .join("");
    }

    kIn.addEventListener("input", () => {
      kVal = parseInt(kIn.value, 10);
      update();
    });
    aIn.addEventListener("input", () => {
      alpha = parseFloat(aIn.value);
      update();
    });
    body.querySelectorAll("[data-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activePreset = btn.getAttribute("data-preset");
        body.querySelectorAll("[data-preset]").forEach((b) => b.classList.toggle("active", b === btn));
        update();
      });
    });

    update();
  }

  /* =========================================================================
     3. reducer-board (unit-05/03)
     ========================================================================= */
  function renderReducerBoard(container) {
    const body = createShell(
      container,
      "🧪 Micro-Lab · State 리듀서 화이트보드",
      "노드 A · 노드 B 실행 시 기본 덮어쓰기(Overwrite) vs Annotated[list, operator.add] 실시간 대조",
      "스키마 모드를 전환하고 <strong>[노드 A 실행]</strong> → <strong>[노드 B 실행]</strong>을 차례로 눌러 이전 로그가 증발하는지 누적 보존되는지 직접 확인하세요."
    );

    let mode = "overwrite"; // "overwrite" | "append"
    let stepCount = 0;
    let currentStage = "대기 중 (초기 상태)";
    let logs = [];
    let evaporatedLogs = [];
    let history = [];

    body.innerHTML = `
      <div class="ml-reducer-toolbar">
        <div class="ml-mode-switch" role="group" aria-label="스키마 리듀서 모드 선택">
          <button type="button" class="ml-seg-btn active" data-mode="overwrite">❌ 기본 덮어쓰기 (str / list)</button>
          <button type="button" class="ml-seg-btn" data-mode="append">✅ Annotated[list, operator.add]</button>
        </div>
        <div class="ml-action-btns">
          <button type="button" class="ml-act-btn is-primary" data-act="nodeA">▶ 노드 A 실행 (a_breakfast)</button>
          <button type="button" class="ml-act-btn is-primary" data-act="nodeB">▶ 노드 B 실행 (b_workout)</button>
          <button type="button" class="ml-act-btn" data-act="reset">↺ 초기화</button>
        </div>
      </div>
      <div class="ml-two-col">
        <div class="ml-panel">
          <div class="ml-panel-title">📐 현재 선택된 TypedDict 스키마</div>
          <pre class="ml-code-mini" data-out="schema"></pre>
          <div class="ml-panel-title" style="margin-top:12px;">🧾 최근 노드 반환값 (Delta)</div>
          <div class="ml-trace-list" data-out="trace"></div>
        </div>
        <div class="ml-panel ml-whiteboard">
          <div class="ml-panel-title">
            <span>📋 LangGraph State 화이트보드</span>
            <span class="ml-chip" data-out="step-badge">t = 0</span>
          </div>
          <div class="ml-wb-field">
            <div class="ml-wb-key"><code>current_stage: str</code> <span class="ml-chip">항상 Overwrite</span></div>
            <div class="ml-wb-val" data-out="stage"></div>
          </div>
          <div class="ml-wb-field">
            <div class="ml-wb-key">
              <code data-out="logs-type">visited_nodes: list[str]</code>
              <span class="ml-chip" data-out="logs-mode-chip">Overwrite</span>
            </div>
            <div class="ml-wb-logs" data-out="logs"></div>
          </div>
          <div class="ml-status-banner" data-out="verdict" aria-live="polite" style="margin-top:12px;"></div>
        </div>
      </div>
    `;

    const schemaEl = body.querySelector('[data-out="schema"]');
    const traceEl = body.querySelector('[data-out="trace"]');
    const stepBadge = body.querySelector('[data-out="step-badge"]');
    const stageEl = body.querySelector('[data-out="stage"]');
    const logsTypeEl = body.querySelector('[data-out="logs-type"]');
    const logsModeChip = body.querySelector('[data-out="logs-mode-chip"]');
    const logsEl = body.querySelector('[data-out="logs"]');
    const verdictEl = body.querySelector('[data-out="verdict"]');

    function resetState() {
      stepCount = 0;
      currentStage = "대기 중 (초기 상태)";
      logs = [];
      evaporatedLogs = [];
      history = [];
    }

    function runNode(nodeKey) {
      stepCount += 1;
      const isA = nodeKey === "nodeA";
      const stageVal = isA ? "아침 식단 기록 완료" : "저녁 운동 기록 완료";
      const entry = isA ? `a_breakfast (#${stepCount})` : `b_workout (#${stepCount})`;
      currentStage = stageVal;

      if (mode === "overwrite") {
        if (logs.length > 0) {
          evaporatedLogs = evaporatedLogs.concat(logs);
        }
        logs = [entry];
      } else {
        logs = logs.concat([entry]);
      }
      history.unshift({
        t: stepCount,
        node: isA ? "노드 A (a_breakfast)" : "노드 B (b_workout)",
        returned: `{"current_stage": "${stageVal}", "visited_nodes": ["${entry}"]}`,
        lost: mode === "overwrite" && stepCount > 1
      });
      render();
    }

    function render() {
      stepBadge.textContent = `t = ${stepCount}`;
      if (mode === "overwrite") {
        schemaEl.textContent =
          "class OverwriteLogState(TypedDict):\n" +
          "    current_stage: str\n" +
          "    visited_nodes: list[str]   # 리듀서 없음 → 새 리스트로 통째 교체!";
        logsTypeEl.textContent = "visited_nodes: list[str]";
        logsModeChip.textContent = "리듀서 없음 (덮어쓰기)";
        logsModeChip.className = "ml-chip is-danger";
      } else {
        schemaEl.textContent =
          "class AppendLogState(TypedDict):\n" +
          "    current_stage: str\n" +
          "    visited_nodes: Annotated[list[str], operator.add]  # 기존 + 신규 누적!";
        logsTypeEl.textContent = "visited_nodes: Annotated[list[str], operator.add]";
        logsModeChip.textContent = "operator.add 누적";
        logsModeChip.className = "ml-chip is-ok";
      }

      stageEl.innerHTML = `<code>"${esc(currentStage)}"</code>`;

      if (logs.length === 0 && evaporatedLogs.length === 0) {
        logsEl.innerHTML = `<span class="ml-muted">[] — 아직 실행된 노드가 없습니다. 상단의 [노드 A 실행] 버튼을 눌러 보세요.</span>`;
      } else {
        const lostHtml = evaporatedLogs
          .map((item) => `<span class="ml-log-chip is-lost" title="리듀서 누락으로 덮어써져 사라진 이전 기록">💥 ${esc(item)} (증발)</span>`)
          .join("");
        const keptHtml = logs
          .map((item) => `<span class="ml-log-chip is-kept">✓ ${esc(item)}</span>`)
          .join("");
        logsEl.innerHTML = lostHtml + keptHtml;
      }

      if (history.length === 0) {
        traceEl.innerHTML = `<div class="ml-muted">노드 실행 이력이 여기에 표시됩니다.</div>`;
      } else {
        traceEl.innerHTML = history
          .slice(0, 4)
          .map(
            (h) => `
            <div class="ml-trace-item ${h.lost ? "is-danger" : ""}">
              <strong>t=${h.t} · ${esc(h.node)}</strong>
              <code>return ${esc(h.returned)}</code>
            </div>`
          )
          .join("");
      }

      if (stepCount === 0) {
        verdictEl.className = "ml-status-banner is-info";
        verdictEl.innerHTML = `<span class="ml-status-pill">💡 실험 안내</span><span>먼저 <strong>[노드 A 실행]</strong>을 누른 뒤 <strong>[노드 B 실행]</strong>을 눌러 State 변화를 대조해 보세요.</span>`;
      } else if (mode === "overwrite" && evaporatedLogs.length > 0) {
        verdictEl.className = "ml-status-banner is-danger";
        verdictEl.innerHTML = `<span class="ml-status-pill">💥 이전 로그 ${evaporatedLogs.length}건 증발!</span><span>리듀서가 없어 노드 B의 반환 리스트가 노드 A의 기록을 덮어썼습니다. 상단에서 <strong>Annotated[list, operator.add]</strong>로 전환해 비교하세요.</span>`;
      } else if (mode === "append" && logs.length >= 2) {
        verdictEl.className = "ml-status-banner is-ok";
        verdictEl.innerHTML = `<span class="ml-status-pill">✅ 총 ${logs.length}건 손실 없이 누적 보존됨</span><span><code>current_stage</code>는 최신 단계로 덮어쓰고, <code>visited_nodes</code>는 <code>operator.add</code>로 기존 리스트 뒤에 안전하게 이어 붙였습니다.</span>`;
      } else {
        verdictEl.className = "ml-status-banner is-info";
        verdictEl.innerHTML = `<span class="ml-status-pill">▶ 1단계 완료</span><span>이제 <strong>[노드 B 실행]</strong>을 한 번 더 눌러 덮어쓰기 vs 누적 차이를 확인하세요.</span>`;
      }
    }

    body.querySelectorAll("[data-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        mode = btn.getAttribute("data-mode");
        body.querySelectorAll("[data-mode]").forEach((b) => b.classList.toggle("active", b === btn));
        resetState();
        render();
      });
    });

    body.querySelector('[data-act="nodeA"]').addEventListener("click", () => runNode("nodeA"));
    body.querySelector('[data-act="nodeB"]').addEventListener("click", () => runNode("nodeB"));
    body.querySelector('[data-act="reset"]').addEventListener("click", () => {
      resetState();
      render();
    });

    render();
  }

  /* =========================================================================
     4. mcp-token-gauge (unit-07/10)
     ========================================================================= */
  function renderMcpTokenGauge(container) {
    const body = createShell(
      container,
      "🧪 Micro-Lab · MCP 도구 노출 제어 & 토큰 절감 게이지",
      "사내 MCP 서버 4종(28개 도구) × ACTIVE_SKILL 동적 필터 스키마 토큰 점유율 시뮬레이터",
      "연결할 사내 MCP 서버를 켜고 끄거나 <strong>ACTIVE_SKILL 동적 필터</strong>를 전환하여, 매 턴 LLM 시스템 프롬프트에 실리는 JSON 스키마 토큰 절감 폭을 확인하세요."
    );

    const SERVERS = [
      { id: "order", name: "주문 MCP (order-mcp)", tools: 7, tokens: 1050, skillAllowed: 1, sampleTools: "get_order_status 외 6종" },
      { id: "logistics", name: "물류 MCP (logistics-mcp)", tools: 7, tokens: 1050, skillAllowed: 2, sampleTools: "estimate_pickup_fee, get_center_hours 외 5종" },
      { id: "accounting", name: "회계 MCP (accounting-mcp)", tools: 7, tokens: 1120, skillAllowed: 0, sampleTools: "issue_tax_invoice, settle_ledger 외 5종" },
      { id: "hr", name: "인사 MCP (hr-mcp)", tools: 7, tokens: 980, skillAllowed: 0, sampleTools: "get_leave_balance, approve_trip 외 5종" }
    ];

    const selected = new Set(["order", "logistics", "accounting", "hr"]);
    let skillFilterOn = true;

    body.innerHTML = `
      <div class="ml-mcp-top">
        <div class="ml-server-grid">
          ${SERVERS.map(
            (s) => `
            <label class="ml-check-card">
              <input type="checkbox" data-server="${s.id}" checked />
              <div>
                <strong>${esc(s.name)}</strong>
                <small>${s.tools}개 도구 · ${formatInt(s.tokens)} tok</small>
              </div>
            </label>`
          ).join("")}
        </div>
        <label class="ml-switch-box">
          <input type="checkbox" data-in="skill-filter" checked />
          <span class="ml-switch-slider"></span>
          <span class="ml-switch-label">
            <strong>ACTIVE_SKILL 동적 필터 (Allowlist)</strong>
            <small>현재 활성 스킬(<code>pickup_and_center_skill</code>)에 필요한 도구만 LLM에 바인딩</small>
          </span>
        </label>
      </div>

      <div class="ml-mcp-flow" data-out="flow"></div>

      <div class="ml-gauge-card">
        <div class="ml-gauge-head">
          <span>매 턴 시스템 프롬프트 도구 JSON 스키마 점유 토큰</span>
          <strong data-out="tok-headline"></strong>
        </div>
        <div class="ml-gauge-track">
          <div class="ml-gauge-ghost" data-out="bar-raw" title="필터 미적용 시 전체 토큰"></div>
          <div class="ml-gauge-fill" data-out="bar-active"></div>
        </div>
        <div class="ml-gauge-metrics" data-out="metrics"></div>
      </div>

      <div class="ml-status-banner" data-out="verdict" aria-live="polite"></div>
    `;

    const flowEl = body.querySelector('[data-out="flow"]');
    const headlineEl = body.querySelector('[data-out="tok-headline"]');
    const barRawEl = body.querySelector('[data-out="bar-raw"]');
    const barActiveEl = body.querySelector('[data-out="bar-active"]');
    const metricsEl = body.querySelector('[data-out="metrics"]');
    const verdictEl = body.querySelector('[data-out="verdict"]');

    function update() {
      const activeServers = SERVERS.filter((s) => selected.has(s.id));
      const rawTools = activeServers.reduce((a, s) => a + s.tools, 0);
      const rawTokens = activeServers.reduce((a, s) => a + s.tokens, 0);

      let exposedTools = rawTools;
      let exposedTokens = rawTokens;
      if (skillFilterOn) {
        exposedTools = activeServers.reduce((a, s) => a + s.skillAllowed, 0);
        // 허용된 도구당 평균 160 tok (3개 노출 시 정확히 480 tok)
        exposedTokens = exposedTools * 160;
      }

      const savedTokens = Math.max(0, rawTokens - exposedTokens);
      const savedPct = rawTokens > 0 ? Math.round((savedTokens / rawTokens) * 100) : 0;
      const maxScale = 4200;

      flowEl.innerHTML = `
        <div class="ml-flow-step is-done">
          <span class="ml-flow-tag">1. initialize</span>
          <strong>${activeServers.length}개 MCP 서버 연결</strong>
        </div>
        <span class="ml-flow-arrow">→</span>
        <div class="ml-flow-step is-done">
          <span class="ml-flow-tag">2. tools/list</span>
          <strong>후보 ${rawTools}개 수집 (${formatInt(rawTokens)} tok)</strong>
        </div>
        <span class="ml-flow-arrow">→</span>
        <div class="ml-flow-step ${skillFilterOn ? "is-active" : "is-warn"}">
          <span class="ml-flow-tag">3. ACTIVE_SKILL 필터</span>
          <strong>${skillFilterOn ? `${exposedTools}개만 허용 (${rawTools - exposedTools}개 차단)` : "필터 꺼짐 (전체 노출)"}</strong>
        </div>
        <span class="ml-flow-arrow">→</span>
        <div class="ml-flow-step is-done">
          <span class="ml-flow-tag">4. tools/call</span>
          <strong>LLM 바인딩 ${formatInt(exposedTokens)} tok</strong>
        </div>
      `;

      headlineEl.textContent = skillFilterOn && rawTokens > 0
        ? `${formatInt(rawTokens)} tok → ${formatInt(exposedTokens)} tok (${savedPct}% 절감)`
        : `${formatInt(exposedTokens)} tok (필터 미적용)`;

      barRawEl.style.width = `${Math.min(100, (rawTokens / maxScale) * 100)}%`;
      barActiveEl.style.width = `${Math.min(100, (exposedTokens / maxScale) * 100)}%`;
      barActiveEl.className = "ml-gauge-fill " + (exposedTokens > 2000 ? "is-danger" : exposedTokens > 800 ? "is-warn" : "is-ok");

      metricsEl.innerHTML = `
        <span>전체 발견 도구: <strong>${rawTools}개</strong></span>
        <span>LLM 노출 도구: <strong>${exposedTools}개</strong></span>
        <span>10턴 대화 누적 스키마 비용: <strong>${formatInt(exposedTokens * 10)} tok</strong> (미적용 대비 <strong>-${formatInt(savedTokens * 10)} tok</strong>)</span>
      `;

      if (activeServers.length === 0) {
        verdictEl.className = "ml-status-banner is-warn";
        verdictEl.innerHTML = `<span class="ml-status-pill">⚠️ 연결 서버 없음</span><span>최소 1개 이상의 MCP 서버를 선택해 도구 스키마 점유율을 비교해 보세요.</span>`;
      } else if (skillFilterOn) {
        verdictEl.className = "ml-status-banner is-ok";
        verdictEl.innerHTML = `<span class="ml-status-pill">✅ 스키마 비대화 차단 (${savedPct}% 절감)</span><span>회계·인사 등 무관한 ${rawTools - exposedTools}개 도구를 바인딩에서 제외해 오호출 위험과 입력 토큰 비용을 동시에 줄였습니다.</span>`;
      } else {
        verdictEl.className = "ml-status-banner is-danger";
        verdictEl.innerHTML = `<span class="ml-status-pill">🚨 Schema Bloat 경고 (${formatInt(exposedTokens)} tok/턴)</span><span>${rawTools}개 도구 JSON 스키마가 매 턴 프롬프트에 중복 전송됩니다. <strong>ACTIVE_SKILL 동적 필터</strong>를 켜서 절감 효과를 확인하세요.</span>`;
      }
    }

    body.querySelectorAll("[data-server]").forEach((cb) => {
      cb.addEventListener("change", () => {
        const id = cb.getAttribute("data-server");
        if (cb.checked) selected.add(id);
        else selected.delete(id);
        update();
      });
    });
    body.querySelector('[data-in="skill-filter"]').addEventListener("change", (e) => {
      skillFilterOn = e.target.checked;
      update();
    });

    update();
  }

  /* =========================================================================
     5. acid-pool-lab (unit-08/06)
     ========================================================================= */
  function renderAcidPoolLab(container) {
    const body = createShell(
      container,
      "🧪 Micro-Lab · AsyncConnectionPool & ACID 예외 반납 실험실",
      "동시 요청 수 · max_size 대기열(PoolTimeout) & 2단계 쿼리 예외 시 ROLLBACK 안전 반납 vs 누수 비교",
      "동시 요청 수와 커넥션 풀 상한(<code>max_size</code>)을 바꾸고 <strong>[2단계 쿼리 예외 주입]</strong>을 켜서 <code>async with</code> 안전 반납과 반납 누수의 차이를 비교하세요."
    );

    let concurrency = 6;
    let maxSize = 3;
    let injectError = true;

    body.innerHTML = `
      <div class="ml-controls-grid">
        <label class="ml-control">
          <div class="ml-control-top">
            <span>동시 요청 수 (Concurrent Tasks)</span>
            <strong class="ml-val" data-out="conc">6개 요청</strong>
          </div>
          <input type="range" min="1" max="10" step="1" value="6" data-in="conc" />
          <div class="ml-range-marks"><span>1</span><span>5</span><span>10</span></div>
        </label>
        <label class="ml-control">
          <div class="ml-control-top">
            <span>AsyncConnectionPool(max_size)</span>
            <strong class="ml-val" data-out="max">max_size = 3</strong>
          </div>
          <input type="range" min="2" max="6" step="1" value="3" data-in="max" />
          <div class="ml-range-marks"><span>2</span><span>4</span><span>6</span></div>
        </label>
      </div>
      <label class="ml-switch-box" style="margin-bottom:14px;">
        <input type="checkbox" data-in="err" checked />
        <span class="ml-switch-slider"></span>
        <span class="ml-switch-label">
          <strong>💥 2단계 쿼리 예외 주입 (예: 적립 계좌 제약조건 위반 / 네트워크 오류)</strong>
          <small>1단계 출금 UPDATE 성공 직후 2단계 입금 INSERT에서 예외가 터졌을 때의 트랜잭션·커넥션 풀 상태 대조</small>
        </span>
      </label>

      <div class="ml-two-col" data-out="compare"></div>
      <div class="ml-status-banner" data-out="verdict" aria-live="polite" style="margin-top:12px;"></div>
    `;

    const concIn = body.querySelector('[data-in="conc"]');
    const maxIn = body.querySelector('[data-in="max"]');
    const errIn = body.querySelector('[data-in="err"]');
    const concOut = body.querySelector('[data-out="conc"]');
    const maxOut = body.querySelector('[data-out="max"]');
    const compareEl = body.querySelector('[data-out="compare"]');
    const verdictEl = body.querySelector('[data-out="verdict"]');

    function update() {
      concOut.textContent = `${concurrency}개 요청`;
      maxOut.textContent = `max_size = ${maxSize}`;

      const activeNow = Math.min(concurrency, maxSize);
      const queuedNow = Math.max(0, concurrency - maxSize);
      const waves = Math.ceil(concurrency / maxSize);
      const timeoutRisk = queuedNow >= maxSize; // 대기열이 풀 크기 이상이면 대기 지연/PoolTimeout 경계

      // 안전 반납 패널 (async with pool.connection() + async with conn.transaction())
      const safeSlots = Array.from({ length: maxSize }, (_, i) => {
        if (injectError) {
          return `<span class="ml-slot is-ok">Conn #${i + 1}<small>ROLLBACK→유휴 복구</small></span>`;
        }
        return i < activeNow
          ? `<span class="ml-slot is-active">Conn #${i + 1}<small>COMMIT→반납 완료</small></span>`
          : `<span class="ml-slot is-idle">Conn #${i + 1}<small>유휴 대기</small></span>`;
      }).join("");

      // 누수 패널 (수동 conn = await pool.getconn() 후 예외로 putconn 누락)
      const leakedCount = injectError ? activeNow : 0;
      const aliveIdle = maxSize - leakedCount;
      const leakDeadlock = injectError && (queuedNow > 0 || leakedCount >= maxSize);
      const leakSlots = Array.from({ length: maxSize }, (_, i) => {
        if (injectError && i < leakedCount) {
          return `<span class="ml-slot is-danger">Conn #${i + 1}<small>💀 좀비 점유(누수)</small></span>`;
        }
        return i < activeNow
          ? `<span class="ml-slot is-active">Conn #${i + 1}<small>사용 중</small></span>`
          : `<span class="ml-slot is-idle">Conn #${i + 1}<small>유휴</small></span>`;
      }).join("");

      compareEl.innerHTML = `
        <div class="ml-panel">
          <div class="ml-panel-title">
            <span>✅ async with 안전 반납 + 자동 ROLLBACK</span>
            <span class="ml-chip is-ok">가용 슬롯 ${maxSize}/${maxSize} 복구</span>
          </div>
          <div class="ml-slot-grid">${safeSlots}</div>
          <div class="ml-kv-mini">
            <div><span>1차 동시 대여 / 대기열</span><strong>${activeNow}개 실행 · ${queuedNow}개 대기 (${waves}회전)</strong></div>
            <div><span>트랜잭션 결과</span><strong>${injectError ? "1단계 출금 자동 ROLLBACK (원자성 보존)" : "1·2단계 모두 COMMIT 완료"}</strong></div>
            <div><span>후속 요청 영향</span><strong>${timeoutRisk ? "대기열 회전 중 (timeout 여유 필요)" : "즉시 재대여 가능 (정상)"}</strong></div>
          </div>
        </div>
        <div class="ml-panel ${injectError ? "ml-panel-danger" : ""}">
          <div class="ml-panel-title">
            <span>❌ 수동 대여 후 예외로 반납 누락 (Leak)</span>
            <span class="ml-chip ${injectError ? "is-danger" : "is-warn"}">${injectError ? `유휴 ${aliveIdle}/${maxSize}` : "정상 시에만 통과"}</span>
          </div>
          <div class="ml-slot-grid">${leakSlots}</div>
          <div class="ml-kv-mini">
            <div><span>누수된 커넥션</span><strong>${leakedCount}개 미반납 (회수 불가)</strong></div>
            <div><span>대기열 ${queuedNow}개 운명</span><strong>${leakDeadlock ? "🚨 PoolTimeout 연쇄 장애 발생!" : injectError ? "남은 슬롯 고갈 임박" : "예외 미발생으로 반납됨"}</strong></div>
            <div><span>데이터 정합성</span><strong>${injectError ? "1단계만 부분 커밋 위험 + DB 락 유지" : "정상 커밋"}</strong></div>
          </div>
        </div>
      `;

      if (injectError && leakDeadlock) {
        verdictEl.className = "ml-status-banner is-danger";
        verdictEl.innerHTML = `
          <span class="ml-status-pill">🚨 PoolTimeout 경계 돌파 vs 자동 복구</span>
          <span>예외 발생 시 반납이 누락되면 <strong>${leakedCount}개 커넥션이 영구 점유</strong>되어 대기 중이던 ${queuedNow}개 요청이 모두 <code>PoolTimeout</code>으로 쓰러집니다. 반면 <code>async with</code>는 예외와 동시에 <code>ROLLBACK → 풀 반납</code>을 보장합니다.</span>
        `;
      } else if (timeoutRisk) {
        verdictEl.className = "ml-status-banner is-warn";
        verdictEl.innerHTML = `
          <span class="ml-status-pill">⏳ 대기열 혼잡 주의 (요청 ${concurrency} > max_size ${maxSize})</span>
          <span>대기열에 <strong>${queuedNow}개</strong> 요청이 쌓여 ${waves}회전 처리됩니다. 쿼리가 길어지면 <code>timeout</code>을 넘길 수 있으므로 <code>max_size</code>와 쿼리 최적화 균형이 필요합니다.</span>
        `;
      } else {
        verdictEl.className = "ml-status-banner is-ok";
        verdictEl.innerHTML = `
          <span class="ml-status-pill">✅ 풀 여유 정상 (${activeNow}/${maxSize} 대여 · 대기 ${queuedNow})</span>
          <span>현재 동시 요청은 커넥션 풀 안에서 안정적으로 회전합니다. 동시 요청을 늘리거나 예외 주입을 켜서 한계 상황을 시험해 보세요.</span>
        `;
      }
    }

    concIn.addEventListener("input", () => {
      concurrency = parseInt(concIn.value, 10);
      update();
    });
    maxIn.addEventListener("input", () => {
      maxSize = parseInt(maxIn.value, 10);
      update();
    });
    errIn.addEventListener("change", () => {
      injectError = errIn.checked;
      update();
    });

    update();
  }

  /* =========================================================================
     6. sse-utf8-buffer (unit-09/07)
     ========================================================================= */
  function renderSseUtf8Buffer(container) {
    const body = createShell(
      container,
      "🧪 Micro-Lab · SSE 바이트 절단 & UTF-8 스트림 버퍼 복원기",
      "한글 '환'(ED 99 98) 3바이트 한가운데 절단 시 단순 디코딩 깨짐 vs TextDecoder({stream:true}) + remaining 버퍼 복원",
      "네트워크 TCP 패킷이 <strong>어느 바이트 위치에서 끊겨 도착할지</strong> 슬라이더로 옮겨 보며 단순 디코딩 실패와 안전 버퍼 복원 과정을 대조하세요."
    );

    const RAW_SSE = 'data: {"type":"token","text":"환불 승인 완료"}\n\n';
    const encoder = new TextEncoder();
    const allBytes = encoder.encode(RAW_SSE);

    // '환'의 시작 바이트 인덱스 탐지 (0xED 0x99 0x98)
    let hwanIdx = 30;
    for (let i = 0; i < allBytes.length - 2; i++) {
      if (allBytes[i] === 0xed && allBytes[i + 1] === 0x99 && allBytes[i + 2] === 0x98) {
        hwanIdx = i;
        break;
      }
    }
    let cutPos = hwanIdx + 1; // 기본값: '환' (ED | 99 98) 정중앙 절단!

    body.innerHTML = `
      <div class="ml-controls-grid" style="grid-template-columns:1fr;">
        <label class="ml-control">
          <div class="ml-control-top">
            <span>TCP 청크 절단 바이트 위치 (전체 ${allBytes.length} bytes)</span>
            <strong class="ml-val" data-out="pos"></strong>
          </div>
          <input type="range" min="1" max="${allBytes.length - 1}" step="1" value="${cutPos}" data-in="cut" />
        </label>
      </div>
      <div class="ml-preset-row">
        <span class="ml-preset-label">핵심 절단 위치 프리셋:</span>
        <button type="button" class="ml-pill-btn active" data-cut="${hwanIdx + 1}">🔥 '환' UTF-8 한가운데 (ED | 99 98)</button>
        <button type="button" class="ml-pill-btn" data-cut="${hwanIdx + 2}">🔥 '환' 2번째 바이트 뒤 (ED 99 | 98)</button>
        <button type="button" class="ml-pill-btn" data-cut="16">✂️ JSON 키 중간 절단</button>
        <button type="button" class="ml-pill-btn" data-cut="${allBytes.length - 1}">✂️ \\n\\n 경계 한가운데</button>
      </div>

      <div class="ml-byte-tape-wrap">
        <div class="ml-byte-tape-label">실제 전송 바이트 스트림 (Hex) — <span class="ml-chip is-danger">ED 99 98 = 한글 '환'</span></div>
        <div class="ml-byte-tape" data-out="tape"></div>
      </div>

      <div class="ml-two-col" data-out="compare"></div>
    `;

    const cutIn = body.querySelector('[data-in="cut"]');
    const posOut = body.querySelector('[data-out="pos"]');
    const tapeEl = body.querySelector('[data-out="tape"]');
    const compareEl = body.querySelector('[data-out="compare"]');

    function toHex(b) {
      return b.toString(16).toUpperCase().padStart(2, "0");
    }

    function update() {
      const c1 = allBytes.slice(0, cutPos);
      const c2 = allBytes.slice(cutPos);
      const isInsideHwan = cutPos === hwanIdx + 1 || cutPos === hwanIdx + 2;

      posOut.textContent = `Chunk 1: ${c1.length}B  |  Chunk 2: ${c2.length}B${isInsideHwan ? "  ⚡ '환' UTF-8 3바이트 절단!" : ""}`;

      // 바이트 테이프 렌더링 (핵심 구간 강조)
      const tapeHtml = [];
      for (let i = 0; i < allBytes.length; i++) {
        if (i === cutPos) {
          tapeHtml.push('<span class="ml-cut-marker" title="네트워크 패킷 절단 경계">✂️</span>');
        }
        const isHwan = i >= hwanIdx && i < hwanIdx + 3;
        const partCls = i < cutPos ? "is-c1" : "is-c2";
        tapeHtml.push(
          `<span class="ml-byte ${partCls}${isHwan ? " is-hwan" : ""}" title="byte #${i}">${toHex(allBytes[i])}</span>`
        );
      }
      tapeEl.innerHTML = tapeHtml.join("");

      // ① 단순 디코딩 (stream: false + 청크 단위 즉시 파싱 시도)
      const naive1 = new TextDecoder().decode(c1);
      const naive2 = new TextDecoder().decode(c2);
      const hasMojibake = naive1.includes("\uFFFD") || naive2.includes("\uFFFD");
      let naiveParseErr = "";
      try {
        const stripped = naive1.replace(/^data:\s*/, "").trim();
        JSON.parse(stripped);
      } catch (e) {
        naiveParseErr = e.message;
      }

      // ② 안전 버퍼링 (TextDecoder({stream: true}) + parts.pop())
      const safeDec = new TextDecoder("utf-8");
      let buffer = "";
      buffer += safeDec.decode(c1, { stream: true });
      const parts1 = buffer.split("\n\n");
      const emitted1 = parts1.slice(0, -1);
      buffer = parts1[parts1.length - 1];
      const bufferedAfterC1 = buffer;

      buffer += safeDec.decode(c2, { stream: true });
      buffer += safeDec.decode(); // flush
      const parts2 = buffer.split("\n\n");
      const emitted2 = parts2.slice(0, -1);
      buffer = parts2[parts2.length - 1];

      const completedFrame = emitted1.concat(emitted2).find((f) => f.startsWith("data:"));
      let parsedObj = null;
      if (completedFrame) {
        try {
          parsedObj = JSON.parse(completedFrame.replace(/^data:\s*/, "").trim());
        } catch (_) {}
      }

      compareEl.innerHTML = `
        <div class="ml-panel ml-panel-danger">
          <div class="ml-panel-title">
            <span>❌ ① 단순 디코딩 + 즉시 JSON.parse</span>
            <span class="ml-chip is-danger">${hasMojibake ? "문자 깨짐() + 파싱 실패" : "JSON 파싱 실패"}</span>
          </div>
          <div class="ml-kv-mini">
            <div><span>Chunk 1 디코딩</span><code class="ml-code-inline">${esc(naive1)}</code></div>
            <div><span>Chunk 2 디코딩</span><code class="ml-code-inline">${esc(naive2)}</code></div>
            <div><span>UTF-8 깨짐 여부</span><strong>${hasMojibake ? "🚨 대체 문자( / U+FFFD) 발생 — 한글 '환' 손상!" : "UTF-8 문자 경계는 유지됨"}</strong></div>
            <div><span>즉시 JSON.parse</span><strong class="ml-text-danger">SyntaxError: ${esc(naiveParseErr || "불완전 프레임")}</strong></div>
          </div>
        </div>
        <div class="ml-panel">
          <div class="ml-panel-title">
            <span>✅ ② TextDecoder({stream:true}) + remaining = parts.pop()</span>
            <span class="ml-chip is-ok">무손실 복원 성공</span>
          </div>
          <div class="ml-kv-mini">
            <div><span>Chunk 1 도착 후 buffer</span><code class="ml-code-inline">${esc(bufferedAfterC1)}</code> <small>(미완성 프레임 → 파싱 보류 & 바이트 대기)</small></div>
            <div><span>Chunk 2 병합 후 \\n\\n 분리</span><strong>완성 프레임 1건 추출 → <code>JSON.parse</code> 성공</strong></div>
            <div><span>최종 UI 출력 텍스트</span><strong class="ml-text-ok">"${esc(parsedObj ? parsedObj.text : "")}" (깨짐 0글자)</strong></div>
          </div>
        </div>
      `;
    }

    cutIn.addEventListener("input", () => {
      cutPos = parseInt(cutIn.value, 10);
      body.querySelectorAll("[data-cut]").forEach((b) => b.classList.remove("active"));
      update();
    });
    body.querySelectorAll("[data-cut]").forEach((btn) => {
      btn.addEventListener("click", () => {
        cutPos = parseInt(btn.getAttribute("data-cut"), 10);
        cutIn.value = String(cutPos);
        body.querySelectorAll("[data-cut]").forEach((b) => b.classList.toggle("active", b === btn));
        update();
      });
    });

    update();
  }

  /* =========================================================================
     7. deepagent-offload (unit-10b/01)
     ========================================================================= */
  function renderDeepagentOffload(container) {
    const body = createShell(
      container,
      "🧪 Micro-Lab · Deep Agents 가상 FS 오프로딩 컨텍스트 게이지",
      "도구 출력 크기(2KB~80KB) × 저장 전략(히스토리 직삽입 vs /workspace/result.json 오프로딩) 비교",
      "도구 실행 결과 크기를 늘리고 <strong>저장 방식 토글</strong>을 바꿔 메인 에이전트 컨텍스트 점유율과 서브에이전트 오염 여부를 확인하세요."
    );

    let sizeKb = 48;
    let mode = "offload"; // "inline" | "offload"
    const WINDOW_BUDGET = 32000;
    const BASE_TOKENS = 5200; // 시스템 프롬프트 + 이전 4턴 대화

    body.innerHTML = `
      <div class="ml-controls-grid">
        <label class="ml-control">
          <div class="ml-control-top">
            <span>도구 실행 결과 원본 크기 (예: 경비 장부 JSON/CSV)</span>
            <strong class="ml-val" data-out="kb">48 KB</strong>
          </div>
          <input type="range" min="2" max="80" step="2" value="48" data-in="kb" />
          <div class="ml-range-marks"><span>2 KB</span><span>40 KB</span><span>80 KB</span></div>
        </label>
        <div class="ml-control">
          <div class="ml-control-top"><span>도구 결과 저장 방식</span></div>
          <div class="ml-mode-switch" role="group" aria-label="도구 결과 저장 방식">
            <button type="button" class="ml-seg-btn" data-mode="inline">❌ 메시지 히스토리 직삽입</button>
            <button type="button" class="ml-seg-btn active" data-mode="offload">✅ 가상 FS 오프로딩 + 요약 포인터</button>
          </div>
        </div>
      </div>

      <div class="ml-gauge-card">
        <div class="ml-gauge-head">
          <span>메인 에이전트 컨텍스트 윈도우 사용량 (운영 안전 예산 ${formatInt(WINDOW_BUDGET)} tok 기준)</span>
          <strong data-out="pct"></strong>
        </div>
        <div class="ml-gauge-track">
          <div class="ml-gauge-base" style="width:${((BASE_TOKENS / WINDOW_BUDGET) * 100).toFixed(1)}%" title="기본 시스템+대화 5,200 tok"></div>
          <div class="ml-gauge-fill" data-out="bar"></div>
        </div>
        <div class="ml-gauge-metrics" data-out="metrics"></div>
      </div>

      <div class="ml-two-col" data-out="details"></div>
      <div class="ml-status-banner" data-out="verdict" aria-live="polite" style="margin-top:12px;"></div>
    `;

    const kbIn = body.querySelector('[data-in="kb"]');
    const kbOut = body.querySelector('[data-out="kb"]');
    const pctOut = body.querySelector('[data-out="pct"]');
    const barEl = body.querySelector('[data-out="bar"]');
    const metricsEl = body.querySelector('[data-out="metrics"]');
    const detailsEl = body.querySelector('[data-out="details"]');
    const verdictEl = body.querySelector('[data-out="verdict"]');

    function update() {
      kbOut.textContent = `${sizeKb} KB`;
      const rawTokens = Math.round(sizeKb * 380); // 한글/JSON 평균 ~380 tok/KB
      const pointerTokens = 180;
      const addedTokens = mode === "inline" ? rawTokens : pointerTokens;
      const totalTokens = BASE_TOKENS + addedTokens;
      const pct = Math.round((totalTokens / WINDOW_BUDGET) * 100);
      const savedPct = rawTokens > 0 ? Math.max(0, Math.round(((rawTokens - pointerTokens) / rawTokens) * 100)) : 0;

      pctOut.textContent = `${formatInt(totalTokens)} / ${formatInt(WINDOW_BUDGET)} tok (${pct}%)`;
      const addedPctWidth = Math.min(100 - (BASE_TOKENS / WINDOW_BUDGET) * 100, (addedTokens / WINDOW_BUDGET) * 100);
      barEl.style.left = `${((BASE_TOKENS / WINDOW_BUDGET) * 100).toFixed(1)}%`;
      barEl.style.width = `${Math.max(1, addedPctWidth).toFixed(1)}%`;
      barEl.className = "ml-gauge-fill ml-gauge-stacked " + (pct >= 90 ? "is-danger" : pct >= 60 ? "is-warn" : "is-ok");

      metricsEl.innerHTML = `
        <span>기본 대화: <strong>${formatInt(BASE_TOKENS)} tok</strong></span>
        <span>도구 반환 주입량: <strong>${formatInt(addedTokens)} tok</strong></span>
        <span>가상 FS 격리 보존: <strong>${mode === "offload" ? `${sizeKb} KB 무손실 저장 (${savedPct}% 컨텍스트 절감)` : "미사용 (전량 대화창 유입)"}</strong></span>
      `;

      const payloadPreview =
        mode === "inline"
          ? `ToolMessage(content='[{"id":1,"item":"세미나 대관","amt":450000}, ... (${sizeKb}KB 원문 전체가 다음 모든 턴에 반복 과금됨)]')`
          : `ToolMessage(content='{"offloaded_path": "/workspace/result.json", "size_kb": ${sizeKb}, "preview": "상위 3행 요약...", "hint": "필요 시 read_file(offset, limit)로 부분 조회"}')`;

      const subagentStatus =
        mode === "inline" && sizeKb >= 16
          ? `<span class="ml-chip is-danger">🔴 서브에이전트 컨텍스트 오염</span><p>원문 ${formatInt(rawTokens)} 토큰이 대화 이력에 그대로 쌓여, 후속 추론 집중력 저하(Context Rot) 및 서브에이전트 위임 시 불필요한 비용 폭증이 발생합니다.</p>`
          : mode === "inline"
          ? `<span class="ml-chip is-warn">🟠 소규모라 통과 중 (누적 시 위험)</span><p>단일 호출은 작지만 도구를 4~5회만 반복 호출해도 히스토리가 빠르게 비대해집니다.</p>`
          : `<span class="ml-chip is-ok">🟢 서브에이전트 컨텍스트 청결 유지</span><p>메인 대화창에는 <strong>180 tok 포인터</strong>만 남기고, ${sizeKb}KB 원본은 <code>/workspace/result.json</code>에 무손실 보관하여 필요한 서브에이전트만 부분 열람합니다.</p>`;

      detailsEl.innerHTML = `
        <div class="ml-panel">
          <div class="ml-panel-title">💬 메인 히스토리에 들어가는 ToolMessage</div>
          <pre class="ml-code-mini">${esc(payloadPreview)}</pre>
        </div>
        <div class="ml-panel">
          <div class="ml-panel-title">🛡️ 서브에이전트 컨텍스트 오염 판정</div>
          <div class="ml-subagent-box">${subagentStatus}</div>
        </div>
      `;

      if (mode === "inline" && pct >= 90) {
        verdictEl.className = "ml-status-banner is-danger";
        verdictEl.innerHTML = `<span class="ml-status-pill">🚨 컨텍스트 예산 ${pct}% 초과 위험!</span><span>${sizeKb}KB 도구 출력을 대화창에 직삽입하면 예산(${formatInt(WINDOW_BUDGET)} tok)을 위협합니다. <strong>가상 FS 오프로딩</strong>으로 전환해 보세요.</span>`;
      } else if (mode === "inline") {
        verdictEl.className = "ml-status-banner is-warn";
        verdictEl.innerHTML = `<span class="ml-status-pill">⚠️ 직삽입 누적 비용 증가 중 (${formatInt(addedTokens)} tok 추가)</span><span>매 후속 턴마다 이 원문이 반복 입력됩니다. 20KB 이상 대용량 결과는 가상 FS 오프로딩이 표준입니다.</span>`;
      } else {
        verdictEl.className = "ml-status-banner is-ok";
        verdictEl.innerHTML = `<span class="ml-status-pill">✅ 무손실 오프로딩 작동 (${savedPct}% 토큰 절감)</span><span>원본 ${sizeKb}KB 데이터를 1바이트도 버리지 않고 <code>/workspace/result.json</code>에 보존하면서 메인 컨텍스트 점유율을 <strong>${pct}%</strong>로 유지했습니다.</span>`;
      }
    }

    kbIn.addEventListener("input", () => {
      sizeKb = parseInt(kbIn.value, 10);
      update();
    });
    body.querySelectorAll("[data-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        mode = btn.getAttribute("data-mode");
        body.querySelectorAll("[data-mode]").forEach((b) => b.classList.toggle("active", b === btn));
        update();
      });
    });

    update();
  }

  /* =========================================================================
     8. graphrag-hop-compare (appendix/13)
     ========================================================================= */
  function renderGraphragHopCompare(container) {
    const body = createShell(
      container,
      "🧪 Micro-Lab · PostgreSQL WITH RECURSIVE vs Neo4j Cypher 다중 홉 비교기",
      "탐색 홉 수(1~3 hops) · 순환 간선(Cycle) 포함 시 방문 행 확장 & 도달 경로 동시 비교",
      "홉 수와 <strong>순환 간선 포함 토글</strong>을 조작하여 좌측 PostgreSQL <code>NOT (dst.id = ANY(visited))</code> 방문 행 확장과 우측 Neo4j <code>MATCH p=(s)-[*1..N]->(t)</code> 경로를 나란히 비교하세요."
    );

    const NODES = [
      { id: 1, name: "네오소재", type: "Supplier" },
      { id: 2, name: "양극재 분말", type: "Material" },
      { id: 3, name: "고밀도 배터리셀", type: "Component" },
      { id: 4, name: "EV-Pro 2027", type: "Product" }
    ];

    const BASE_EDGES = [
      { src: 1, dst: 2, rel: "SUPPLIES", doc: "DOC-SC-01" },
      { src: 2, dst: 3, rel: "USED_IN", doc: "DOC-SC-02" },
      { src: 3, dst: 4, rel: "USED_IN", doc: "DOC-SC-03" }
    ];
    const CYCLE_EDGE = { src: 3, dst: 1, rel: "RECYCLES_TO", doc: "DOC-CYCLE-99", isCycle: true };

    let maxHops = 2;
    let includeCycle = true;

    body.innerHTML = `
      <div class="ml-reducer-toolbar">
        <div class="ml-mode-switch" role="group" aria-label="탐색 홉 수 선택">
          <button type="button" class="ml-seg-btn" data-hop="1">1 hop</button>
          <button type="button" class="ml-seg-btn active" data-hop="2">2 hops</button>
          <button type="button" class="ml-seg-btn" data-hop="3">3 hops</button>
        </div>
        <label class="ml-switch-box ml-switch-inline">
          <input type="checkbox" data-in="cycle" checked />
          <span class="ml-switch-slider"></span>
          <span class="ml-switch-label"><strong>순환 간선 포함</strong> <small>(고밀도 배터리셀 → 네오소재 역참조)</small></span>
        </label>
      </div>

      <div class="ml-two-col">
        <div class="ml-panel">
          <div class="ml-panel-title">
            <span>🐘 PostgreSQL WITH RECURSIVE 방문 행 확장</span>
            <span class="ml-chip is-info" data-out="pg-badge"></span>
          </div>
          <pre class="ml-code-mini" data-out="pg-sql"></pre>
          <div class="ml-table-wrap">
            <table class="ml-mini-table">
              <thead><tr><th>depth</th><th>도달 노드</th><th>visited[]</th><th>상태</th></tr></thead>
              <tbody data-out="pg-rows"></tbody>
            </table>
          </div>
        </div>

        <div class="ml-panel">
          <div class="ml-panel-title">
            <span>🕸️ Neo4j Cypher 패턴 경로 & 도달 엔티티</span>
            <span class="ml-chip is-ok" data-out="neo-badge"></span>
          </div>
          <pre class="ml-code-mini" data-out="neo-cypher"></pre>
          <div class="ml-graph-nodes" data-out="neo-graph"></div>
          <div class="ml-reached-list" data-out="neo-paths"></div>
        </div>
      </div>

      <div class="ml-status-banner" data-out="verdict" aria-live="polite" style="margin-top:12px;"></div>
    `;

    const pgBadge = body.querySelector('[data-out="pg-badge"]');
    const pgSql = body.querySelector('[data-out="pg-sql"]');
    const pgRowsEl = body.querySelector('[data-out="pg-rows"]');
    const neoBadge = body.querySelector('[data-out="neo-badge"]');
    const neoCypher = body.querySelector('[data-out="neo-cypher"]');
    const neoGraph = body.querySelector('[data-out="neo-graph"]');
    const neoPaths = body.querySelector('[data-out="neo-paths"]');
    const verdictEl = body.querySelector('[data-out="verdict"]');

    function nodeById(id) {
      return NODES.find((n) => n.id === id);
    }

    function update() {
      const edges = includeCycle ? BASE_EDGES.concat([CYCLE_EDGE]) : BASE_EDGES.slice();

      // BFS simulating WITH RECURSIVE + NOT (dst.id = ANY(visited))
      const rows = [
        { depth: 0, curr: 1, visited: [1], path: ["네오소재"], rels: [], blocked: false }
      ];
      let frontier = [rows[0]];
      let blockedCount = 0;

      for (let d = 1; d <= maxHops; d++) {
        const nextFrontier = [];
        frontier.forEach((state) => {
          edges
            .filter((e) => e.src === state.curr)
            .forEach((e) => {
              const already = state.visited.includes(e.dst);
              const nextRow = {
                depth: d,
                curr: e.dst,
                visited: state.visited.concat([e.dst]),
                path: state.path.concat([nodeById(e.dst).name]),
                rels: state.rels.concat([e.rel]),
                blocked: already
              };
              rows.push(nextRow);
              if (already) {
                blockedCount += 1;
              } else {
                nextFrontier.push(nextRow);
              }
            });
        });
        frontier = nextFrontier;
      }

      const validRows = rows.filter((r) => !r.blocked);
      const reachedIds = new Set(validRows.map((r) => r.curr));

      pgBadge.textContent = `확장 행 ${validRows.length}건${blockedCount ? ` · 순환 차단 ${blockedCount}건` : ""}`;
      pgSql.textContent =
        `WITH RECURSIVE traverse AS (...)\n` +
        `WHERE t.depth < ${maxHops} AND NOT (e.dst_id = ANY(t.visited_ids));`;

      pgRowsEl.innerHTML = rows
        .map((r) => {
          const n = nodeById(r.curr);
          return `
            <tr class="${r.blocked ? "is-blocked-row" : r.depth === maxHops ? "is-leaf-row" : ""}">
              <td><code>${r.depth}</code></td>
              <td><strong>${esc(n.name)}</strong> <small>(id=${n.id})</small></td>
              <td><code>[${r.visited.join(", ")}]</code></td>
              <td>${
                r.blocked
                  ? '<span class="ml-chip is-danger">🛡️ Cycle 차단 (ANY)</span>'
                  : r.depth === 0
                  ? '<span class="ml-chip">Anchor</span>'
                  : '<span class="ml-chip is-ok">통과</span>'
              }</td>
            </tr>`;
        })
        .join("");

      neoBadge.textContent = `도달 엔티티 ${reachedIds.size}/4개`;
      neoCypher.textContent =
        `MATCH p = (s:Entity {name: '네오소재'})-[*1..${maxHops}]->(t:Entity)\n` +
        `WHERE ALL(n IN nodes(p) WHERE single(x IN nodes(p) WHERE x = n))\n` +
        `RETURN [n IN nodes(p) | n.name] AS path;`;

      neoGraph.innerHTML =
        NODES.map((n, i) => {
          const active = reachedIds.has(n.id);
          const arrow =
            i < NODES.length - 1
              ? `<span class="ml-g-edge ${reachedIds.has(NODES[i + 1].id) ? "is-lit" : ""}">—[${BASE_EDGES[i].rel}]→</span>`
              : "";
          return `<span class="ml-g-node ${active ? "is-lit" : ""}">${esc(n.name)}<small>${esc(n.type)}</small></span>${arrow}`;
        }).join("") +
        (includeCycle
          ? `<div class="ml-cycle-note ${blockedCount > 0 ? "is-triggered" : ""}">↩ 순환 간선 활성: 고밀도 배터리셀 —[RECYCLES_TO]→ 네오소재 ${
              blockedCount > 0 ? "(3홉에서 무한 루프 감지 및 안전 차단됨!)" : "(3홉 도달 시 역참조 차단 발동)"
            }</div>`
          : "");

      const nonAnchorPaths = validRows.filter((r) => r.depth > 0);
      neoPaths.innerHTML = nonAnchorPaths
        .map(
          (r) =>
            `<div class="ml-path-item"><span class="ml-chip is-info">${r.depth} hop</span> <span>${r.path.map(esc).join(" → ")}</span></div>`
        )
        .join("");

      if (blockedCount > 0) {
        verdictEl.className = "ml-status-banner is-ok";
        verdictEl.innerHTML = `<span class="ml-status-pill">🛡️ 순환 루프(Cycle) 차단 확인!</span><span>${maxHops}홉 탐색 중 <code>고밀도 배터리셀 → 네오소재</code> 역참조가 감지되었으나, PostgreSQL의 <code>NOT (dst_id = ANY(visited_ids))</code>와 Cypher 노드 중복 제약이 무한 루프를 안전하게 끊었습니다.</span>`;
      } else {
        verdictEl.className = "ml-status-banner is-info";
        verdictEl.innerHTML = `<span class="ml-status-pill">🔗 ${maxHops}홉 탐색 일치 (${nonAnchorPaths.length}개 경로)</span><span>PostgreSQL <code>WITH RECURSIVE</code>와 Neo4j <code>Cypher</code> 모두 동일한 ${reachedIds.size}개 엔티티에 도달합니다.${
          includeCycle && maxHops < 3 ? " <strong>3 hops</strong>를 선택하면 순환 간선 차단 동작을 확인할 수 있습니다." : ""
        }</span>`;
      }
    }

    body.querySelectorAll("[data-hop]").forEach((btn) => {
      btn.addEventListener("click", () => {
        maxHops = parseInt(btn.getAttribute("data-hop"), 10);
        body.querySelectorAll("[data-hop]").forEach((b) => b.classList.toggle("active", b === btn));
        update();
      });
    });
    body.querySelector('[data-in="cycle"]').addEventListener("change", (e) => {
      includeCycle = e.target.checked;
      update();
    });

    update();
  }

  /* =========================================================================
     Registry & Auto-Initialization
     ========================================================================= */
  const LAB_RENDERERS = {
    "chunking-slicer": renderChunkingSlicer,
    "rrf-fusion": renderRrfFusion,
    "reducer-board": renderReducerBoard,
    "mcp-token-gauge": renderMcpTokenGauge,
    "acid-pool-lab": renderAcidPoolLab,
    "sse-utf8-buffer": renderSseUtf8Buffer,
    "deepagent-offload": renderDeepagentOffload,
    "graphrag-hop-compare": renderGraphragHopCompare
  };

  function renderLab(el) {
    if (!el || el.dataset.microLabInit === "1") return false;
    const labId = (el.getAttribute("data-lab") || "").trim();
    const fn = LAB_RENDERERS[labId];
    if (typeof fn !== "function") return false;
    el.dataset.microLabInit = "1";
    fn(el);
    return true;
  }

  function initAll(root) {
    const scope = root || document;
    const nodes = scope.querySelectorAll(".micro-lab[data-lab]");
    let count = 0;
    nodes.forEach((el) => {
      if (renderLab(el)) count += 1;
    });
    return count;
  }

  window.CourseMicroLabs = {
    LAB_IDS: Object.keys(LAB_RENDERERS),
    renderLab: renderLab,
    initAll: initAll
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => initAll(document));
  } else {
    initAll(document);
  }
})();
