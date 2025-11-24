"""
匯率查詢工具 - 使用 tw.rter.info API
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import requests
from langchain_core.tools import tool
from typing import Optional

# API 設定
EXCHANGE_API_URL = "https://tw.rter.info/capi.php"

# 貨幣代碼對應
CURRENCY_NAMES = {
    "TWD": "新台幣",
    "USD": "美元",
    "JPY": "日圓",
    "CNY": "人民幣",
    "KRW": "韓元",
    "SGD": "新加坡幣",
    "HKD": "港幣",
    "EUR": "歐元",
    "GBP": "英鎊"
}

# 快取匯率資料
_exchange_rates = None


def get_exchange_rates() -> Optional[dict]:
    """獲取匯率資料"""
    global _exchange_rates

    if _exchange_rates:
        return _exchange_rates

    try:
        response = requests.get(EXCHANGE_API_URL, timeout=10)
        response.raise_for_status()
        _exchange_rates = response.json()
        return _exchange_rates
    except Exception as e:
        print(f"匯率 API 錯誤: {e}")
        return None


def convert_currency(amount: float, from_currency: str, to_currency: str) -> Optional[float]:
    """
    貨幣轉換（透過 USD 作為中介）
    """
    rates = get_exchange_rates()
    if not rates:
        return None

    # 獲取 USD 對各貨幣的匯率
    from_key = f"USD{from_currency}"
    to_key = f"USD{to_currency}"

    # 處理 USD 本身
    if from_currency == "USD":
        from_rate = 1.0
    elif from_key in rates:
        from_rate = rates[from_key]["Exrate"]
    else:
        return None

    if to_currency == "USD":
        to_rate = 1.0
    elif to_key in rates:
        to_rate = rates[to_key]["Exrate"]
    else:
        return None

    # 轉換：先換成 USD，再換成目標貨幣
    usd_amount = amount / from_rate
    result = usd_amount * to_rate

    return result


@tool
def exchange_rate(from_currency: str, to_currency: str, amount: float = 1.0) -> str:
    """
    查詢匯率並換算金額。

    Args:
        from_currency: 來源貨幣代碼（如：TWD、USD、JPY、CNY）
        to_currency: 目標貨幣代碼
        amount: 換算金額，預設為 1

    Returns:
        匯率換算結果
    """
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()

    # 檢查貨幣代碼
    if from_currency not in CURRENCY_NAMES:
        available = "、".join(CURRENCY_NAMES.keys())
        return f"不支援的貨幣代碼: {from_currency}。支援的貨幣: {available}"

    if to_currency not in CURRENCY_NAMES:
        available = "、".join(CURRENCY_NAMES.keys())
        return f"不支援的貨幣代碼: {to_currency}。支援的貨幣: {available}"

    # 換算
    result = convert_currency(amount, from_currency, to_currency)

    if result is None:
        return "無法獲取匯率資料，請稍後再試。"

    from_name = CURRENCY_NAMES[from_currency]
    to_name = CURRENCY_NAMES[to_currency]

    # 計算匯率
    rate = convert_currency(1.0, from_currency, to_currency)

    return f"""## 匯率換算結果

- {amount:,.2f} {from_currency}（{from_name}）
- = **{result:,.2f} {to_currency}（{to_name}）**

匯率：1 {from_currency} = {rate:.4f} {to_currency}
資料來源：tw.rter.info"""


# 測試用
if __name__ == "__main__":
    # 測試換算
    print(exchange_rate.invoke({
        "from_currency": "TWD",
        "to_currency": "JPY",
        "amount": 10000
    }))

    print("\n" + "="*50 + "\n")

    print(exchange_rate.invoke({
        "from_currency": "USD",
        "to_currency": "TWD",
        "amount": 100
    }))

    print("\n" + "="*50 + "\n")

    print(exchange_rate.invoke({
        "from_currency": "TWD",
        "to_currency": "CNY",
        "amount": 5000
    }))
