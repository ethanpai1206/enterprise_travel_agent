"""
主 Agent - 串接 Planner → Executor → Synthesizer
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv()

from typing import Generator
from langchain_core.messages import HumanMessage, AIMessage, trim_messages

from src.agent.planner import Planner
from src.agent.executor import Executor
from src.agent.synthesizer import Synthesizer
from config import MEMORY_WINDOW_SIZE


class TravelAgent:
    """企業差旅智能助手"""

    def __init__(self, model: str = "gpt-4o-mini"):
        self.planner = Planner(model=model)
        self.executor = Executor()
        self.synthesizer = Synthesizer(model=model)

        # 對話記憶
        self.messages = []

    def chat(self, user_input: str) -> str:
        """
        處理用戶輸入，返回回應

        Args:
            user_input: 用戶輸入

        Returns:
            助手回應
        """
        # 獲取對話歷史
        history = self._get_history()

        # 1. 規劃
        plan = self.planner.plan(user_input, history)

        # 2. 執行
        results = self.executor.execute(plan)

        # 3. 合成報告
        response = self.synthesizer.synthesize(user_input, results)

        # 保存對話
        self.messages.append(HumanMessage(content=user_input))
        self.messages.append(AIMessage(content=response))

        return response

    def chat_stream(self, user_input: str) -> Generator:
        """
        串流處理用戶輸入

        Args:
            user_input: 用戶輸入

        Yields:
            回應片段
        """
        history = self._get_history()

        # 1. 規劃（串流顯示思考過程）
        yield "🔍 **正在分析您的需求...**\n\n"
        yield "💭 **規劃思考中...**\n```json\n"

        # 串流輸出規劃過程
        plan_text = ""
        for chunk in self.planner.plan_stream(user_input, history):
            plan_text += chunk
            yield chunk

        yield "\n```\n\n"

        # 解析計畫
        import json
        try:
            plan = json.loads(plan_text)
        except:
            plan = self.planner.plan(user_input, history)

        goal = plan.get("goal", "")
        steps = plan.get("steps", [])
        yield f"📋 **執行計畫確認**\n"
        yield f"- 目標: {goal}\n"
        yield f"- 步驟數: {len(steps)}\n\n"

        # 2. 執行
        yield "⚙️ **正在執行...**\n\n"
        results = []
        for result in self.executor.execute_stream(plan):
            results.append(result)
            if result["status"] == "success":
                yield f"✅ 步驟 {result['step']}: {result['description']}\n"
            else:
                yield f"❌ 步驟 {result['step']}: {result['description']}\n"
                yield f"   錯誤: {result['output'][:100]}...\n"

        yield "\n📝 **正在生成報告...**\n\n"
        yield "---\n\n"

        # 3. 合成報告（串流）
        full_response = ""
        for chunk in self.synthesizer.synthesize_stream(user_input, results):
            full_response += chunk
            yield chunk

        # 保存對話
        self.messages.append(HumanMessage(content=user_input))
        self.messages.append(AIMessage(content=full_response))

    def _get_history(self) -> str:
        """獲取格式化的對話歷史"""
        if not self.messages:
            return ""

        # 使用 trim_messages 獲取最近的對話
        trimmed = trim_messages(
            self.messages,
            token_counter=len,
            max_tokens=MEMORY_WINDOW_SIZE * 2,  # 每輪對話有 2 條訊息
            strategy="last",
            allow_partial=False
        )

        formatted = []
        for msg in trimmed:
            role = "用戶" if isinstance(msg, HumanMessage) else "助手"
            content = msg.content[:200] + "..." if len(msg.content) > 200 else msg.content
            formatted.append(f"{role}: {content}")

        return "\n".join(formatted)

    def clear_memory(self):
        """清除對話記憶"""
        self.messages = []


# 測試用
if __name__ == "__main__":
    agent = TravelAgent()

    print("="*60)
    print("企業差旅智能助手")
    print("="*60)
    print("輸入 'quit' 退出，'clear' 清除記憶\n")

    while True:
        user_input = input("您: ").strip()

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("再見！")
            break
        if user_input.lower() == "clear":
            agent.clear_memory()
            print("記憶已清除\n")
            continue

        print("\n助手: ", end="", flush=True)

        # 使用串流輸出
        for chunk in agent.chat_stream(user_input):
            print(chunk, end="", flush=True)

        print("\n")
