"""
企業差旅智能助手 - 主程式
支援完整串流輸出
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 啟用 readline 支援（方向鍵、歷史記錄）
try:
    import readline
except ImportError:
    pass  # Windows 不支援

from dotenv import load_dotenv
load_dotenv()

from src.agent.agent import TravelAgent


def print_header():
    """印出標題"""
    print("\n" + "="*60)
    print("🧳 企業差旅智能助手")
    print("="*60)
    print("輸入 'quit' 退出 | 'clear' 清除記憶")
    print("-"*60 + "\n")


def main():
    """主程式"""
    agent = TravelAgent()
    print_header()

    while True:
        try:
            user_input = input("👤 您: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n再見！")
            break

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("\n再見！")
            break

        if user_input.lower() == "clear":
            agent.clear_memory()
            print("✓ 記憶已清除\n")
            continue

        print("\n🤖 助手:")
        print()

        # 串流輸出
        for chunk in agent.chat_stream(user_input):
            print(chunk, end="", flush=True)

        print("\n" + "-"*60 + "\n")


if __name__ == "__main__":
    main()
