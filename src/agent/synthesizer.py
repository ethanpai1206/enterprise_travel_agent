"""
Synthesizer - 整合執行結果，生成最終報告
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

SYNTHESIZER_PROMPT = """你是一個企業差旅助手。根據執行結果，生成一份清晰、有結構的報告給用戶。

## 用戶原始需求
{user_input}

## 執行結果
{results}

## 報告要求
1. 整合所有執行結果，生成完整報告
2. 使用 Markdown 格式，結構清晰
3. 重點資訊要突出顯示
4. 如果有費用，列出明細和總計
5. 如果有建議或注意事項，要明確指出
6. 語氣專業友善

請生成報告："""


class Synthesizer:
    """合成器：整合結果，生成報告"""

    def __init__(self, model: str = "gpt-4o-mini"):
        self.llm = ChatOpenAI(model=model, temperature=0.3)
        self.prompt = ChatPromptTemplate.from_template(SYNTHESIZER_PROMPT)

    def synthesize(self, user_input: str, results: list) -> str:
        """
        整合執行結果，生成報告

        Args:
            user_input: 用戶原始需求
            results: 執行結果列表

        Returns:
            最終報告
        """
        # 格式化執行結果
        formatted_results = self._format_results(results)

        chain = self.prompt | self.llm

        response = chain.invoke({
            "user_input": user_input,
            "results": formatted_results
        })

        return response.content

    def synthesize_stream(self, user_input: str, results: list):
        """串流輸出報告"""
        formatted_results = self._format_results(results)

        messages = self.prompt.format_messages(
            user_input=user_input,
            results=formatted_results
        )

        for chunk in self.llm.stream(messages):
            yield chunk.content

    def _format_results(self, results: list) -> str:
        """格式化執行結果"""
        formatted = []

        for result in results:
            step = result.get("step", 0)
            tool = result.get("tool", "")
            description = result.get("description", "")
            status = result.get("status", "")
            output = result.get("output", "")

            formatted.append(f"""
### 步驟 {step}: {description}
- 工具: {tool}
- 狀態: {status}
- 結果:
{output}
""")

        return "\n".join(formatted)


# 測試用
if __name__ == "__main__":
    from src.agent.planner import Planner
    from src.agent.executor import Executor

    planner = Planner()
    executor = Executor()
    synthesizer = Synthesizer()

    # 測試
    test_input = "台幣 10000 換成日圓是多少？"
    print(f"用戶輸入: {test_input}\n")

    # 規劃
    plan = planner.plan(test_input)

    # 執行
    results = executor.execute(plan)

    # 合成報告
    print("="*60)
    print("最終報告")
    print("="*60)
    report = synthesizer.synthesize(test_input, results)
    print(report)
