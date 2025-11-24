"""
端到端測試 - 測試完整系統功能
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from src.agent.agent import TravelAgent


def test_scenario_1():
    """測試場景 1：完整差旅規劃"""
    print("\n" + "="*60)
    print("測試場景 1：完整差旅規劃")
    print("="*60)

    agent = TravelAgent()
    query = "我下週一要去東京出差三天，幫我規劃一下"

    print(f"\n輸入: {query}\n")
    response = agent.chat(query)
    print(f"回應長度: {len(response)} 字元")

    # 驗證
    checks = [
        ("包含日期" , "12月" in response or "2025" in response),
        ("包含航班", "航班" in response or "機票" in response),
        ("包含住宿", "住宿" in response or "飯店" in response),
        ("包含費用", "NT$" in response or "費用" in response),
    ]

    print("\n驗證結果:")
    all_pass = True
    for name, result in checks:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
        if not result:
            all_pass = False

    return all_pass


def test_scenario_2():
    """測試場景 2：多輪對話"""
    print("\n" + "="*60)
    print("測試場景 2：多輪對話")
    print("="*60)

    agent = TravelAgent()

    # 第一輪
    query1 = "台幣 10000 換成日圓是多少？"
    print(f"\n第一輪: {query1}")
    response1 = agent.chat(query1)
    print(f"回應包含匯率: {'JPY' in response1 or '日圓' in response1}")

    # 第二輪（參考前文）
    query2 = "那換成人民幣呢？"
    print(f"\n第二輪: {query2}")
    response2 = agent.chat(query2)
    print(f"回應包含人民幣: {'CNY' in response2 or '人民幣' in response2}")

    # 驗證記憶
    checks = [
        ("第一輪成功", "JPY" in response1 or "日圓" in response1),
        ("第二輪成功", "CNY" in response2 or "人民幣" in response2),
    ]

    print("\n驗證結果:")
    all_pass = True
    for name, result in checks:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
        if not result:
            all_pass = False

    return all_pass


def test_scenario_3():
    """測試場景 3：RAG 精準度"""
    print("\n" + "="*60)
    print("測試場景 3：RAG 精準度")
    print("="*60)

    agent = TravelAgent()

    test_cases = [
        ("東京住宿預算是多少？", ["3,500", "3500"]),
        ("報銷流程是什麼？", ["7 個工作天", "報銷"]),
        ("上海交通怎麼安排？", ["地鐵", "浦東", "虹橋"]),
    ]

    results = []
    for query, expected_keywords in test_cases:
        print(f"\n查詢: {query}")
        response = agent.chat(query)

        found = any(kw in response for kw in expected_keywords)
        results.append((query, found))
        status = "✅" if found else "❌"
        print(f"  {status} 包含預期關鍵字")

    print("\n驗證結果:")
    all_pass = True
    for query, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {query[:20]}...")
        if not result:
            all_pass = False

    return all_pass


def test_error_handling():
    """測試錯誤處理"""
    print("\n" + "="*60)
    print("測試：錯誤處理")
    print("="*60)

    agent = TravelAgent()

    # 測試無效查詢
    query = "asdfghjkl"
    print(f"\n無效輸入: {query}")
    try:
        response = agent.chat(query)
        print(f"  ✅ 系統正常回應（沒有崩潰）")
        return True
    except Exception as e:
        print(f"  ❌ 錯誤: {e}")
        return False


def main():
    """執行所有測試"""
    print("\n" + "🧪" * 30)
    print("企業差旅智能助手 - 端到端測試")
    print("🧪" * 30)

    results = []

    # 執行測試
    results.append(("場景1: 完整差旅規劃", test_scenario_1()))
    results.append(("場景2: 多輪對話", test_scenario_2()))
    results.append(("場景3: RAG 精準度", test_scenario_3()))
    results.append(("錯誤處理", test_error_handling()))

    # 總結
    print("\n" + "="*60)
    print("測試總結")
    print("="*60)

    passed = sum(1 for _, r in results if r)
    total = len(results)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {name}")

    print(f"\n總計: {passed}/{total} 通過")

    if passed == total:
        print("\n🎉 所有測試通過！")
    else:
        print("\n⚠️ 部分測試失敗，請檢查")


if __name__ == "__main__":
    main()
