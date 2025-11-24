"""
RAG 查詢工具 - 查詢差旅政策和城市指南
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from langchain_core.tools import tool
from src.rag.rag_chain import RAGChain

# 全域 RAG Chain 實例
_rag_chain = None


def get_rag_chain() -> RAGChain:
    """獲取或初始化 RAG Chain"""
    global _rag_chain
    if _rag_chain is None:
        _rag_chain = RAGChain().initialize()
    return _rag_chain


@tool
def query_policy(query: str) -> str:
    """
    查詢企業差旅政策、費用標準、報銷流程或城市出差指南。

    使用此工具來獲取：
    - 差旅政策規定
    - 費用報銷標準
    - 各城市出差須知
    - 住宿、交通預算上限

    Args:
        query: 查詢內容，例如「東京住宿預算」、「報銷流程」、「上海交通」

    Returns:
        相關的政策文檔內容
    """
    rag_chain = get_rag_chain()

    # 獲取相關文檔
    docs = rag_chain.invoke(query)

    if not docs:
        return "未找到相關政策資訊。"

    # 格式化輸出
    results = []
    for i, doc in enumerate(docs, 1):
        title = doc.metadata.get('title', '未知')
        content = doc.page_content
        results.append(f"【{title}】\n{content}")

    return "\n\n---\n\n".join(results)


# 測試用
if __name__ == "__main__":
    # 測試工具
    test_queries = [
        "東京住宿預算是多少？",
        "報銷需要什麼文件？",
        "上海出差交通怎麼安排？"
    ]

    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"查詢: {query}")
        print("="*60)

        result = query_policy.invoke(query)
        print(result[:500] + "..." if len(result) > 500 else result)
