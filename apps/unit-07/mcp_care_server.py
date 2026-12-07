"""Unit 07 MCP 실습용 로컬 MCP 서버(MCPServer): 프레시마켓(FreshMarket) 고객행복센터 회수비·보냉백·센터 조회 도구 제공."""

from __future__ import annotations

import os
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("FreshMarketCareMCP", log_level=os.environ.get("MCP_LOG_LEVEL", "ERROR"))

PICKUP_FEE_TABLE: dict[tuple[str, str], int] = {
    ("P100", "thawed_food"): 6000,
    ("P100", "repack_cold"): 5000,
    ("P100", "ecobag_lost"): 12000,
    ("B200", "thawed_food"): 9000,
    ("B200", "return_shipping"): 6000,
}

# (호환 여부, 안내 문구). 등록된 조합이라도 다회용 보냉백 대여·회수를 지원하지 않으면 compatible=False입니다.
ECOBAG_NOTES: dict[tuple[str, str], tuple[bool, str]] = {
    ("P100", "v2.4"): (True, "에코백 v2.4 다회용 알루미늄 보냉백 호환 (다음 주문 시 문 앞 자동 무료 회수 지원)"),
    ("P100", "v1.0"): (False, "구약관 일회용 종이 보냉박스 전용 (다회용 알루미늄 보냉백 자동 회수 미지원)"),
    ("B200", "v2.0"): (False, "일반택배 스티로폼·종이 상자 전용 (문 앞 다회용 보냉백 대여·회수 미지원)"),
}


@mcp.tool()
def estimate_pickup_fee(product_model: str, issue_code: str) -> dict:
    """배송 등급(P100/B200)과 사유 코드(thawed_food/repack_cold/ecobag_lost/return_shipping)별 표준 회수·재포장 수수료를 조회합니다."""
    model = product_model.upper().strip()
    code = issue_code.lower().strip()
    fee = PICKUP_FEE_TABLE.get((model, code))
    if fee is None:
        return {
            "ok": False,
            "error": f"지원하지 않는 조합입니다: model={model}, issue_code={code}",
            "supported_issue_codes": ["thawed_food", "repack_cold", "ecobag_lost", "return_shipping"],
        }
    return {
        "ok": True,
        "product_model": model,
        "issue_code": code,
        "estimated_fee_krw": fee,
        "currency": "KRW",
    }


@mcp.tool()
def check_ecobag_compatibility(product_model: str, bag_version: str) -> dict:
    """배송 등급(P100/B200)과 다회용 보냉백 규격 버전(v2.4/v2.0/v1.0)의 호환 및 자동 회수 지원 여부를 반환합니다."""
    model = product_model.upper().strip()
    ver = bag_version.lower().strip()
    entry = ECOBAG_NOTES.get((model, ver))
    if entry is None:
        return {
            "compatible": False,
            "product_model": model,
            "bag_version": ver,
            "detail": "등록되지 않은 보냉백 규격 버전입니다.",
        }
    compatible, note = entry
    return {
        "compatible": compatible,
        "product_model": model,
        "bag_version": ver,
        "detail": note,
    }


@mcp.tool()
def get_customer_center_hours(region: str = "서울") -> dict:
    """권역별 풀필먼트 고객행복센터 운영 시간과 대표 상담 번호(1588-0100)를 안내합니다."""
    centers = {
        "서울": "서울 성수·강남 풀필먼트 센터 | 평일 09:00~18:00 (토요일 새벽배송 긴급상담 07:00~13:00)",
        "부산": "부산 센텀 콜드체인 센터 | 평일 09:00~18:00 (주말 휴무)",
        "대전": "대전 둔산 허브 센터 | 평일 09:00~18:00 (주말 휴무)",
    }
    info = centers.get(region.strip(), "전국 새벽·일반택배 접수 가능 | 대표번호 1588-0100 (평일 09:00~18:00)")
    return {"region": region.strip(), "schedule": info, "hotline": "1588-0100"}


GUIDE_RESOURCES: dict[tuple[str, str], dict] = {
    ("P100", "v2.0"): {
        "product_model": "P100",
        "version": "v2.0",
        "return_window_days": 14,
        "opened_box_return": "외포장 박스만 개봉한 미사용 일반 상품은 수령 14일 이내 반품 가능 (1쪽)",
        "cold_chain_policy": "수령 알림 후 6시간 이상 상온 방치 해동 시 무상 반품 제외 · P100 회수·폐기 특례가 6,000원 전환 (3쪽)",
    },
    ("P100", "v1.0"): {
        "product_model": "P100",
        "version": "v1.0",
        "return_window_days": 7,
        "opened_box_return": "구약관상 밀봉 포장 개봉 시 초기 불량 확인서 없이는 단순 변심 반품 불가 (1쪽)",
        "cold_chain_policy": "6시간 이상 상온 방치 해동·밀봉 개봉 시 무상 반품 제외 (3쪽)",
    },
    ("B200", "v2.0"): {
        "product_model": "B200",
        "version": "v2.0",
        "return_window_days": 14,
        "opened_box_return": "미개봉 상태에 한해 수령 14일 이내 반품 가능하나 왕복 택배비 6,000원 부과 (1쪽)",
        "cold_chain_policy": "다회용 보냉백 미지원 · 상온 방치 해동 시 일반 회수·폐기비 9,000원 적용 (1쪽)",
    },
}


def _serialize_guide_resource(uri_prefix: str, product_model: str, version: str) -> str:
    import json

    model = product_model.upper().strip()
    ver = version.lower().strip()
    entry = GUIDE_RESOURCES.get((model, ver))
    if entry is None:
        return json.dumps(
            {
                "ok": False,
                "uri": f"{uri_prefix}/{model}/{ver}",
                "error": f"등록되지 않은 이용가이드 리소스입니다: {model} {ver}",
            },
            ensure_ascii=False,
        )
    return json.dumps(
        {"ok": True, "uri": f"{uri_prefix}/{model}/{ver}", **entry},
        ensure_ascii=False,
    )


@mcp.resource("care://guides/{product_model}/{version}")
def get_guide_policy_resource(product_model: str, version: str) -> str:
    """등급과 판본별 공식 반품·콜드체인 신선도 보장 규정 요약 리소스를 JSON 문자열로 반환합니다."""
    return _serialize_guide_resource("care://guides", product_model, version)


@mcp.resource("care://manuals/{product_model}/{version}")
def get_manual_policy_resource(product_model: str, version: str) -> str:
    """호환용 리소스 별칭: 등급과 판본별 공식 반품·콜드체인 규정 요약 리소스를 반환합니다."""
    return _serialize_guide_resource("care://manuals", product_model, version)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="FreshMarketCare MCPServer")
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="MCP 전송 프로토콜 (기본값: stdio)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="streamable-http 실행 시 바인딩 포트 (기본값: 8000)",
    )
    cli_args = parser.parse_args()
    if cli_args.transport == "stdio":
        mcp.run()
    else:
        mcp.run(transport="streamable-http", port=cli_args.port)
