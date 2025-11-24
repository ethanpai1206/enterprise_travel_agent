"""
RAG Chain - 整合 Loader + HybridRetriever + Reranker
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from typing import List
from langchain_core.documents import Document

from src.rag.loader import DocumentLoader
from src.rag.hybrid_retriever import HybridRetriever
from src.rag.reranker import Reranker


class RAGChain:
    """完整的 RAG Pipeline"""

    def __init__(self):
        self.loader = None
        self.retriever = None
        self.reranker = None
        self.is_initialized = False

    def initialize(self):
        """初始化整個 RAG pipeline"""
        print("正在初始化 RAG Chain...")

        # 1. 載入文檔
        self.loader = DocumentLoader()
        documents = self.loader.load_and_split()

        # 2. 建立混合檢索器
        self.retriever = HybridRetriever(documents)

        # 3. 建立重排序器
        self.reranker = Reranker()

        self.is_initialized = True
        print("RAG Chain 初始化完成！")
        return self

    def invoke(self, query: str) -> List[Document]:
        """
        執行完整的 RAG 查詢

        Args:
            query: 查詢文字

        Returns:
            重排序後的相關文檔
        """
        if not self.is_initialized:
            raise ValueError("RAG Chain 尚未初始化，請先調用 initialize()")

        # 1. 混合檢索
        retrieved_docs = self.retriever.retrieve(query)

        # 2. 重排序
        reranked_docs = self.reranker.rerank(query, retrieved_docs)

        return reranked_docs

    def query_with_context(self, query: str) -> str:
        """
        查詢並返回合併的上下文文字

        Args:
            query: 查詢文字

        Returns:
            合併後的文檔內容
        """
        docs = self.invoke(query)
        context = "\n\n---\n\n".join([doc.page_content for doc in docs])
        return context


# 測試用
if __name__ == "__main__":
    # 初始化 RAG Chain
    rag_chain = RAGChain().initialize()

    # 測試查詢
    test_queries = [
        "東京住宿預算是多少？",
        "報銷流程怎麼走？",
        "上海出差需要注意什麼？"
    ]

    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"查詢: {query}")
        print("="*60)

        results = rag_chain.invoke(query)

        for i, doc in enumerate(results, 1):
            print(f"\n[結果 {i}] {doc.metadata.get('title', 'N/A')}")
            print(f"來源: {doc.metadata.get('source', 'N/A')}")
            print(f"內容預覽: {doc.page_content[:200]}...")

        print(f"\n--- 合併上下文 ---")
        context = rag_chain.query_with_context(query)
        print(f"總字數: {len(context)}")
