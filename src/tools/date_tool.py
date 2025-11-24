"""
日期解析工具 - 解析自然語言日期
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from datetime import datetime, timedelta
from dateutil import parser as dateutil_parser
from langchain_core.tools import tool
import re


def parse_chinese_date(date_text: str) -> datetime:
    """解析中文日期表達"""
    now = datetime.now()

    # 相對日期
    if date_text in ["今天", "今日"]:
        return now
    elif date_text in ["明天", "明日"]:
        return now + timedelta(days=1)
    elif date_text in ["後天"]:
        return now + timedelta(days=2)
    elif date_text in ["大後天"]:
        return now + timedelta(days=3)

    # X天後
    cn_nums = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}
    match = re.search(r'(\d+)\s*天後', date_text)
    if match:
        days = int(match.group(1))
        return now + timedelta(days=days)
    match = re.search(r'([一二三四五六七八九十]+)\s*天後', date_text)
    if match:
        cn_num = match.group(1)
        days = cn_nums.get(cn_num, 1)
        return now + timedelta(days=days)

    # 下週X
    weekday_map = {"一": 0, "二": 1, "三": 2, "四": 3, "五": 4, "六": 5, "日": 6, "天": 6}
    match = re.search(r'下週([一二三四五六日天])', date_text)
    if match:
        target_weekday = weekday_map[match.group(1)]
        days_ahead = target_weekday - now.weekday() + 7
        return now + timedelta(days=days_ahead)

    # X月X日/號
    match = re.search(r'(\d+)月(\d+)[日號]', date_text)
    if match:
        month = int(match.group(1))
        day = int(match.group(2))
        year = now.year
        result = datetime(year, month, day)
        if result < now:
            result = datetime(year + 1, month, day)
        return result

    # 下個月X號
    match = re.search(r'下個月(\d+)[日號]?', date_text)
    if match:
        day = int(match.group(1))
        month = now.month + 1
        year = now.year
        if month > 12:
            month = 1
            year += 1
        return datetime(year, month, day)

    return None


@tool
def parse_date(date_text: str) -> str:
    """
    將自然語言日期轉換為具體日期。

    Args:
        date_text: 自然語言日期描述（如：下週一、三天後、12月25日）

    Returns:
        解析後的日期資訊
    """
    # 先嘗試中文解析
    parsed = parse_chinese_date(date_text)

    # 再嘗試英文/標準格式
    if not parsed:
        try:
            parsed = dateutil_parser.parse(date_text, fuzzy=True)
        except:
            parsed = None

    if not parsed:
        return f"無法解析日期：{date_text}。請嘗試其他格式，如「下週一」、「三天後」、「12/25」。"

    # 計算與今天的差距
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    parsed_date = parsed.replace(hour=0, minute=0, second=0, microsecond=0)
    delta = (parsed_date - today).days

    # 星期對應
    weekdays = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
    weekday = weekdays[parsed.weekday()]

    # 格式化輸出
    result = [
        f"## 日期解析結果",
        "",
        f"- 輸入：{date_text}",
        f"- 日期：**{parsed.strftime('%Y-%m-%d')}**（{weekday}）",
    ]

    if delta == 0:
        result.append("- 距今：今天")
    elif delta == 1:
        result.append("- 距今：明天")
    elif delta == -1:
        result.append("- 距今：昨天")
    elif delta > 0:
        result.append(f"- 距今：{delta} 天後")
    else:
        result.append(f"- 距今：{abs(delta)} 天前")

    return "\n".join(result)


# 測試用
if __name__ == "__main__":
    test_dates = [
        "下週一",
        "三天後",
        "12月25日",
        "下個月5號",
        "後天",
        "next Friday"
    ]

    for date_text in test_dates:
        print("="*40)
        print(parse_date.invoke(date_text))
        print()
