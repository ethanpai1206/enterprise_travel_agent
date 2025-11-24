"""
Executor - 執行計畫中的每個步驟
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv()

import json
from typing import Generator

# 導入所有工具
from src.tools.rag_tool import query_policy
from src.tools.flight_tool import search_flights
from src.tools.weather_tool import get_weather
from src.tools.exchange_tool import exchange_rate
from src.tools.calculator_tool import calculate_expenses
from src.tools.date_tool import parse_date

# 工具映射
TOOLS = {
    "query_policy": query_policy,
    "search_flights": search_flights,
    "get_weather": get_weather,
    "exchange_rate": exchange_rate,
    "calculate_expenses": calculate_expenses,
    "parse_date": parse_date
}


class Executor:
    """執行器：逐步執行計畫中的工具調用"""

    def __init__(self):
        self.tools = TOOLS
        self.results = []

    def execute(self, plan: dict) -> list:
        """
        執行計畫

        Args:
            plan: Planner 產出的計畫

        Returns:
            每個步驟的執行結果列表
        """
        self.results = []
        steps = plan.get("steps", [])

        for step in steps:
            result = self._execute_step(step)
            self.results.append(result)

        return self.results

    def execute_stream(self, plan: dict) -> Generator:
        """
        串流執行計畫

        Args:
            plan: Planner 產出的計畫

        Yields:
            每個步驟的執行結果
        """
        self.results = []
        steps = plan.get("steps", [])

        for step in steps:
            result = self._execute_step(step)
            self.results.append(result)
            yield result

    def _execute_step(self, step: dict) -> dict:
        """執行單個步驟"""
        step_num = step.get("step", 0)
        tool_name = step.get("tool", "")
        description = step.get("description", "")
        params = step.get("params", {})

        result = {
            "step": step_num,
            "tool": tool_name,
            "description": description,
            "status": "pending",
            "output": None
        }

        # 檢查工具是否存在
        if tool_name not in self.tools:
            result["status"] = "error"
            result["output"] = f"未知工具: {tool_name}"
            return result

        # 執行工具
        try:
            tool = self.tools[tool_name]

            # 特殊處理 calculate_expenses（需要 JSON 字串）
            if tool_name == "calculate_expenses":
                if isinstance(params, dict) and "expenses" not in params:
                    params = {"expenses": json.dumps(params, ensure_ascii=False)}

            output = tool.invoke(params)
            result["status"] = "success"
            result["output"] = output

        except Exception as e:
            result["status"] = "error"
            result["output"] = f"執行錯誤: {str(e)}"

        return result


# 測試用
if __name__ == "__main__":
    from src.agent.planner import Planner

    planner = Planner()
    executor = Executor()

    # 測試計畫
    test_input = "台幣 10000 換成日圓是多少？"
    print(f"用戶輸入: {test_input}\n")

    # 產出計畫
    plan = planner.plan(test_input)
    print("執行計畫:")
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    print()

    # 執行計畫
    print("執行結果:")
    print("="*60)
    results = executor.execute(plan)
    for result in results:
        print(f"\n步驟 {result['step']}: {result['description']}")
        print(f"狀態: {result['status']}")
        print(f"輸出:\n{result['output']}")
