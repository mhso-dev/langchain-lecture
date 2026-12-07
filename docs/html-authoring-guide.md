# 웹 교재(`.html`) 및 노트북(`.ipynb`) 작성 표준 가이드 (모든 워커 필독)

모든 워커는 이 문서의 HTML 보일러플레이트, CSS 하이라이트 클래스, 이미지 경로, 노트북 규칙을 정확히 준수해야 합니다.
**절대 공유 파일(`web/assets/css/style.css`, `web/assets/js/app.js`, `pyproject.toml`, `.env`)을 수정하거나 `uv add` / `git commit`을 실행하지 마세요.**

## 1. 단원별 HTML 보일러플레이트 (`web/pre-mid/unit-XX/*.html`)

`web/pre-mid/unit-XX/` 안의 모든 HTML 파일은 `style.css`와 `app.js`를 `../../assets/...` 상대 경로로 불러오며, `<body data-page="/pre-mid/unit-XX/파일명.html">` 속성을 반드시 정확하게 지정해야 사이드바 현재 위치 표시와 이전/다음 레슨 버튼이 자동 동작합니다!

```html
<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>레슨 제목 — 한경 × 토스뱅크 LLM 과정</title>
  <link rel="stylesheet" href="../../assets/css/style.css" />
</head>
<body data-page="/pre-mid/unit-XX/파일명.html">
  <div class="reading-progress" id="reading-progress"></div>
  <header class="topbar" id="course-topbar"></header>

  <div class="layout">
    <aside class="sidebar" id="course-sidebar"></aside>

    <main class="content-wrap">
      <div class="lesson-meta">
        <span class="badge badge-unit">Unit XX · 일차</span>
        <span class="badge badge-time">시수</span>
        <span class="badge badge-nb">notebooks/unit-XX/파일명.ipynb</span>
      </div>

      <h1>레슨 제목</h1>
      <p class="lesson-lead">초보자 눈높이의 친절한 요약 도입문 (<mark class="hl-yellow">핵심 개념</mark> 하이라이트 포함)</p>

      <!-- 1. 도입부 개념 먼저 잡기 (필수!) -->
      <div class="callout callout-primer">
        <div class="callout-title">💡 개념 먼저 잡기 — (이 기술이 무엇이고 왜 필요한가요?)</div>
        <p>비유와 쉬운 설명...</p>
      </div>

      <!-- 시각 다이어그램 삽입 시 -->
      <figure class="diagram-card">
        <img src="../../assets/images/파일명.svg" alt="설명" />
        <figcaption class="diagram-caption">그림 설명</figcaption>
      </figure>

      <!-- 본문 설명 + 형광펜 하이라이트 적극 사용 -->
      <h2>1. 섹션 제목</h2>
      <p>
        <mark class="hl-yellow">중요 개념 정의</mark>,
        <span class="hl-blue">핵심 API/파라미터</span>,
        <span class="hl-green">실무 판단 기준</span>,
        <span class="hl-red">초보자 주의사항</span>을 적재적소에 배치합니다.
      </p>

      <!-- 코드 블록 + 핵심 줄 인라인 하이라이트(.code-hl: 앞 들여쓰기 공백은 태그 바깥에 유지!) -->
      <div class="code-block-header"><span>Python</span></div>
      <pre><code>from openai import OpenAI
client = OpenAI()

def greet() -&gt; str:
    <span class="code-hl">response = client.responses.create(model="gpt-4o-mini", input="안녕하세요!")</span>
    return response.output_text</code></pre>

      <!-- 입력 ↔ 출력 대조 카드 (필수!) -->
      <div class="io-grid">
        <div class="io-panel">
          <div class="io-panel-header input">📥 입력 (Input / 설정 조건)</div>
          <div class="io-panel-body">...</div>
        </div>
        <div class="io-panel">
          <div class="io-panel-header output">📤 출력 (Output / 달라진 결과)</div>
          <div class="io-panel-body">...</div>
        </div>
      </div>

      <!-- 초보자 단골 실수 -->
      <div class="callout callout-pitfall">
        <div class="callout-title">⚠️ 초보자 단골 실수</div>
        <p>...</p>
      </div>

      <!-- 노트북 직접 바꿔보기 미션 -->
      <div class="callout callout-lab">
        <div class="callout-title">🧪 주피터 노트북 실습 미션</div>
        <p><code>notebooks/unit-XX/...ipynb</code>를 열고 다음 값을 직접 바꿔 실행해 보세요...</p>
      </div>

      <footer class="lesson-footer" id="lesson-footer"></footer>
    </main>
  </div>

  <script src="../../assets/js/app.js"></script>
</body>
</html>
```

## 2. 다이어그램 이미지 파일명 약속 (`web/assets/images/`)
Codex 다이어그램 워커가 아래 정확한 파일명으로 생성하며, 단원 워커들은 `../../assets/images/<파일명>`으로 참조합니다.
- `unit01-mutable-ref-vs-copy.svg`
- `unit01-git-worktree-flow.svg`
- `unit02-llm-next-token-attention.svg`
- `unit02-streamlit-rerun-loop.svg`
- `unit03-rag-architecture.svg`
- `unit03-chunking-reranking.svg`
- `unit04-five-workflow-patterns.svg`
- `unit05-langgraph-crag-state.svg`
- `unit06-langsmith-llmops-cycle.svg`

## 3. 실습 노트북(`.ipynb`) 작성 및 실행 검증 규칙
1. 모든 노트북 첫 코드 셀에서 `from langchain_lecture import load_course_env, get_data_dir; ROOT = load_course_env()`를 사용해 어디서 실행하든 `.env`와 `data/`를 안전하게 찾도록 합니다.
2. 모델은 비용 효율적이고 빠른 `gpt-4o-mini` 및 `text-embedding-3-small`을 기본으로 사용합니다.
3. 강사용 기반 완성 교재이므로 중간 구현 코드를 `# TODO` 빈칸으로 비워두지 말고 **완전하게 동작하는 코드 + 친절한 주석 + 마크다운 개념 설명**을 넣되, 노트북 맨 마지막 섹션에 **`## 🧪 직접 값을 바꿔 실험해 보기`** 셀을 두어 학생이 파라미터를 수정해 실행할 수 있게 합니다.
4. 작성 후 반드시 `/Users/mhso/working/lecture/langchain-lecture/.venv/bin/jupyter nbconvert --to notebook --execute --inplace <노트북경로>`로 **실제 실행 결과(outputs)를 셀 안에 저장**하고 에러가 0건인지 확인합니다!
5. Chroma 영속 폴더를 만들 때는 다른 단원 워커와 충돌하지 않도록 각 노트북 전용 하위 폴더(예: `ROOT / "data" / "chroma_u03_03"`, `ROOT / "data" / "chroma_u05_04"`)를 사용합니다.

## 4. 설치된 패키지 기준 검증된 Import 치트시트 (Python 3.12 · LangChain 1.5 / OpenAI 3.x)
- **공통 환경/데이터**: `from langchain_lecture import load_course_env, get_data_dir` / `from langchain_lecture.rag_baseline import load_manual_pages, split_manual_pages, get_manual_vectorstore, format_docs_with_citations`
- **OpenAI SDK (`Responses API`)**:
  - `from openai import OpenAI, AsyncOpenAI`
  - `resp = client.responses.create(model="gpt-4o-mini", instructions="...", input="...")` → `resp.output_text`, `resp.usage`
  - 구조화 출력: `parsed = client.responses.parse(model="gpt-4o-mini", instructions="...", input="...", text_format=MyPydanticModel)` → `parsed.output_parsed`
- **LangChain / RAG**:
  - `from langchain_openai import ChatOpenAI, OpenAIEmbeddings`
  - `from langchain_core.prompts import ChatPromptTemplate`
  - `from langchain_core.output_parsers import StrOutputParser`
  - **PDF 로딩**: `from pypdf import PdfReader` (또는 공통 `from langchain_lecture.rag_baseline import load_manual_pages` — 일몰된 `langchain-community` 사용 금지)
  - `from langchain_text_splitters import RecursiveCharacterTextSplitter`
  - **벡터 스토어 / 리랭킹**: `from langchain_chroma import Chroma`, `import faiss` (`NativeFAISSStore`), `from flashrank import Ranker, RerankRequest` (`langchain-community` / `langchain_classic` 사용 금지)
- **MCP 서버·어댑터 (`mcp 2.3+` / `langchain[mcp] 1.5+`)**:
  - `from mcp.server.mcpserver import MCPServer`
  - `from langchain.mcp import MCPAdapter` (종료된 `mcp.server.fastmcp` 및 `langchain-mcp-adapters` 사용 금지)
- **LangGraph**:
  - `from langgraph.graph import StateGraph, START, END`
  - `from langgraph.graph.message import add_messages`
  - `from langgraph.checkpoint.memory import InMemorySaver` (또는 `MemorySaver`)
- **LangSmith**:
  - `from langsmith import Client, traceable, evaluate`

## 5. 세분화 개정(v2 · 86강) 분량 및 설명 깊이 필수 기준 (모든 집필 워커 필독)
사용자 피드백에 따라 **각 레슨을 세분화하고 교재 분량과 친절한 설명 밀도를 대폭 확충**합니다.
1. **웹 교재(`.html`) 최소 분량 및 구성**:
   - 단순 요약 노트가 아니라 **혼자 읽고도 완전히 이해되는 정식 단행본 교재 수준**으로 서술하세요 (레슨당 최소 180~280줄 이상의 충실한 HTML 본문!).
   - 모든 레슨은 반드시 다음 흐름을 포함해야 합니다:
     ① **💡 개념 먼저 잡기 (`.callout-primer`)**: 왜 이 개념이 등장했는지, 일상 비유와 핵심 정의 설명
     ② **단계별 본문 섹션 (최소 3~4개 `<h2>` 섹션)**: 개념 원리 → 가장 작은 코드 예제 → 실무/응용 예제 → 비교 정리 표(`<table>`)
     ③ **시각적 하이라이트 4색 전부 사용**: `<mark class="hl-yellow">`, `.hl-blue`, `.hl-green`, `.hl-red` + 코드 내 `.code-hl` 강조
     ④ **📥 입력 ↔ 📤 출력 비교 카드 (`.io-grid`)**: 레슨당 최소 1~2개 이상 배치하여 코드 실행 결과를 웹 교재만 읽어도 선명히 이해할 수 있게 구성
     ⑤ **⚠️ 초보자 단골 실수 (`.callout-pitfall`)** + **🧪 주피터 노트북 실습 미션 (`.callout-lab`)**
2. **실습 노트북(`.ipynb`) 분량 및 품질**:
   - 레슨당 최소 **6~10개 이상의 코드 셀 + 풍부한 마크다운 해설 셀**로 구성하여 단계별로 쪼개서 실행·관찰하게 하세요.
   - 첫 코드 셀: `from langchain_lecture import load_course_env, get_data_dir; ROOT = load_course_env()`
   - 마지막 섹션: `## 🧪 직접 값을 바꿔 실험해 보기` (학생이 직접 조건을 바꿔 실행할 수 있는 완성 셀 포함)
   - 모든 노트북은 작성 후 `/Users/mhso/working/lecture/langchain-lecture/.venv/bin/jupyter nbconvert --to notebook --execute --inplace <경로>`로 **에러 0건, 전체 셀 실행 완료 출력 저장** 필수!
3. **추가 SVG 다이어그램 3종 (`web/assets/images/`)**:
   - 기존 9종 외에 다음 3종이 추가됩니다 (총 12종):
     - `unit01-python-data-structures.svg` (Python 4대 자료구조 `list`, `tuple`, `dict`, `set` 특징·가변성·용도 비교도)
     - `unit02-streamlit-widgets-layout.svg` (Streamlit 기초 화면 해부도: `sidebar`, `title/markdown`, `columns`, `tabs`, 입력 위젯 → Python 변수 바인딩)
     - `unit06-trace-tree-and-evaluators.svg` (LangSmith Root/Child Run 트리 구조 및 코드 평가자 + LLM-as-Judge 이중 채점 구조도)


## 6. 노트북 실행 결과 첨부(`.nb-output`) · 출력 해설(`.output-note`) · Streamlit 실제 캡처(`.screenshot-card`) 표준
1. **모든 실행형 Python 코드 블록 아래에 실제 노트북 실행 결과를 첨부**:
   - 단순 터미널 명령(`Bash`)이나 순수 함수 선언 조각만 있는 경우가 아니라면, `<pre><code>...</code></pre>` 바로 아래에 대응 `.ipynb` 노트북에 실제로 저장된 실행 결과(또는 동일 코드의 실제 Python 실행 결과)를 `.nb-output` 블록으로 첨부합니다.
   - 출력 결과에서 숫자 변화, 객체 ID/타입, 토큰 수, 검색 거리/순위, 에러 메시지, 평가 지표, 상태 전이 등 학습자가 눈여겨봐야 할 포인트가 있으면 바로 아래 `.output-note`로 친절하게 해설합니다.

```html
<div class="code-block-header"><span>Python · 대화 목록 슬라이싱</span></div>
<pre><code>messages = ["안녕하세요!", "반품 기한이 궁금해요.", "미개봉 7일입니다.", "개봉 후에는요?"]
recent_2 = messages[-2:]
print("전체 대화 수:", len(messages))
print("최근 2턴:", recent_2)</code></pre>
<div class="nb-output">
  <div class="nb-output-header"><span>▶ 노트북 실행 결과 (stdout)</span></div>
  <pre class="nb-output-pre"><code>전체 대화 수: 4
최근 2턴: ['미개봉 7일입니다.', '개봉 후에는요?']</code></pre>
</div>
<div class="output-note">
  <strong>🔍 출력 결과 읽기:</strong> <code>messages[-2:]</code>는 원본 4개 대화를 훼손하지 않고 뒤에서 2개 원소만 새 리스트로 잘라 반환합니다. 멀티턴 챗봇에서 오래된 인사를 빼고 최근 문맥만 LLM에 보낼 때 이 패턴을 그대로 사용해요.
</div>
```

2. **Streamlit 레슨 실제 화면 캡처 프레임(`.screenshot-card`)**:
   - Streamlit 레슨(`unit-02/10~13`, `unit-03/16`, `unit-04/11`, `unit-05/13`)에서는 실제 구동 중인 앱의 브라우저 캡처 이미지를 `../../assets/images/screenshots/<파일명>.png`로 삽입하고 화면 구성 요소와 관찰 포인트를 설명합니다.

```html
<figure class="screenshot-card">
  <div class="screenshot-bar">
    <span class="screenshot-dot red"></span>
    <span class="screenshot-dot yellow"></span>
    <span class="screenshot-dot green"></span>
    <span class="screenshot-url">localhost:8501 · apps/unit-02/01_streamlit_text_and_data.py</span>
  </div>
  <img src="../../assets/images/screenshots/u02-10-dashboard-top.png" alt="실제 Streamlit 실행 화면 설명" loading="lazy" />
  <figcaption class="diagram-caption">화면 설명 및 눈여겨볼 UI 요소 안내</figcaption>
</figure>
```
