/* 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 — LangGraph 인터랙티브 SVG 애니메이션 워크플로 엔진 (오프라인 · 외부 의존성 0) */
(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";
  let instanceCounter = 0;

  function escHtml(str) {
    return String(str == null ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function svgEl(tag, attrs, text) {
    const el = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v !== undefined && v !== null) el.setAttribute(k, String(v));
      }
    }
    if (text !== undefined && text !== null) {
      el.textContent = String(text);
    }
    return el;
  }

  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }

  function measureNodeBox(n) {
    const kind = n.kind || "node";
    const labelStr = String(n.label || n.id || "");
    const subStr = n.sub ? String(n.sub) : "";
    const isTerminal = kind === "start" || kind === "end";

    // 한글(2배 폭 근사)과 영문 길이를 감안해 안전한 기본 폭 계산
    const textWidth = (s, mono) => {
      let units = 0;
      for (const ch of s) {
        units += /[\u3131-\uD79D]/.test(ch) ? 1.65 : 1.0;
      }
      return units * (mono ? 7.6 : 6.4);
    };

    const autoW = isTerminal
      ? Math.max(106, Math.ceil(textWidth(labelStr, true) + 34))
      : Math.max(
          132,
          Math.ceil(Math.max(textWidth(labelStr, true), textWidth(subStr, false)) + 34)
        );

    const w = typeof n.w === "number" ? n.w : autoW;
    const h =
      typeof n.h === "number"
        ? n.h
        : isTerminal
        ? 36
        : subStr
        ? kind === "subgraph"
          ? 56
          : 52
        : 40;

    return {
      x: Number(n.x || 0),
      y: Number(n.y || 0),
      w,
      h,
      rx: isTerminal ? Math.round(h / 2) : kind === "subgraph" ? 12 : 11,
      kind,
    };
  }

  function pickAnchors(srcBox, dstBox, edge) {
    const dx = dstBox.x - srcBox.x;
    const dy = dstBox.y - srcBox.y;
    const curve = edge.curve;

    let fromA = edge.fromAnchor || "auto";
    let toA = edge.toAnchor || "auto";

    if (fromA === "auto" || toA === "auto") {
      if (curve === "loop-top") {
        if (fromA === "auto") fromA = "top";
        if (toA === "auto") toA = "top";
      } else if (curve === "loop-bottom") {
        if (fromA === "auto") fromA = "bottom";
        if (toA === "auto") toA = "bottom";
      } else if (curve === "loop-right") {
        if (fromA === "auto") fromA = "right";
        if (toA === "auto") toA = "right";
      } else if (curve === "loop-left") {
        if (fromA === "auto") fromA = "left";
        if (toA === "auto") toA = "left";
      } else if (Math.abs(dx) >= Math.abs(dy) * 0.9) {
        if (fromA === "auto") fromA = dx >= 0 ? "right" : "left";
        if (toA === "auto") toA = dx >= 0 ? "left" : "right";
      } else {
        if (fromA === "auto") fromA = dy >= 0 ? "bottom" : "top";
        if (toA === "auto") toA = dy >= 0 ? "top" : "bottom";
      }
    }

    const pt = (b, anchor, pad) => {
      const p = pad || 0;
      if (anchor === "top") return { x: b.x, y: b.y - b.h / 2 - p };
      if (anchor === "bottom") return { x: b.x, y: b.y + b.h / 2 + p };
      if (anchor === "left") return { x: b.x - b.w / 2 - p, y: b.y };
      return { x: b.x + b.w / 2 + p, y: b.y };
    };

    return {
      p1: pt(srcBox, fromA, 1),
      p2: pt(dstBox, toA, 4),
      fromA,
      toA,
    };
  }

  function buildEdgePath(srcBox, dstBox, edge) {
    const { p1, p2, fromA, toA } = pickAnchors(srcBox, dstBox, edge);

    if (Array.isArray(edge.waypoints) && edge.waypoints.length) {
      const pts = [p1, ...edge.waypoints.map(([x, y]) => ({ x, y })), p2];
      let d = `M ${pts[0].x.toFixed(1)} ${pts[0].y.toFixed(1)}`;
      for (let i = 1; i < pts.length; i++) {
        d += ` L ${pts[i].x.toFixed(1)} ${pts[i].y.toFixed(1)}`;
      }
      return d;
    }

    const dx = p2.x - p1.x;
    const dy = p2.y - p1.y;
    const dist = Math.hypot(dx, dy) || 1;
    const curve = edge.curve;

    if (curve === "loop-top") {
      const lift = typeof edge.loopOffset === "number" ? edge.loopOffset : Math.max(54, Math.min(92, Math.abs(dx) * 0.24 + 42));
      const topY = Math.min(p1.y, p2.y) - lift;
      return `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} C ${p1.x.toFixed(1)} ${topY.toFixed(1)}, ${p2.x.toFixed(1)} ${topY.toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
    }
    if (curve === "loop-bottom") {
      const drop = typeof edge.loopOffset === "number" ? edge.loopOffset : Math.max(54, Math.min(92, Math.abs(dx) * 0.24 + 42));
      const botY = Math.max(p1.y, p2.y) + drop;
      return `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} C ${p1.x.toFixed(1)} ${botY.toFixed(1)}, ${p2.x.toFixed(1)} ${botY.toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
    }
    if (curve === "loop-right") {
      const push = typeof edge.loopOffset === "number" ? edge.loopOffset : Math.max(58, Math.min(96, Math.abs(dy) * 0.28 + 44));
      const rightX = Math.max(p1.x, p2.x) + push;
      return `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} C ${rightX.toFixed(1)} ${p1.y.toFixed(1)}, ${rightX.toFixed(1)} ${p2.y.toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
    }
    if (curve === "loop-left") {
      const push = typeof edge.loopOffset === "number" ? edge.loopOffset : Math.max(58, Math.min(96, Math.abs(dy) * 0.28 + 44));
      const leftX = Math.min(p1.x, p2.x) - push;
      return `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} C ${leftX.toFixed(1)} ${p1.y.toFixed(1)}, ${leftX.toFixed(1)} ${p2.y.toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
    }

    if (typeof curve === "number" && curve !== 0) {
      const mx = (p1.x + p2.x) / 2;
      const my = (p1.y + p2.y) / 2;
      // 수직 법선 방향으로 굽힘 (양수는 아래/오른쪽, 음수는 위/왼쪽 느낌)
      const nx = -dy / dist;
      const ny = dx / dist;
      const cx = mx + nx * curve;
      const cy = my + ny * curve;
      return `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} Q ${cx.toFixed(1)} ${cy.toFixed(1)} ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
    }

    // 대각선 팬아웃/팬인(수평·수직 축이 어긋난 경우)은 부드러운 S-커브 적용
    if ((fromA === "right" || fromA === "left") && Math.abs(dy) > 10) {
      const c1x = p1.x + dx * 0.48;
      const c2x = p2.x - dx * 0.48;
      return `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} C ${c1x.toFixed(1)} ${p1.y.toFixed(1)}, ${c2x.toFixed(1)} ${p2.y.toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
    }
    if ((fromA === "bottom" || fromA === "top") && Math.abs(dx) > 10) {
      const c1y = p1.y + dy * 0.48;
      const c2y = p2.y - dy * 0.48;
      return `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} C ${p1.x.toFixed(1)} ${c1y.toFixed(1)}, ${p2.x.toFixed(1)} ${c2y.toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
    }

    return `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} L ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
  }

  function resolveTabModel(spec, tab) {
    return {
      id: tab.id || "default",
      label: tab.label || "실행 흐름",
      summary: tab.summary || "",
      viewBox: tab.viewBox || spec.viewBox || [860, 280],
      groups: tab.groups !== undefined ? tab.groups : spec.groups || [],
      nodes: tab.nodes !== undefined ? tab.nodes : spec.nodes || [],
      edges: tab.edges !== undefined ? tab.edges : spec.edges || [],
      stages: tab.stages || spec.stages || [],
    };
  }

  function statusMeta(status, isParallel) {
    if (isParallel || status === "parallel") {
      return { key: "parallel", pill: "⚡ 동시 병렬 실행", color: "#0284c7" };
    }
    if (status === "loop") {
      return { key: "loop", pill: "↺ 루프 재진입", color: "#d97706" };
    }
    if (status === "pause") {
      return { key: "pause", pill: "⏸ interrupt 대기", color: "#d97706" };
    }
    if (status === "done") {
      return { key: "done", pill: "✓ 실행 완료", color: "#059669" };
    }
    if (status === "warn" || status === "abstain") {
      return { key: "warn", pill: "🛑 보류 · 차단", color: "#e11d48" };
    }
    return { key: "flow", pill: "▶ 노드 실행 중", color: "#2563eb" };
  }

  function initOne(container) {
    if (!container || container.dataset.lgFlowReady === "1") return;
    const specScript = container.querySelector("script.lg-flow-spec");
    if (!specScript) return;

    let spec;
    try {
      spec = JSON.parse(specScript.textContent || "{}");
    } catch (err) {
      console.warn("[lg-flow] Invalid JSON spec:", err);
      return;
    }

    const rawTabs =
      Array.isArray(spec.tabs) && spec.tabs.length
        ? spec.tabs
        : [
            {
              id: "main",
              label: "실행 흐름",
              summary: spec.summary || "",
              stages: spec.stages || [],
            },
          ];

    const tabs = rawTabs.map((t) => resolveTabModel(spec, t));
    if (!tabs.length) return;

    container.dataset.lgFlowReady = "1";
    const instId = ++instanceCounter;
    const prefersReduced =
      typeof window.matchMedia === "function" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const hasMultipleTabs = tabs.length > 1;
    const hasAnyParallel = tabs.some((t) =>
      t.stages.some(
        (st) =>
          st.parallel === true ||
          st.status === "parallel" ||
          (Array.isArray(st.edges) && st.edges.length >= 2) ||
          (Array.isArray(st.nodes) && st.nodes.length >= 2)
      )
    );
    const hasAnySubgraph = tabs.some(
      (t) =>
        (t.groups && t.groups.length > 0) ||
        t.nodes.some((n) => n.kind === "subgraph")
    );
    const hasAnyDashed = tabs.some((t) =>
      t.edges.some((e) => e.style === "dashed")
    );

    const badgeText = spec.badge || (hasAnyParallel ? "⚡ LangGraph 병렬 SVG 흐름" : "🎬 LangGraph SVG 흐름");
    const titleText = spec.title || "LangGraph 워크플로 실행 흐름";
    const subtitleText = spec.subtitle || "";

    container.innerHTML = `
      <div class="lgf-header">
        <div class="lgf-title-wrap">
          <span class="lgf-badge">${escHtml(badgeText)}</span>
          <strong class="lgf-title">${escHtml(titleText)}</strong>
        </div>
        <div class="lgf-controls">
          <button type="button" class="lgf-btn lgf-prev" aria-label="이전 단계" title="이전 단계">◀</button>
          <button type="button" class="lgf-btn lgf-play" aria-label="재생 또는 일시정지">⏸ 일시정지</button>
          <button type="button" class="lgf-btn lgf-next" aria-label="다음 단계" title="다음 단계">▶</button>
          <button type="button" class="lgf-btn lgf-replay" aria-label="처음부터 다시 재생" title="처음부터 다시">↻</button>
        </div>
      </div>
      ${subtitleText ? `<div class="lgf-subtitle">${escHtml(subtitleText)}</div>` : ""}
      ${
        hasMultipleTabs
          ? `<div class="lgf-tabs" role="tablist" aria-label="워크플로 분기 선택">
              ${tabs
                .map(
                  (t, i) =>
                    `<button type="button" class="lgf-tab${i === 0 ? " is-active" : ""}" role="tab" aria-selected="${i === 0 ? "true" : "false"}" data-tab-idx="${i}">${escHtml(t.label)}</button>`
                )
                .join("")}
            </div>`
          : ""
      }
      <div class="lgf-summary-bar" hidden></div>
      <div class="lgf-stage-wrap">
        <div class="lgf-canvas-host" role="tabpanel"></div>
      </div>
      <div class="lgf-footer">
        <div class="lgf-progress-row">
          <div class="lgf-dots"></div>
          <div class="lgf-legend">
            <span class="lgf-leg"><i class="lgf-leg-line is-solid"></i>고정 간선</span>
            ${hasAnyDashed ? '<span class="lgf-leg"><i class="lgf-leg-line is-dashed"></i>조건 · Send 분기</span>' : ""}
            ${hasAnyParallel ? '<span class="lgf-leg"><i class="lgf-leg-dot is-par"></i>동시 병렬 패킷</span>' : ""}
            ${hasAnySubgraph ? '<span class="lgf-leg"><i class="lgf-leg-box"></i>서브그래프</span>' : ""}
          </div>
        </div>
        <div class="lgf-caption-box">
          <div class="lgf-caption-top">
            <span class="lgf-status-pill"></span>
            <span class="lgf-step-counter"></span>
          </div>
          <div class="lgf-caption-text"></div>
          <div class="lgf-state-strip" hidden>
            <span class="lgf-state-label">State</span>
            <code class="lgf-state-code"></code>
          </div>
        </div>
      </div>
    `;

    const tabBtns = Array.from(container.querySelectorAll(".lgf-tab"));
    const prevBtn = container.querySelector(".lgf-prev");
    const nextBtn = container.querySelector(".lgf-next");
    const playBtn = container.querySelector(".lgf-play");
    const replayBtn = container.querySelector(".lgf-replay");
    const summaryBar = container.querySelector(".lgf-summary-bar");
    const canvasHost = container.querySelector(".lgf-canvas-host");
    const dotsWrap = container.querySelector(".lgf-dots");
    const statusPillEl = container.querySelector(".lgf-status-pill");
    const stepCounterEl = container.querySelector(".lgf-step-counter");
    const captionTextEl = container.querySelector(".lgf-caption-text");
    const stateStripEl = container.querySelector(".lgf-state-strip");
    const stateCodeEl = container.querySelector(".lgf-state-code");

    let activeTabIdx = 0;
    let stageIdx = 0;
    let isPlaying = !prefersReduced;
    let inViewport = true;
    let hoverPaused = false;
    let rafId = null;
    let stageStartTs = 0;
    let phase = "travel"; // "travel" | "dwell"
    let dwellStartTs = 0;
    let currentScene = null;

    const TRAVEL_MS = prefersReduced ? 0 : 780;
    const DWELL_MS = 1750;

    function updatePlayBtn() {
      if (!playBtn) return;
      playBtn.classList.toggle("is-playing", isPlaying);
      playBtn.textContent = isPlaying ? "⏸ 일시정지" : "▶ 재생";
    }

    function buildScene(tab) {
      const [vbW, vbH] = tab.viewBox;
      const svg = svgEl("svg", {
        viewBox: `0 0 ${vbW} ${vbH}`,
        class: "lgf-svg",
        role: "img",
        "aria-label": `${titleText} — ${tab.label}`,
      });

      const defs = svgEl("defs");
      const markerPalette = [
        ["muted", "#94a3b8"],
        ["visited", "#059669"],
        ["flow", "#2563eb"],
        ["parallel", "#0284c7"],
        ["loop", "#d97706"],
        ["pause", "#d97706"],
        ["done", "#059669"],
        ["warn", "#e11d48"],
      ];
      markerPalette.forEach(([key, color]) => {
        const m = svgEl("marker", {
          id: `lgf-${instId}-arr-${key}`,
          markerWidth: 9,
          markerHeight: 9,
          refX: 7.4,
          refY: 4.5,
          orient: "auto",
          markerUnits: "userSpaceOnUse",
        });
        m.appendChild(svgEl("path", { d: "M 0 0.8 L 8.2 4.5 L 0 8.2 Z", fill: color }));
        defs.appendChild(m);
      });

      const filter = svgEl("filter", {
        id: `lgf-${instId}-glow`,
        x: "-60%",
        y: "-60%",
        width: "220%",
        height: "220%",
      });
      filter.appendChild(svgEl("feGaussianBlur", { stdDeviation: "3.2", result: "blur" }));
      const merge = svgEl("feMerge");
      merge.appendChild(svgEl("feMergeNode", { in: "blur" }));
      merge.appendChild(svgEl("feMergeNode", { in: "SourceGraphic" }));
      filter.appendChild(merge);
      defs.appendChild(filter);
      svg.appendChild(defs);

      // 레이어 순서: 그룹 → 엣지 → 엣지 라벨 → 노드 → 리플 → 패킷
      const gGroups = svgEl("g", { class: "lgf-layer-groups" });
      const gEdges = svgEl("g", { class: "lgf-layer-edges" });
      const gEdgeLabels = svgEl("g", { class: "lgf-layer-edge-labels" });
      const gNodes = svgEl("g", { class: "lgf-layer-nodes" });
      const gRipples = svgEl("g", { class: "lgf-layer-ripples" });
      const gPackets = svgEl("g", { class: "lgf-layer-packets" });

      svg.appendChild(gGroups);
      svg.appendChild(gEdges);
      svg.appendChild(gEdgeLabels);
      svg.appendChild(gNodes);
      svg.appendChild(gRipples);
      svg.appendChild(gPackets);

      // 탭에서 실제로 쓰이는 노드·엣지 집합 (미선택 분기를 시각적으로 흐리게 처리)
      const tabNodeSet = new Set();
      const tabEdgeSet = new Set();
      tab.stages.forEach((st) => {
        (st.nodes || []).forEach((id) => tabNodeSet.add(id));
        (st.edges || []).forEach((id) => tabEdgeSet.add(id));
      });

      // 1. 서브그래프/병렬 그룹 박스
      const groupEls = new Map();
      (tab.groups || []).forEach((gr) => {
        const tone = gr.tone || "indigo";
        const grp = svgEl("g", { class: `lgf-group tone-${tone}` });
        grp.appendChild(
          svgEl("rect", {
            x: gr.x,
            y: gr.y,
            width: gr.w,
            height: gr.h,
            rx: 14,
            class: "lgf-group-box",
          })
        );
        if (gr.label) {
          const pillX = gr.x + 14;
          const pillY = gr.y - 11;
          const pRect = svgEl("rect", {
            x: pillX,
            y: pillY,
            width: Math.max(96, gr.w - 28),
            height: 22,
            rx: 11,
            class: "lgf-group-pill",
          });
          const pTxt = svgEl(
            "text",
            {
              x: pillX + Math.max(96, gr.w - 28) / 2,
              y: pillY + 14.5,
              "text-anchor": "middle",
              class: "lgf-group-label",
            },
            gr.label
          );
          grp.appendChild(pRect);
          grp.appendChild(pTxt);
          grp._pillRect = pRect;
          grp._pillText = pTxt;
          grp._groupSpec = gr;
        }
        gGroups.appendChild(grp);
        if (gr.id) groupEls.set(gr.id, grp);
      });

      // 2. 노드 좌표 계산
      const nodeMap = new Map();
      const nodeEls = new Map();
      tab.nodes.forEach((n) => {
        const box = measureNodeBox(n);
        nodeMap.set(n.id, { spec: n, box });
      });

      // 3. 엣지 렌더링
      const edgeMap = new Map();
      tab.edges.forEach((e) => {
        const src = nodeMap.get(e.from);
        const dst = nodeMap.get(e.to);
        if (!src || !dst) return;

        const d = buildEdgePath(src.box, dst.box, e);
        const isDashed = e.style === "dashed";
        const inTab = tabEdgeSet.size === 0 || tabEdgeSet.has(e.id);

        const edgeG = svgEl("g", {
          class: `lgf-edge${isDashed ? " is-dashed" : ""}${inTab ? "" : " is-inactive-branch"}`,
          "data-edge-id": e.id,
        });
        const basePath = svgEl("path", {
          d,
          class: "lgf-edge-base",
          "marker-end": `url(#lgf-${instId}-arr-muted)`,
        });
        const flowPath = svgEl("path", {
          d,
          class: "lgf-edge-flow",
          "marker-end": `url(#lgf-${instId}-arr-flow)`,
        });
        edgeG.appendChild(basePath);
        edgeG.appendChild(flowPath);
        gEdges.appendChild(edgeG);

        let labelG = null;
        if (e.label) {
          labelG = svgEl("g", {
            class: `lgf-edge-label-g${inTab ? "" : " is-inactive-branch"}`,
            "data-edge-id": e.id,
          });
          // SVG가 DOM에 붙은 뒤 getPointAtLength로 정밀 배치 (임시 중심)
          const rect = svgEl("rect", { class: "lgf-edge-label-bg", rx: 8, height: 20 });
          const txt = svgEl("text", { class: "lgf-edge-label-txt", "text-anchor": "middle" }, e.label);
          labelG.appendChild(rect);
          labelG.appendChild(txt);
          gEdgeLabels.appendChild(labelG);
        }

        edgeMap.set(e.id, {
          spec: e,
          group: edgeG,
          basePath,
          flowPath,
          labelG,
          inTab,
        });
      });

      // 4. 노드 렌더링
      tab.nodes.forEach((n) => {
        const { box } = nodeMap.get(n.id);
        const inTab = tabNodeSet.size === 0 || tabNodeSet.has(n.id);
        const x0 = box.x - box.w / 2;
        const y0 = box.y - box.h / 2;

        const ng = svgEl("g", {
          class: `lgf-node kind-${box.kind}${inTab ? "" : " is-inactive-branch"}`,
          "data-node-id": n.id,
          tabindex: "0",
          role: "button",
          "aria-label": `${n.label}${n.sub ? " — " + n.sub : ""}`,
        });

        // 활성 시 맥동하는 외곽 링
        ng.appendChild(
          svgEl("rect", {
            x: x0 - 4,
            y: y0 - 4,
            width: box.w + 8,
            height: box.h + 8,
            rx: box.rx + 3,
            class: "lgf-node-halo",
          })
        );

        ng.appendChild(
          svgEl("rect", {
            x: x0,
            y: y0,
            width: box.w,
            height: box.h,
            rx: box.rx,
            class: "lgf-node-rect",
          })
        );

        if (box.kind === "subgraph") {
          ng.appendChild(
            svgEl("rect", {
              x: x0 + 5,
              y: y0 + 5,
              width: box.w - 10,
              height: box.h - 10,
              rx: Math.max(6, box.rx - 4),
              class: "lgf-node-inner-dash",
            })
          );
        }

        const labelY = n.sub ? box.y - 4 : box.y + 4.5;
        ng.appendChild(
          svgEl(
            "text",
            {
              x: box.x,
              y: labelY,
              "text-anchor": "middle",
              class: "lgf-node-title",
            },
            n.label
          )
        );
        if (n.sub) {
          ng.appendChild(
            svgEl(
              "text",
              {
                x: box.x,
                y: box.y + 14.5,
                "text-anchor": "middle",
                class: "lgf-node-sub",
              },
              n.sub
            )
          );
        }

        // 노드 클릭 시 해당 노드가 활성화되는 첫 단계로 이동
        const jumpToNode = () => {
          const targetIdx = tab.stages.findIndex((st) => (st.nodes || []).includes(n.id));
          if (targetIdx >= 0) {
            isPlaying = false;
            updatePlayBtn();
            goToStage(targetIdx, true);
          }
        };
        ng.addEventListener("click", jumpToNode);
        ng.addEventListener("keydown", (ev) => {
          if (ev.key === "Enter" || ev.key === " ") {
            ev.preventDefault();
            jumpToNode();
          }
        });

        gNodes.appendChild(ng);
        nodeEls.set(n.id, { group: ng, box, inTab });
      });

      canvasHost.innerHTML = "";
      canvasHost.appendChild(svg);

      // DOM 부착 후 그룹 라벨 필 폭을 실제 렌더링 텍스트 길이에 맞춰 정밀 보정
      Array.from(gGroups.children).forEach((grp) => {
        if (!grp._pillRect || !grp._pillText || !grp._groupSpec) return;
        const gr = grp._groupSpec;
        let textLen = 0;
        try {
          textLen = grp._pillText.getComputedTextLength();
        } catch (_) {}
        const pw = Math.max(88, Math.ceil(textLen + 22));
        const px = pw > gr.w - 24 ? gr.x + (gr.w - pw) / 2 : gr.x + 14;
        grp._pillRect.setAttribute("x", px.toFixed(1));
        grp._pillRect.setAttribute("width", pw.toFixed(1));
        grp._pillText.setAttribute("x", (px + pw / 2).toFixed(1));
      });

      // DOM 부착 후 엣지 라벨 정확 위치 및 길이 캐시
      edgeMap.forEach((info) => {
        let len = 0;
        try {
          len = info.basePath.getTotalLength();
        } catch (_) {
          len = 100;
        }
        info.length = len;
        if (info.labelG && len > 0) {
          const t = typeof info.spec.labelPos === "number" ? info.spec.labelPos : 0.5;
          const pt = info.basePath.getPointAtLength(len * t);
          const ox = typeof info.spec.labelDx === "number" ? info.spec.labelDx : 0;
          const oy = typeof info.spec.labelDy === "number" ? info.spec.labelDy : 0;
          const lx = pt.x + ox;
          const ly = pt.y + oy;
          const rect = info.labelG.querySelector("rect");
          const txt = info.labelG.querySelector("text");
          let measured = 0;
          try {
            measured = txt.getComputedTextLength();
          } catch (_) {}
          const pw = Math.max(44, Math.ceil(measured + 16));
          rect.setAttribute("x", (lx - pw / 2).toFixed(1));
          rect.setAttribute("y", (ly - 10).toFixed(1));
          rect.setAttribute("width", pw.toFixed(1));
          txt.setAttribute("x", lx.toFixed(1));
          txt.setAttribute("y", (ly + 3.6).toFixed(1));
        }
      });

      return {
        tab,
        svg,
        nodeEls,
        edgeMap,
        groupEls,
        gRipples,
        gPackets,
      };
    }

    function spawnRipples(scene, nodeIds, color) {
      scene.gRipples.innerHTML = "";
      if (prefersReduced) return;
      nodeIds.forEach((nid) => {
        const info = scene.nodeEls.get(nid);
        if (!info) return;
        const { box } = info;
        const r = svgEl("rect", {
          x: box.x - box.w / 2,
          y: box.y - box.h / 2,
          width: box.w,
          height: box.h,
          rx: box.rx,
          class: "lgf-ripple",
          stroke: color,
        });
        scene.gRipples.appendChild(r);
      });
    }

    function applyStageVisuals(scene, idx, nodesArrived) {
      const stages = scene.tab.stages;
      if (!stages.length) return;
      const st = stages[idx];
      const activeNodes = new Set(st.nodes || []);
      const activeEdges = new Set(st.edges || []);
      const isParallel =
        st.parallel === true ||
        st.status === "parallel" ||
        activeEdges.size >= 2 ||
        activeNodes.size >= 2;
      const meta = statusMeta(st.status, isParallel);

      const visitedNodes = new Set();
      const visitedEdges = new Set();
      for (let i = 0; i < idx; i++) {
        (stages[i].nodes || []).forEach((id) => visitedNodes.add(id));
        (stages[i].edges || []).forEach((id) => visitedEdges.add(id));
      }

      // 노드 상태 반영
      scene.nodeEls.forEach((info, nid) => {
        const g = info.group;
        g.classList.remove(
          "is-active",
          "is-visited",
          "status-flow",
          "status-parallel",
          "status-loop",
          "status-pause",
          "status-done",
          "status-warn"
        );
        if (nodesArrived && activeNodes.has(nid)) {
          g.classList.add("is-active", `status-${meta.key}`);
        } else if (visitedNodes.has(nid)) {
          g.classList.add("is-visited");
        }
      });

      // 엣지 상태 반영
      scene.edgeMap.forEach((info, eid) => {
        const g = info.group;
        g.classList.remove(
          "is-active",
          "is-visited",
          "status-flow",
          "status-parallel",
          "status-loop",
          "status-pause",
          "status-done",
          "status-warn"
        );
        if (info.labelG) {
          info.labelG.classList.remove("is-active", "is-visited", `status-${meta.key}`);
        }

        if (activeEdges.has(eid)) {
          g.classList.add("is-active", `status-${meta.key}`);
          info.flowPath.setAttribute("marker-end", `url(#lgf-${instId}-arr-${meta.key})`);
          if (info.labelG) info.labelG.classList.add("is-active", `status-${meta.key}`);
        } else if (visitedEdges.has(eid)) {
          g.classList.add("is-visited");
          info.flowPath.setAttribute("marker-end", `url(#lgf-${instId}-arr-visited)`);
          if (info.labelG) info.labelG.classList.add("is-visited");
        } else {
          info.flowPath.setAttribute("marker-end", `url(#lgf-${instId}-arr-muted)`);
        }
      });

      // 그룹 강조
      const activeGroupIds = new Set(st.groups || []);
      scene.groupEls.forEach((g, gid) => {
        g.classList.toggle("is-active", activeGroupIds.has(gid));
      });

      // 하단 스텝 도트 및 캡션 갱신
      const dots = Array.from(dotsWrap.querySelectorAll(".lgf-dot"));
      dots.forEach((d, i) => {
        d.classList.toggle("is-active", i === idx);
        d.classList.toggle("is-passed", i < idx);
      });

      const parallelSuffix =
        isParallel && Math.max(activeNodes.size, activeEdges.size) >= 2
          ? ` (×${Math.max(activeNodes.size, activeEdges.size)})`
          : "";
      statusPillEl.textContent = meta.pill + parallelSuffix;
      statusPillEl.className = `lgf-status-pill status-${meta.key}`;
      stepCounterEl.textContent = `Step ${idx + 1} / ${stages.length}`;
      captionTextEl.textContent = st.caption || "";

      if (st.state) {
        stateStripEl.hidden = false;
        stateCodeEl.textContent = st.state;
      } else {
        stateStripEl.hidden = true;
      }
    }

    function renderPackets(scene, edgeIds, progress, color) {
      scene.gPackets.innerHTML = "";
      if (!edgeIds.length || prefersReduced) return;

      const eased = easeInOutCubic(Math.max(0, Math.min(1, progress)));
      const trailP = easeInOutCubic(Math.max(0, Math.min(1, progress - 0.1)));

      edgeIds.forEach((eid) => {
        const info = scene.edgeMap.get(eid);
        if (!info || !info.length) return;
        const pt = info.basePath.getPointAtLength(eased * info.length);
        const ptTrail = info.basePath.getPointAtLength(trailP * info.length);

        // 꼬리 잔상
        if (progress > 0.08 && progress < 0.96) {
          scene.gPackets.appendChild(
            svgEl("circle", {
              cx: ptTrail.x.toFixed(1),
              cy: ptTrail.y.toFixed(1),
              r: "3.3",
              fill: color,
              opacity: "0.45",
            })
          );
        }

        // 발광 헤일로
        scene.gPackets.appendChild(
          svgEl("circle", {
            cx: pt.x.toFixed(1),
            cy: pt.y.toFixed(1),
            r: "9.5",
            fill: color,
            opacity: "0.24",
          })
        );

        // 핵심 패킷 코어
        scene.gPackets.appendChild(
          svgEl("circle", {
            cx: pt.x.toFixed(1),
            cy: pt.y.toFixed(1),
            r: "5.2",
            fill: color,
            stroke: "#ffffff",
            "stroke-width": "1.6",
            filter: `url(#lgf-${instId}-glow)`,
          })
        );
      });
    }

    function goToStage(nextIdx, instantArrive) {
      if (!currentScene) return;
      const stages = currentScene.tab.stages;
      if (!stages.length) return;
      stageIdx = ((nextIdx % stages.length) + stages.length) % stages.length;

      const st = stages[stageIdx];
      const hasEdges = Array.isArray(st.edges) && st.edges.length > 0;
      const now = performance.now();

      currentScene.gPackets.innerHTML = "";
      currentScene.gRipples.innerHTML = "";

      if (instantArrive || !hasEdges || TRAVEL_MS === 0) {
        phase = "dwell";
        dwellStartTs = now;
        applyStageVisuals(currentScene, stageIdx, true);
        const isParallel =
          st.parallel === true ||
          st.status === "parallel" ||
          (st.edges || []).length >= 2 ||
          (st.nodes || []).length >= 2;
        const meta = statusMeta(st.status, isParallel);
        spawnRipples(currentScene, st.nodes || [], meta.color);
      } else {
        phase = "travel";
        stageStartTs = now;
        applyStageVisuals(currentScene, stageIdx, false);
      }
    }

    function tick(ts) {
      rafId = window.requestAnimationFrame(tick);
      if (!currentScene || !inViewport) return;
      const stages = currentScene.tab.stages;
      if (!stages.length) return;
      const st = stages[stageIdx];
      const edges = st.edges || [];
      const isParallel =
        st.parallel === true ||
        st.status === "parallel" ||
        edges.length >= 2 ||
        (st.nodes || []).length >= 2;
      const meta = statusMeta(st.status, isParallel);

      if (phase === "travel") {
        const elapsed = ts - stageStartTs;
        const p = TRAVEL_MS > 0 ? Math.min(1, elapsed / TRAVEL_MS) : 1;
        renderPackets(currentScene, edges, p, meta.color);
        if (p >= 1) {
          currentScene.gPackets.innerHTML = "";
          phase = "dwell";
          dwellStartTs = ts;
          applyStageVisuals(currentScene, stageIdx, true);
          spawnRipples(currentScene, st.nodes || [], meta.color);
        }
      } else if (phase === "dwell") {
        if (isPlaying && !hoverPaused && stages.length > 1) {
          const dwellTarget = typeof st.dwell === "number" ? st.dwell : DWELL_MS;
          if (ts - dwellStartTs >= dwellTarget) {
            goToStage(stageIdx + 1, false);
          }
        }
      }
    }

    function selectTab(idx) {
      activeTabIdx = Math.max(0, Math.min(tabs.length - 1, idx));
      tabBtns.forEach((btn, i) => {
        const active = i === activeTabIdx;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-selected", active ? "true" : "false");
      });

      const tab = tabs[activeTabIdx];
      if (tab.summary) {
        summaryBar.hidden = false;
        summaryBar.textContent = tab.summary;
      } else {
        summaryBar.hidden = true;
      }

      currentScene = buildScene(tab);

      // 스텝 도트 재구성
      dotsWrap.innerHTML = "";
      tab.stages.forEach((_, sIdx) => {
        const dot = document.createElement("button");
        dot.type = "button";
        dot.className = "lgf-dot" + (sIdx === 0 ? " is-active" : "");
        dot.setAttribute("aria-label", `${sIdx + 1}단계로 이동`);
        dot.addEventListener("click", () => {
          isPlaying = false;
          updatePlayBtn();
          goToStage(sIdx, false);
        });
        dotsWrap.appendChild(dot);
      });

      goToStage(0, false);
    }

    // 이벤트 연결
    tabBtns.forEach((btn, idx) => {
      btn.addEventListener("click", () => {
        selectTab(idx);
      });
      btn.addEventListener("keydown", (ev) => {
        if (ev.key === "ArrowRight") {
          ev.preventDefault();
          const nxt = (idx + 1) % tabBtns.length;
          tabBtns[nxt].focus();
          selectTab(nxt);
        } else if (ev.key === "ArrowLeft") {
          ev.preventDefault();
          const prv = (idx - 1 + tabBtns.length) % tabBtns.length;
          tabBtns[prv].focus();
          selectTab(prv);
        }
      });
    });

    if (prevBtn) {
      prevBtn.addEventListener("click", () => {
        isPlaying = false;
        updatePlayBtn();
        goToStage(stageIdx - 1, false);
      });
    }
    if (nextBtn) {
      nextBtn.addEventListener("click", () => {
        isPlaying = false;
        updatePlayBtn();
        goToStage(stageIdx + 1, false);
      });
    }
    if (replayBtn) {
      replayBtn.addEventListener("click", () => {
        isPlaying = !prefersReduced;
        updatePlayBtn();
        goToStage(0, false);
      });
    }
    if (playBtn) {
      playBtn.addEventListener("click", () => {
        isPlaying = !isPlaying;
        updatePlayBtn();
        if (isPlaying && phase === "dwell") {
          dwellStartTs = performance.now() - DWELL_MS * 0.6;
        }
      });
    }

    container.addEventListener("mouseenter", () => {
      hoverPaused = true;
    });
    container.addEventListener("mouseleave", () => {
      hoverPaused = false;
      if (phase === "dwell") dwellStartTs = performance.now() - DWELL_MS * 0.4;
    });

    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            inViewport = entry.isIntersecting;
            if (inViewport && phase === "dwell") {
              dwellStartTs = performance.now();
            }
          });
        },
        { threshold: 0.12 }
      );
      io.observe(container);
    }

    updatePlayBtn();
    selectTab(0);
    if (!rafId) {
      rafId = window.requestAnimationFrame(tick);
    }
  }

  function initAll(root) {
    const scope = root || document;
    const nodes = Array.from(scope.querySelectorAll(".lg-flow"));
    nodes.forEach(initOne);
  }

  window.CourseLgFlow = { initAll, initOne };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => initAll(document));
  } else {
    initAll(document);
  }
})();
