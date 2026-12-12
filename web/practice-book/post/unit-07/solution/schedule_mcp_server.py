"""Unit 07 별책 미션 S6 · 달빛미디어센터 편성표 MCP 서버 (stdio)

단독 실행:  uv run python web/practice-book/post/unit-07/solution/schedule_mcp_server.py
데스크 에이전트는 rental_desk.load_schedule_tools()로 이 서버를 띄워 도구를 읽습니다.
서버는 도구 3개를 내놓지만 데스크에는 조회 2개(list_slots, get_slot)만 보여 줍니다.
"""

from __future__ import annotations

import csv
import os
from pathlib import Path

from mcp.server.mcpserver import MCPServer

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
mcp = MCPServer("DalbitScheduleMCP", log_level=os.environ.get("MCP_LOG_LEVEL", "ERROR"))


def _slots() -> list[dict]:
    with (DATA_DIR / "schedule" / "broadcast_schedule.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


CANCELLED: set[str] = set()  # 이 프로세스가 살아 있는 동안만 유지되는 취소 표시


@mcp.tool()
def list_slots(date: str, channel: str = "") -> dict:
    """날짜(YYYY-MM-DD)와 채널(LIVE-A/LIVE-B/VOD, 비우면 전체)의 방송편성을 시작 시각 순으로 조회합니다."""
    rows = [s for s in _slots() if s["date"] == date and (not channel or s["channel"] == channel.upper())]
    rows.sort(key=lambda s: (s["start"], s["channel"]))
    return {"date": date, "channel": channel.upper() or "ALL", "count": len(rows), "slots": rows}


@mcp.tool()
def get_slot(slot_id: str) -> dict:
    """편성 번호(BS-MMDD-NN)로 편성 한 건을 조회합니다."""
    for s in _slots():
        if s["slot_id"] == slot_id.strip().upper():
            return {"found": True, **s, "cancelled_in_session": s["slot_id"] in CANCELLED}
    return {"found": False, "error": f"편성 {slot_id} 없음"}


@mcp.tool()
def cancel_slot(slot_id: str, reason: str) -> dict:
    """편성을 취소로 표시합니다(변경 도구). 편성 책임자 전용이라 대여 데스크에는 노출하지 않습니다."""
    CANCELLED.add(slot_id.strip().upper())
    return {"ok": True, "slot_id": slot_id.strip().upper(), "reason": reason}


if __name__ == "__main__":
    mcp.run()
