"""
費用計算工具 - 計算差旅費用並檢查合規性
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from langchain_core.tools import tool
from typing import Optional
import json

# 費用標準（每日上限，新台幣）
EXPENSE_LIMITS = {
    "住宿": {
        "東京": 3500,
        "上海": 2500,
        "新加坡": 3500,
        "香港": 3000,
        "首爾": 3000,
        "台北": 3000,
        "default": 2500
    },
    "餐費": {
        "東京": 1500,
        "上海": 1000,
        "新加坡": 1200,
        "香港": 1200,
        "首爾": 1200,
        "台北": 800,
        "default": 800
    },
    "交通": {
        "default": 500
    }
}


def check_compliance(expense_type: str, city: str, amount: float, days: int = 1) -> dict:
    """檢查費用是否符合標準"""
    if expense_type not in EXPENSE_LIMITS:
        return {"compliant": True, "message": "無標準限制"}

    limits = EXPENSE_LIMITS[expense_type]
    daily_limit = limits.get(city, limits.get("default", 0))
    total_limit = daily_limit * days

    if amount <= total_limit:
        return {
            "compliant": True,
            "message": f"符合標準（上限 NT${total_limit:,}）"
        }
    else:
        excess = amount - total_limit
        return {
            "compliant": False,
            "message": f"超出標準 NT${excess:,.0f}（上限 NT${total_limit:,}）"
        }


@tool
def calculate_expenses(expenses: str) -> str:
    """
    計算差旅總費用並檢查合規性。

    Args:
        expenses: JSON 格式的費用明細，包含：
            - city: 出差城市
            - days: 出差天數
            - items: 費用項目列表，每項包含 type（類型）、description（說明）、amount（金額）

    範例輸入：
    {
        "city": "東京",
        "days": 3,
        "items": [
            {"type": "機票", "description": "台北-東京來回", "amount": 12000},
            {"type": "住宿", "description": "新宿飯店 3 晚", "amount": 9000},
            {"type": "餐費", "description": "3 天餐費", "amount": 4000},
            {"type": "交通", "description": "市區交通", "amount": 1500}
        ]
    }

    Returns:
        費用計算結果和合規檢查報告
    """
    try:
        data = json.loads(expenses)
    except json.JSONDecodeError:
        return "錯誤：無法解析 JSON 格式，請檢查輸入格式。"

    city = data.get("city", "default")
    days = data.get("days", 1)
    items = data.get("items", [])

    if not items:
        return "錯誤：費用明細為空。"

    # 計算費用
    results = []
    total = 0
    all_compliant = True

    results.append(f"## 差旅費用計算報告")
    results.append(f"- 出差城市：{city}")
    results.append(f"- 出差天數：{days} 天")
    results.append("")
    results.append("### 費用明細")
    results.append("")

    for item in items:
        item_type = item.get("type", "其他")
        description = item.get("description", "")
        amount = item.get("amount", 0)
        total += amount

        # 檢查合規
        compliance = check_compliance(item_type, city, amount, days)
        status = "✓" if compliance["compliant"] else "✗"
        if not compliance["compliant"]:
            all_compliant = False

        results.append(f"- **{item_type}**：NT${amount:,}")
        if description:
            results.append(f"  - 說明：{description}")
        results.append(f"  - 狀態：{status} {compliance['message']}")
        results.append("")

    # 總計
    results.append("### 總計")
    results.append(f"- **總費用：NT${total:,}**")
    results.append("")

    # 合規結果
    if all_compliant:
        results.append("### 合規檢查：✓ 全部符合標準")
    else:
        results.append("### 合規檢查：✗ 部分項目超出標準")
        results.append("請調整費用或申請特別核准。")

    return "\n".join(results)


# 測試用
if __name__ == "__main__":
    test_expense = json.dumps({
        "city": "東京",
        "days": 3,
        "items": [
            {"type": "機票", "description": "台北-東京來回", "amount": 12000},
            {"type": "住宿", "description": "新宿飯店 3 晚", "amount": 9000},
            {"type": "餐費", "description": "3 天餐費", "amount": 4000},
            {"type": "交通", "description": "市區交通", "amount": 1500}
        ]
    }, ensure_ascii=False)

    print(calculate_expenses.invoke(test_expense))

    print("\n" + "="*50 + "\n")

    # 測試超標情況
    test_expense_over = json.dumps({
        "city": "東京",
        "days": 2,
        "items": [
            {"type": "住宿", "description": "豪華飯店 2 晚", "amount": 15000},
            {"type": "餐費", "description": "2 天餐費", "amount": 5000}
        ]
    }, ensure_ascii=False)

    print(calculate_expenses.invoke(test_expense_over))
