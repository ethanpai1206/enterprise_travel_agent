"""
Planner - 分析用戶需求，輸出執行計畫
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
import json

# 可用工具列表
AVAILABLE_TOOLS = """
1. query_policy - 查詢差旅政策、費用標準、報銷流程、城市出差指南
   參數：{"query": "查詢內容"}

2. search_flights - 查詢航班資訊
   參數：{"destination": "目的地", "date": "日期YYYY-MM-DD", "budget": 預算數字(可選)}

3. get_weather - 查詢城市天氣
   參數：{"city": "城市名稱"}

4. exchange_rate - 匯率換算
   參數：{"from_currency": "來源貨幣代碼", "to_currency": "目標貨幣代碼", "amount": 金額數字}

5. calculate_expenses - 計算費用並檢查合規
   參數：{"city": "城市", "days": 天數, "items": [{"type": "類型", "description": "說明", "amount": 金額}]}

6. parse_date - 解析自然語言日期
   參數：{"date_text": "日期描述"}
"""

PLANNER_PROMPT = """你是一個企業差旅助手的規劃器。根據用戶需求，分析並產出執行計畫。

## 可用工具
{tools}

## 規劃原則
1. 分析用戶需求，拆解成具體步驟
2. 每個步驟對應一個工具調用
3. 步驟順序要合理（如：先查政策再查航班）
4. 如果日期是相對描述（如「下週一」），先用 parse_date 解析

## 輸出格式
請以 JSON 格式輸出計畫：
{{
    "goal": "用戶目標摘要",
    "steps": [
        {{
            "step": 1,
            "tool": "工具名稱",
            "description": "步驟說明",
            "params": {{
                "參數名": "參數值"
            }}
        }}
    ]
}}

## 對話歷史
{history}

## 用戶需求
{input}

請輸出執行計畫（JSON 格式）："""


class Planner:
    """規劃器：分析需求，產出執行計畫"""

    def __init__(self, model: str = "gpt-4o-mini"):
        self.llm = ChatOpenAI(model=model, temperature=0)
        self.prompt = ChatPromptTemplate.from_template(PLANNER_PROMPT)
        self.parser = JsonOutputParser()

    def plan(self, user_input: str, history: str = "") -> dict:
        """
        根據用戶輸入產出執行計畫

        Args:
            user_input: 用戶需求
            history: 對話歷史

        Returns:
            執行計畫（dict）
        """
        chain = self.prompt | self.llm | self.parser

        try:
            result = chain.invoke({
                "tools": AVAILABLE_TOOLS,
                "history": history if history else "無",
                "input": user_input
            })
            return result
        except Exception as e:
            # 解析失敗時返回基本計畫
            return {
                "goal": user_input,
                "steps": [
                    {
                        "step": 1,
                        "tool": "query_policy",
                        "description": "查詢相關政策",
                        "params": {"query": user_input}
                    }
                ],
                "error": str(e)
            }

    def plan_stream(self, user_input: str, history: str = ""):
        """串流輸出規劃過程"""
        messages = self.prompt.format_messages(
            tools=AVAILABLE_TOOLS,
            history=history if history else "無",
            input=user_input
        )

        for chunk in self.llm.stream(messages):
            yield chunk.content


# 測試用
if __name__ == "__main__":
    planner = Planner()

    test_inputs = [
        "我下週一要去東京出差三天，幫我查一下相關資訊",
        "幫我算一下東京出差三天的費用，住宿 9000，餐費 4000，交通 1500",
        "台幣 10000 換成日圓是多少？"
    ]

    for user_input in test_inputs:
        print(f"\n{'='*60}")
        print(f"用戶輸入: {user_input}")
        print("="*60)

        plan = planner.plan(user_input)
        print(json.dumps(plan, ensure_ascii=False, indent=2))
