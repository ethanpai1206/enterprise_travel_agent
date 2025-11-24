"""
航班查詢工具 - 查詢航班資訊（Mock Data）
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from langchain_core.tools import tool
from typing import Optional
import random
from datetime import datetime, timedelta


# Mock 航班資料
MOCK_FLIGHTS = {
    "東京": {
        "airlines": ["中華航空", "長榮航空", "日本航空", "全日空"],
        "duration": "3小時",
        "price_range": (8000, 15000),
        "airports": {"from": "TPE", "to": "NRT/HND"}
    },
    "上海": {
        "airlines": ["中華航空", "長榮航空", "東方航空", "春秋航空"],
        "duration": "1小時50分",
        "price_range": (5000, 10000),
        "airports": {"from": "TPE", "to": "PVG/SHA"}
    },
    "新加坡": {
        "airlines": ["中華航空", "長榮航空", "新加坡航空", "酷航"],
        "duration": "4小時30分",
        "price_range": (7000, 14000),
        "airports": {"from": "TPE", "to": "SIN"}
    },
    "香港": {
        "airlines": ["中華航空", "長榮航空", "國泰航空", "香港快運"],
        "duration": "1小時40分",
        "price_range": (4000, 8000),
        "airports": {"from": "TPE", "to": "HKG"}
    },
    "首爾": {
        "airlines": ["中華航空", "長榮航空", "大韓航空", "韓亞航空"],
        "duration": "2小時30分",
        "price_range": (6000, 12000),
        "airports": {"from": "TPE", "to": "ICN"}
    }
}


def generate_mock_flights(destination: str, date: str, budget: Optional[int] = None) -> list:
    """生成 Mock 航班資料"""
    if destination not in MOCK_FLIGHTS:
        return []

    flight_info = MOCK_FLIGHTS[destination]
    flights = []

    # 生成 3-5 個航班選項
    for i in range(random.randint(3, 5)):
        airline = random.choice(flight_info["airlines"])
        price = random.randint(*flight_info["price_range"])

        # 如果有預算限制，過濾
        if budget and price > budget:
            continue

        # 隨機生成起飛時間
        hour = random.randint(6, 20)
        minute = random.choice([0, 30])

        flights.append({
            "airline": airline,
            "flight_no": f"{airline[:2]}{random.randint(100, 999)}",
            "departure": f"{hour:02d}:{minute:02d}",
            "duration": flight_info["duration"],
            "price": price,
            "airports": flight_info["airports"]
        })

    # 按價格排序
    flights.sort(key=lambda x: x["price"])
    return flights


@tool
def search_flights(destination: str, date: str, budget: Optional[int] = None) -> str:
    """
    查詢從台北出發的航班資訊。

    Args:
        destination: 目的地城市（如：東京、上海、新加坡）
        date: 出發日期（如：2024-01-15）
        budget: 預算上限（新台幣），可選

    Returns:
        航班查詢結果
    """
    # 檢查目的地
    if destination not in MOCK_FLIGHTS:
        available = "、".join(MOCK_FLIGHTS.keys())
        return f"目前支援的目的地：{available}。請選擇其中一個城市。"

    # 生成航班
    flights = generate_mock_flights(destination, date, budget)

    if not flights:
        return f"找不到符合預算 NT${budget} 的航班，建議提高預算。"

    # 格式化輸出
    result = [f"## 台北 → {destination} 航班查詢結果"]
    result.append(f"日期：{date}")
    if budget:
        result.append(f"預算上限：NT${budget:,}")
    result.append("")

    for i, flight in enumerate(flights, 1):
        result.append(f"### 選項 {i}")
        result.append(f"- 航空公司：{flight['airline']}")
        result.append(f"- 航班編號：{flight['flight_no']}")
        result.append(f"- 起飛時間：{flight['departure']}")
        result.append(f"- 飛行時間：{flight['duration']}")
        result.append(f"- 票價：NT${flight['price']:,}")
        result.append("")

    return "\n".join(result)


# 測試用
if __name__ == "__main__":
    # 測試查詢
    print(search_flights.invoke({
        "destination": "東京",
        "date": "2024-12-20",
        "budget": 12000
    }))

    print("\n" + "="*60 + "\n")

    print(search_flights.invoke({
        "destination": "上海",
        "date": "2024-12-25"
    }))
