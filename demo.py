"""
企業差旅智能助手 - Demo 展示腳本
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import readline
except ImportError:
    pass

from dotenv import load_dotenv
load_dotenv()

from src.agent.agent import TravelAgent


def print_banner():
    """印出 Demo 標題"""
    banner = """
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║          🧳 企業差旅智能助手 - Demo 展示                 ║
║                                                          ║
║   功能：                                                 ║
║   • 差旅政策查詢 (RAG)                                   ║
║   • 航班資訊查詢                                         ║
║   • 天氣預報查詢                                         ║
║   • 即時匯率換算                                         ║
║   • 費用計算與合規檢查                                   ║
║   • 自然語言日期解析                                     ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_examples():
    """印出範例查詢"""
    examples = """
📝 範例查詢：

1. 完整差旅規劃
   → "我下週一要去東京出差三天，幫我規劃一下"

2. 匯率換算
   → "台幣 10000 換成日圓是多少？"

3. 政策查詢
   → "東京住宿預算是多少？"
   → "報銷流程怎麼走？"

4. 費用計算
   → "幫我算一下東京出差三天的費用：住宿 9000，餐費 4000，交通 1500"

────────────────────────────────────────────────────────────
"""
    print(examples)


def main():
    """Demo 主程式"""
    print_banner()

    print("正在初始化系統...")
    agent = TravelAgent()
    print("✅ 系統初始化完成！\n")

    print_examples()
    print("輸入 'quit' 退出 | 'clear' 清除記憶 | 'help' 顯示範例\n")

    while True:
        try:
            user_input = input("👤 您: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n感謝使用！再見！")
            break

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("\n感謝使用！再見！")
            break

        if user_input.lower() == "clear":
            agent.clear_memory()
            print("✅ 對話記憶已清除\n")
            continue

        if user_input.lower() == "help":
            print_examples()
            continue

        print("\n🤖 助手:\n")

        # 串流輸出
        for chunk in agent.chat_stream(user_input):
            print(chunk, end="", flush=True)

        print("\n" + "─"*60 + "\n")


if __name__ == "__main__":
    main()
