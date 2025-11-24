"""
天氣查詢工具 - 使用 OpenWeatherMap API
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv()

import requests
from langchain_core.tools import tool
from typing import Optional

# API 設定
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
OPENWEATHER_URL = "https://api.openweathermap.org/data/3.0/onecall"

# 城市座標（緯度, 經度）
CITY_COORDS = {
    "東京": (35.6762, 139.6503),
    "上海": (31.2304, 121.4737),
    "新加坡": (1.3521, 103.8198),
    "香港": (22.3193, 114.1694),
    "首爾": (37.5665, 126.9780),
    "台北": (25.0330, 121.5654),
    "北京": (39.9042, 116.4074),
    "大阪": (34.6937, 135.5023)
}

# Mock 天氣資料
MOCK_WEATHER = {
    "東京": {"temp": 15, "humidity": 60, "description": "晴朗", "wind": 3.5},
    "上海": {"temp": 18, "humidity": 70, "description": "多雲", "wind": 4.2},
    "新加坡": {"temp": 30, "humidity": 85, "description": "局部雷陣雨", "wind": 2.8},
    "香港": {"temp": 22, "humidity": 75, "description": "晴時多雲", "wind": 5.1},
    "首爾": {"temp": 8, "humidity": 55, "description": "晴朗", "wind": 4.0},
    "台北": {"temp": 20, "humidity": 80, "description": "陰天", "wind": 3.2}
}


def get_weather_from_api(city: str) -> Optional[dict]:
    """從 API 獲取天氣（暫時停用，使用 Mock 資料）"""
    # TODO: 之後可接入真實 API
    return None


def get_mock_weather(city: str) -> Optional[dict]:
    """獲取 Mock 天氣資料"""
    return MOCK_WEATHER.get(city)


@tool
def get_weather(city: str) -> str:
    """
    查詢城市的當前天氣狀況。

    Args:
        city: 城市名稱（如：東京、上海、新加坡）

    Returns:
        天氣資訊
    """
    # 嘗試使用真實 API
    weather = get_weather_from_api(city)

    # 如果 API 失敗，使用 Mock 資料
    if not weather:
        weather = get_mock_weather(city)
        if not weather:
            available = "、".join(MOCK_WEATHER.keys())
            return f"無法獲取 {city} 的天氣資訊。目前支援：{available}"

    # 格式化輸出
    result = [
        f"## {city} 當前天氣",
        "",
        f"- 天氣狀況：{weather['description']}",
        f"- 溫度：{weather['temp']}°C",
        f"- 濕度：{weather['humidity']}%",
        f"- 風速：{weather['wind']} m/s"
    ]

    if "feels_like" in weather:
        result.insert(4, f"- 體感溫度：{weather['feels_like']}°C")

    return "\n".join(result)


# 測試用
if __name__ == "__main__":
    test_cities = ["東京", "上海", "新加坡"]

    for city in test_cities:
        print(f"\n{'='*40}")
        print(get_weather.invoke(city))
