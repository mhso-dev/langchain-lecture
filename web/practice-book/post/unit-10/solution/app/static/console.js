// Unit 09 별책 미션 · 브라우저 콘솔 (해설용 완성본)
// 서버(schedule_api.py)의 계약을 그대로 부릅니다: X-User-Id 헤더 · POST /api/reviews · SSE 스트림 · /resume
const USERS = [
  ["u_sched_taeyang", "설태양 · 편성 담당(scheduler)"],
  ["u_mgr_bora", "남보라 · 편성 책임자(manager)"],
  ["u_yuna", "표유나 · 청춘뉴스팀 팀장(lead)"],
];
const $ = (id) => document.getElementById(id);
let threadId = null;

function headers() {
  return { "Content-Type": "application/json", "X-User-Id": $("user").value };
}

// 오류 응답({"detail": {"code", "message"}})을 화면에 그대로 보여 줍니다. 상태 코드를 숨기지 않습니다.
async function api(path, options = {}) {
  let res;
  try {
    res = await fetch(path, { ...options, headers: headers() });
  } catch (err) {
    throw new Error("서버에 연결할 수 없습니다 · 승인 대기는 서버가 다시 켜지면 그대로 남아 있습니다");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const detail = body.detail || {};
    const message = Array.isArray(detail) ? "요청 형식이 계약과 다릅니다" : detail.message || res.statusText;
    throw new Error(`${res.status} ${detail.code || ""} · ${message}`);
  }
  return res;
}

// S11. SSE 읽기 — fetch 응답 본문을 조각(chunk)으로 받아 "data: {...}\n\n" 프레임 단위로 잘라 onEvent에 넘깁니다.
// 조각은 프레임 중간에서 끊겨 올 수 있으므로, 빈 줄(\n\n)이 나올 때까지 buffer에 모아야 합니다.
async function readSse(response, onEvent) {
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let cut;
    while ((cut = buffer.indexOf("\n\n")) >= 0) {
      const frame = buffer.slice(0, cut);
      buffer = buffer.slice(cut + 2);
      if (frame.startsWith("data: ")) onEvent(JSON.parse(frame.slice(6)));
    }
  }
}

function log(line) {
  $("log").textContent += ($("log").textContent ? "\n" : "") + line;
}

// S11. 프레임 하나를 화면에 반영합니다.
function onEvent(evt) {
  if (evt.type === "step") log(`· ${evt.detail}`);
  if (evt.type === "tool_call") log(`→ 도구 호출 ${evt.tool} ${JSON.stringify(evt.args)}`);
  if (evt.type === "tool_result") log(`← ${evt.tool}: ${summarize(evt.result)}`);
  if (evt.type === "token") $("answer").textContent += evt.text;
  if (evt.type === "interrupt") { log("⏸ 승인 대기 — 편성표는 아직 바뀌지 않았습니다"); renderCard(evt.pending); }
  if (evt.type === "error") { log(`✗ ${evt.code} · ${evt.message}`); $("error").textContent = `${evt.code} · ${evt.message}`; }
  if (evt.type === "done") {
    log(evt.status === "interrupted" ? "■ 스트림 종료(승인 대기)" : evt.status === "failed" ? "■ 스트림 종료(실패)" : "■ 스트림 종료(완료)");
    showUsage(evt.usage);
  }
}

// 서버가 실어 보낸 실제 사용량(이 요청 하나가 쓴 토큰과 모델 응답 대기 시간)을 그대로 보여 줍니다. 금액은 계산하지 않습니다.
function showUsage(usage) {
  if (!usage) return;
  $("usage").textContent = `실제 사용량 · ${usage.model} · 모델 호출 ${usage.model_calls}회 · 입력 ${usage.input_tokens.toLocaleString()} / 출력 ${usage.output_tokens.toLocaleString()} 토큰 · 응답 대기 ${(usage.latency_ms / 1000).toFixed(1)}초`;
}

function summarize(result) {
  if (result.verdict) return `${result.verdict} ${JSON.stringify(result.reasons)}`;
  if (result.applied !== undefined) return result.applied ? `반영됨 (${result.decided_by})` : `반영 안 함 (${result.reason})`;
  if (result.rejected !== undefined) return result.rejected ? "반려 기록" : `기록 안 함 (${result.reason})`;
  if (result.text) return result.text.slice(0, 80);   // 사람이 반려하면 JSON이 아니라 글이 옵니다
  return JSON.stringify(result).slice(0, 80);
}

// S11. 승인 카드 — 서버가 준 대기 정보로만 그립니다. 버튼은 /resume을 부르고, 결과는 서버 응답으로 다시 그립니다.
function renderCard(pending) {
  const card = $("card");
  if (!pending) { card.hidden = true; return; }
  card.hidden = false;
  card.innerHTML = `<strong>편성 책임자 승인 대기</strong>
    <div>실행을 멈춘 도구: <code>${pending.action}</code> · 요청 <code>${pending.args.cr_id}</code></div>
    <div class="row"><button class="primary" id="approve">승인</button>
    <input id="reason" placeholder="반려 사유" size="24" /><button class="danger" id="reject">반려</button></div>`;
  $("approve").onclick = () => decide({ type: "approve" });
  $("reject").onclick = () => decide({ type: "reject", message: $("reason").value || "사유 없음" });
}

async function decide(decision) {
  $("error").textContent = "";
  try {
    const res = await api(`/api/reviews/${threadId}/resume`, { method: "POST", body: JSON.stringify(decision) });
    const body = await res.json();
    log(`✔ 결정 ${body.decision} → 요청 상태 ${body.change_request.status}`);
    $("answer").textContent = body.answer;
    showUsage(body.usage);
    renderCard(null);
  } catch (err) {
    $("error").textContent = err.message;   // 403 · 409는 카드를 닫지 않고 이유만 보여 줍니다
  }
  await refresh();
}

async function startReview(crId) {
  $("log").textContent = ""; $("answer").textContent = ""; $("usage").textContent = ""; $("error").textContent = ""; renderCard(null);
  try {
    const created = await (await api("/api/reviews", { method: "POST", body: JSON.stringify({ cr_id: crId }) })).json();
    threadId = created.thread_id;
    $("thread").textContent = threadId;
    const res = await api(`/api/reviews/${threadId}/stream`, { method: "POST" });
    await readSse(res, onEvent);
  } catch (err) {
    $("error").textContent = err.message;
  }
  await refresh();
}

// 새로 고침해도 승인 대기는 사라지지 않습니다. 서버에 상태를 물어 카드를 다시 그립니다.
async function restore() {
  if (!threadId) return;
  try {
    const state = await (await api(`/api/reviews/${threadId}`)).json();
    renderCard(state.pending);
  } catch (err) {
    renderCard(null);
    $("error").textContent = err.message;
  }
}

async function refresh() {
  try {
    const me = await (await api("/api/me")).json();
    $("whoami").textContent = `${me.name} · 승인 권한 ${me.can_approve ? "있음" : "없음"}`;
    const requests = await (await api("/api/change-requests")).json();
    $("requests").innerHTML = requests.map((r) => `<tr><td>${r.cr_id}</td><td>${r.kind}</td><td>${r.reason}</td>
      <td><span class="tag ${r.status}">${r.status}</span></td>
      <td><button data-cr="${r.cr_id}" ${r.status === "pending" ? "" : "disabled"}>심사</button></td></tr>`).join("");
    document.querySelectorAll("button[data-cr]").forEach((b) => (b.onclick = () => startReview(b.dataset.cr)));
    const slots = await (await api(`/api/schedule?date=${$("date").value}`)).json();
    $("schedule").innerHTML = slots.map((s) => `<tr class="${s.status}"><td>${s.slot_id}</td><td>${s.start}~${s.end}</td>
      <td>${s.channel}</td><td>${s.program}</td><td>${s.status}</td></tr>`).join("");
  } catch (err) {
    $("error").textContent = err.message;
  }
}

$("user").innerHTML = USERS.map(([id, label]) => `<option value="${id}">${label}</option>`).join("");
$("user").onchange = async () => { $("error").textContent = ""; await refresh(); await restore(); };
$("date").onchange = refresh;
const fromUrl = new URLSearchParams(location.search).get("thread");
if (fromUrl) { threadId = fromUrl; $("thread").textContent = threadId; }
fetch("/health").then((r) => r.json()).then((h) => { $("model").textContent = h.model; }).catch(() => { $("model").textContent = "(서버 응답 없음)"; });
refresh().then(restore);
