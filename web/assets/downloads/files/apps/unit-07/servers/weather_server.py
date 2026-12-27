"""Unit 07·08 MCP 입문 실습용 초경량 날씨 FastMCP 서버."""

from fastmcp import FastMCP

# 1. MCP 서버 인스턴스를 만들어요
mcp = FastMCP("weather")

WEATHER_DATA = {
    "서울": "맑음, 기온 18°C, 습도 45%",
    "부산": "구름 조금, 기온 21°C, 습도 60%",
    "제주": "흐림, 기온 20°C, 습도 70%",
}


@mcp.tool
def get_weather(city: str) -> str:
    """도시 이름(서울, 부산, 제주)을 받아 현재 날씨를 한 줄로 알려줍니다."""
    return WEATHER_DATA.get(city.strip(), f"{city}: 등록된 날씨 정보가 없습니다.")


if __name__ == "__main__":
    mcp.run(show_banner=False)
