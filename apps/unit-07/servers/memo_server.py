"""Unit 07·08 다중 MCP 연결 및 도구 노출 제어 실습용 메모 FastMCP 서버."""

from fastmcp import FastMCP

# 1. 메모 관리용 MCP 서버를 만들어요 (읽기 2종 + 쓰기 1종)
mcp = FastMCP("memo")

MEMOS: list[str] = [
    "토요일 오후 2시 독서 모임 장소 확인",
    "신규 회원 환영 안내문 발송",
]


@mcp.tool
def list_memos() -> str:
    """저장된 전체 메모 목록을 번호와 함께 보여 줍니다."""
    if not MEMOS:
        return "저장된 메모가 없습니다."
    return "\n".join(f"{idx}. {text}" for idx, text in enumerate(MEMOS, start=1))


@mcp.tool
def search_memos(keyword: str) -> str:
    """키워드가 포함된 메모만 골라서 보여 줍니다."""
    matched = [text for text in MEMOS if keyword.strip() in text]
    return "\n".join(matched) if matched else f"'{keyword}' 관련 메모가 없습니다."


@mcp.tool
def add_memo(text: str) -> str:
    """새 메모 한 줄을 목록에 추가합니다."""
    MEMOS.append(text.strip())
    return f"{len(MEMOS)}번 메모로 저장했습니다: {text.strip()}"


if __name__ == "__main__":
    mcp.run(show_banner=False)
