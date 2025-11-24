"""
Reranker - 使用 CrossEncoder 重排序
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from typing import List
from langchain_core.documents import Document
from sentence_transformers import CrossEncoder

from config import TOP_K_RERANK


class Reranker:
    """使用 CrossEncoder 對檢索結果重排序"""

    def __init__(self, model_name: str = "BAAI/bge-reranker-base"):
        self.model_name = model_name
        self.cross_encoder = CrossEncoder(model_name)
        print(f"Reranker 初始化完成: {model_name}")

    def rerank(self, query: str, documents: List[Document], top_k: int = None) -> List[Document]:
        """
        對文檔進行重排序

        Args:
            query: 查詢文字
            documents: 待排序的文檔列表
            top_k: 返回前 k 個結果，預設使用 config 中的 TOP_K_RERANK

        Returns:
            重排序後的文檔列表
        """
        if not documents:
            return []

        if top_k is None:
            top_k = TOP_K_RERANK

        # 準備 query-document pairs
        pairs = [[query, doc.page_content] for doc in documents]

        # 計算相關性分數
        scores = self.cross_encoder.predict(pairs)

        # 將分數與文檔配對並排序
        scored_docs = list(zip(scores, documents))
        scored_docs.sort(key=lambda x: x[0], reverse=True)

        # 返回 top_k 結果
        reranked_docs = [doc for _, doc in scored_docs[:top_k]]

        return reranked_docs


# 測試用
if __name__ == "__main__":
    from src.rag.hybrid_retriever import HybridRetriever

    # 建立檢索器和重排序器
    retriever = HybridRetriever().load_and_build()
    reranker = Reranker()

    # 測試查詢
    test_queries = [
        "東京住宿預算是多少？",
        "報銷流程",
        "上海交通"
    ]

    for query in test_queries:
        print(f"\n{'='*50}")
        print(f"查詢: {query}")
        print("="*50)

        # 先檢索
        results = retriever.retrieve(query)
        print(f"\n檢索結果數量: {len(results)}")

        # 重排序
        reranked = reranker.rerank(query, results)
        print(f"重排序後數量: {len(reranked)}")

        for i, doc in enumerate(reranked, 1):
            print(f"\n[結果 {i}] {doc.metadata.get('title', 'N/A')}")
            print(f"內容: {doc.page_content[:150]}...")
